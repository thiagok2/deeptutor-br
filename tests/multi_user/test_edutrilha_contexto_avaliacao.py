"""Leitura da avaliação por estação: só com estação e turma do professor (P2c, P4, P7), SQL em dia, banco real."""

from __future__ import annotations

from pathlib import Path
import os

import pytest

from deeptutor.edutrilha.contexto import avaliacao, bloco, consultas
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma

TURMA = "11111111-1111-4111-8111-111111111111"
SEL = Selecao(TURMA, "MT", "2")


def _ficha():
    return Ficha("p1", escolas=(Escola("e1", "EMEF"),), turmas=(Turma(TURMA, "7º A", faixas=(Faixa("MT", "2", "Básico", None, 3), Faixa("MT", "", "", None, 1))),))


@pytest.fixture(autouse=True)
def _limpa(monkeypatch):
    avaliacao._cache.clear()
    for n in ("EDUTRILHA_DATABASE_URL", "EDUTRILHA_DB_HOST", "EDUTRILHA_DB_USER", "EDUTRILHA_DB_NAME"):
        monkeypatch.delenv(n, raising=False)
    yield
    avaliacao._cache.clear()


def test_sql_do_arquivo_esta_em_dia():
    arquivo = Path("specs/20261211-1000-contexto-da-conversa/views_estacao.sql").read_text("utf-8")
    for nome, corpo in consultas.CORPOS.items():
        assert f"CREATE OR REPLACE VIEW tutor_leitura.{nome} AS{corpo};" in arquivo


def test_sql_sem_dado_pessoal():
    sql = " ".join(consultas.CORPOS.values()).lower()
    for proibido in ("cpf", "email", "telefone", "nome_completo", "matricula", "laudo", "saude", "anamnese", "estudantes.nome"):
        assert proibido not in sql
    assert "pedagogico.estudantes" not in sql


def test_so_consulta_com_estacao_e_turma_do_professor_P2c_P7(monkeypatch):
    chamadas = []
    monkeypatch.setattr(avaliacao, "_consultar", lambda s: chamadas.append(s))
    assert avaliacao.ler_estacao(_ficha(), Selecao(TURMA)) is None  # só turma
    assert avaliacao.ler_estacao(None, SEL) is None  # sem ficha
    assert avaliacao.ler_estacao(_ficha(), Selecao("22222222-2222-4222-8222-222222222222", "MT", "2")) is None  # turma alheia
    assert avaliacao.ler_estacao(_ficha(), Selecao(TURMA, "MT", "3")) is None  # estação que a turma não tem
    assert avaliacao.ler_estacao(_ficha(), Selecao(TURMA, "LP", "2")) is None
    assert chamadas == []


def test_falha_do_banco_vira_none_P4(monkeypatch):
    def quebra(_):
        raise RuntimeError("postgresql://u:SENHA@h/db caiu")

    monkeypatch.setattr(avaliacao, "_consultar", quebra)
    assert avaliacao.ler_estacao(_ficha(), SEL) is None


def test_banco_desligado_devolve_none():
    assert avaliacao.ler_estacao(_ficha(), SEL) is None


def test_cache_evita_segunda_consulta(monkeypatch):
    dados = avaliacao.montar_dados(SEL, [{"estudante_id": "a", "proficiencia": "250.5"}], [])
    n = []
    monkeypatch.setattr(avaliacao, "_consultar", lambda s: n.append(1) or dados)
    avaliacao.ler_estacao(_ficha(), SEL, agora=1000.0)
    avaliacao.ler_estacao(_ficha(), SEL, agora=1100.0)
    assert len(n) == 1
    avaliacao.ler_estacao(_ficha(), SEL, agora=1000.0 + avaliacao.VALIDADE_SEGUNDOS + 1)
    assert len(n) == 2


def test_montar_dados_tolera_lixo_e_aluno_sem_resultado():
    linhas = [
        {"estudante_id": "a", "proficiencia": "212.0", "nivel": 1, "acertos": 9, "itens_validos": 26,
         "acertos_por_descritor": {"D1": {"itens": 2, "acertos": 1}, "D2": "lixo", "D3": {"itens": 1}}, "demonstracao": True},
        {"estudante_id": "b", "proficiencia": None, "acertos_por_descritor": None},
    ]
    dados = avaliacao.montar_dados(SEL, linhas, [{"codigo": "D1", "tema": "T", "descricao": "Localizar."}])
    assert dados.demonstracao and len(dados.alunos) == 2
    assert dados.alunos[0].descritores == {"D1": (1, 2)}
    assert dados.alunos[0].proficiencia == 212.0 and dados.alunos[1].proficiencia is None
    assert dados.descritores["D1"].descricao == "Localizar."
    assert avaliacao.montar_dados(SEL, [], []) is None


@pytest.mark.skipif(not os.environ.get("EDUTRILHA_TEST_DB_HOST"), reason="sem banco de desenvolvimento do EduTrilha")
def test_contra_o_banco_de_desenvolvimento(monkeypatch):
    """Somente leitura, pelas views do pedido 14. Acha uma estação real e confere o bloco."""
    import psycopg

    partes = {"host": os.environ["EDUTRILHA_TEST_DB_HOST"], "port": os.environ["EDUTRILHA_TEST_DB_PORT"],
              "dbname": os.environ["EDUTRILHA_TEST_DB_NAME"], "user": os.environ["EDUTRILHA_TEST_DB_USER"],
              "password": os.environ["EDUTRILHA_TEST_DB_PASSWORD"]}
    for k, v in {"HOST": "host", "PORT": "port", "NAME": "dbname", "USER": "user", "PASSWORD": "password"}.items():
        monkeypatch.setenv(f"EDUTRILHA_DB_{k}", partes[v])
    monkeypatch.setenv("EDUTRILHA_FICHA_RELACOES", os.environ.get("EDUTRILHA_TEST_MODO", "views"))
    with psycopg.connect(**partes, autocommit=True) as conn:
        conn.read_only = True
        achado = conn.execute(
            "SELECT turma_id::text, componente, faixa::text FROM tutor_leitura.estacao_resultados "
            "WHERE faixa IS NOT NULL AND proficiencia IS NOT NULL GROUP BY 1,2,3 ORDER BY count(*) DESC LIMIT 1"
        ).fetchone()
    if achado is None:
        pytest.skip("sem estação com resultado")
    sel = Selecao(*achado)
    ficha = Ficha("p", escolas=(Escola("e", "Escola"),), turmas=(Turma(achado[0], "Turma", faixas=(Faixa(achado[1], achado[2], "Faixa", None, 5),)),))
    dados = avaliacao.ler_estacao(ficha, sel)
    assert dados is not None and dados.alunos and any(a.tem_resultado for a in dados.alunos)
    texto = bloco.montar_bloco(ficha, sel, dados)
    assert len(texto) <= bloco.LIMITE_COM_ESTACAO and "prof." in texto
    for a in dados.alunos:
        assert a.estudante_id not in texto

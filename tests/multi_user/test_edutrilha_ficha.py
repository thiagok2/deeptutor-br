"""Ficha do professor: consulta, cache, reserva e privacidade. Falha sempre vira ``None``, nunca erro."""

from __future__ import annotations

import json
import os

import pytest

from deeptutor.edutrilha import ficha as modulo
from deeptutor.edutrilha.ficha import consultas, fonte
from deeptutor.edutrilha.ficha.modelos import Ficha

PROF = "11111111-1111-1111-1111-111111111111"
ESCOLAS = [{"professor_id": PROF, "nome_exibicao": "Maria Silva", "cargo": "Professora", "especialidade": "", "demonstracao": False,
            "funcao": "PROFESSOR", "escola_id": "e1", "escola_nome": "EMEF José de Alencar", "rede_id": "r1", "rede_nome": "Rede Municipal"}]
TURMAS = [{"professor_id": PROF, "tipo_vinculo": "REGENTE", "turma_id": "t1", "turma_nome": "5º A", "etapa": "FUNDAMENTAL_ANOS_INICIAIS",
           "ano_escolar": "5", "escola_id": "e1", "demonstracao": False}]
FAIXAS = [{"turma_id": "t1", "componente": "MATEMATICA", "faixa": "2", "nome_da_faixa": "Em desenvolvimento", "nivel_complexidade": 2, "quantidade": 7}]


@pytest.fixture(autouse=True)
def _limpa(monkeypatch):
    modulo._cache.clear()
    for nome in ("EDUTRILHA_DATABASE_URL", "EDUTRILHA_DB_HOST", "EDUTRILHA_DB_USER", "EDUTRILHA_DB_NAME", "EDUTRILHA_DB_PASSWORD", "EDUTRILHA_DB_PORT"):
        monkeypatch.delenv(nome, raising=False)
    yield
    modulo._cache.clear()


def test_sql_das_views_cobre_as_tres_relacoes_sem_dado_pessoal():
    sql = consultas.sql_das_views()
    for nome in ("professor_escolas", "professor_turmas", "turma_faixas"):
        assert f"tutor_leitura.{nome}" in sql
    for proibido in ("cpf", "email", "telefone", "password", "estudantes_ids,", "laudo", "saude"):
        assert proibido not in sql.lower().replace("cardinality(g.estudantes_ids)", "")


def test_modo_cru_usa_cte_e_modo_views_usa_o_esquema_de_contrato():
    assert consultas.montar("professor_turmas", "cru").startswith("WITH professor_turmas AS (")
    assert consultas.montar("professor_turmas", "views") == "SELECT * FROM tutor_leitura.professor_turmas WHERE professor_id = ANY(%s)"


def test_montar_ficha_agrupa_faixas_por_turma_e_nao_leva_ids_de_alunos():
    ficha = fonte.montar_ficha(PROF, ESCOLAS, TURMAS, FAIXAS)
    assert ficha.escola_principal.rede_nome == "Rede Municipal"
    assert ficha.turmas[0].faixas[0].quantidade == 7
    texto = json.dumps(ficha.para_dict())
    assert "estudantes" not in texto and "cpf" not in texto.lower()


def test_sem_dados_nao_ha_ficha():
    assert fonte.montar_ficha(PROF, [], [], []) is None


def test_ida_e_volta_em_dict():
    ficha = fonte.montar_ficha(PROF, ESCOLAS, TURMAS, FAIXAS)
    assert Ficha.de_dict(json.loads(json.dumps(ficha.para_dict()))) == ficha


def test_desligada_sem_url_devolve_none_sem_tocar_no_banco(monkeypatch):
    monkeypatch.setattr(fonte, "buscar", lambda *a, **k: pytest.fail("não devia consultar"))
    assert modulo.ficha_do_professor(PROF) is None


def test_cache_curto_e_reserva_quando_o_banco_cai(monkeypatch, tmp_path):
    monkeypatch.setenv("EDUTRILHA_DATABASE_URL", "postgresql://x")
    ficha = fonte.montar_ficha(PROF, ESCOLAS, TURMAS, FAIXAS)
    chamadas = []

    def buscar(*a, **k):
        chamadas.append(1)
        return ficha if len(chamadas) == 1 else None  # a segunda busca "cai"

    monkeypatch.setattr(fonte, "buscar", buscar)
    primeira = modulo.ficha_do_professor(PROF, raiz=tmp_path, agora=1000.0)
    assert primeira.turmas == ficha.turmas and primeira.atual
    assert modulo.ficha_do_professor(PROF, raiz=tmp_path, agora=1100.0) is primeira  # cache: sem nova busca
    assert len(chamadas) == 1
    reserva = modulo.ficha_do_professor(PROF, raiz=tmp_path, agora=1000.0 + modulo.VALIDADE_SEGUNDOS + 1)
    assert reserva.atual is False and reserva.turmas == ficha.turmas  # banco caiu: serve a última boa
    modulo._cache.clear()  # reinício do processo: a cópia em JSON ainda serve
    do_arquivo = modulo.ficha_do_professor(PROF, raiz=tmp_path, agora=2000.0)
    assert do_arquivo.atual is False and do_arquivo.escolas == ficha.escolas


def test_reserva_vencida_nao_serve(monkeypatch, tmp_path):
    monkeypatch.setenv("EDUTRILHA_DATABASE_URL", "postgresql://x")
    ficha = fonte.montar_ficha(PROF, ESCOLAS, TURMAS, FAIXAS)
    monkeypatch.setattr(fonte, "buscar", lambda *a, **k: ficha)
    modulo.ficha_do_professor(PROF, raiz=tmp_path, agora=1000.0)
    modulo._cache.clear()
    monkeypatch.setattr(fonte, "buscar", lambda *a, **k: None)
    assert modulo.ficha_do_professor(PROF, raiz=tmp_path, agora=1000.0 + modulo.RESERVA_SEGUNDOS + 5) is None


def test_qualquer_erro_vira_none(monkeypatch, tmp_path):
    monkeypatch.setenv("EDUTRILHA_DATABASE_URL", "postgresql://x")
    monkeypatch.setattr(fonte, "buscar", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    assert modulo.ficha_do_professor(PROF, raiz=tmp_path) is None


def test_buscar_com_banco_inalcancavel_devolve_none():
    assert fonte.buscar(PROF, url="postgresql://nada:nada@127.0.0.1:1/nada") is None


@pytest.mark.skipif(not os.environ.get("EDUTRILHA_TEST_DB_HOST"), reason="sem banco de desenvolvimento do EduTrilha")
def test_contra_o_banco_de_desenvolvimento(monkeypatch):
    """Somente leitura, no modo cru (as views ainda não existem). Escolhe um professor real com turma."""
    import psycopg

    partes = {
        "host": os.environ["EDUTRILHA_TEST_DB_HOST"], "port": os.environ["EDUTRILHA_TEST_DB_PORT"],
        "dbname": os.environ["EDUTRILHA_TEST_DB_NAME"], "user": os.environ["EDUTRILHA_TEST_DB_USER"],
        "password": os.environ["EDUTRILHA_TEST_DB_PASSWORD"],
    }
    monkeypatch.setenv("EDUTRILHA_FICHA_RELACOES", "cru")
    with psycopg.connect(**partes, autocommit=True) as conn:
        conn.read_only = True
        achado = conn.execute(
            "SELECT tp.professor_id::text FROM pedagogico.turma_professores tp "
            "JOIN identidade.vinculos_escola v ON v.user_id = tp.professor_id AND v.deleted_at IS NULL "
            "WHERE tp.deleted_at IS NULL LIMIT 1"
        ).fetchone()
    if achado is None:
        pytest.skip("nenhum professor com turma e escola no banco de desenvolvimento")
    ficha = fonte.buscar(achado[0], **partes)
    assert ficha is not None and ficha.escolas and ficha.turmas
    assert ficha.escolas[0].nome
    texto = json.dumps(ficha.para_dict()).lower()
    assert "estudantes_ids" not in texto and "cpf" not in texto and "@" not in texto


def test_o_arquivo_sql_esta_em_dia():
    """O SQL que vai para a equipe do EduTrilha é gerado das mesmas consultas que o Tutor executa."""
    from pathlib import Path

    arquivo = Path("specs/20261210-1200-ficha-do-professor/views_tutor_leitura.sql").read_text("utf-8")
    assert consultas.sql_das_views() in arquivo
    assert "PASSWORD :'senha'" in arquivo and "TROCAR" not in arquivo  # a senha vem de variável, nunca do arquivo


def test_conexao_por_partes_tem_prioridade_e_nao_monta_url(monkeypatch):
    monkeypatch.setenv("EDUTRILHA_DB_HOST", "h")
    monkeypatch.setenv("EDUTRILHA_DB_USER", "tutor_app")
    monkeypatch.setenv("EDUTRILHA_DB_NAME", "edutrilha")
    monkeypatch.setenv("EDUTRILHA_DB_PASSWORD", "s@nh@/com:chars!")
    monkeypatch.setenv("EDUTRILHA_DATABASE_URL", "postgresql://ignorado")
    c = fonte.conexao()
    assert c == {"host": "h", "user": "tutor_app", "dbname": "edutrilha", "password": "s@nh@/com:chars!"}
    assert fonte.url_do_banco()  # configurada


def test_sem_nada_configurado_a_ficha_fica_desligada():
    assert fonte.conexao() == "" and not fonte.url_do_banco()

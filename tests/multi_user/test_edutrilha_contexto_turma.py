"""Página da turma (R8): só a turma da Ficha (P10), sem id nem dado protegido (P11), nome social (P12), parte faltando (P13)."""

from __future__ import annotations

from datetime import date
import json
import os
from pathlib import Path

import pytest
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

from deeptutor.edutrilha.contexto import api as api_mod
from deeptutor.edutrilha.contexto.codigos import codigo_do_aluno
from deeptutor.edutrilha.contexto import bloco, consultas, turma
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma

TURMA = "11111111-1111-4111-8111-111111111111"
OUTRA = "22222222-2222-4222-8222-222222222222"
ID_A, ID_B, ID_C = "aaaaaaaa-0000-4000-8000-000000000001", "aaaaaaaa-0000-4000-8000-000000000002", "aaaaaaaa-0000-4000-8000-000000000003"


def _ficha():
    t = Turma(TURMA, "7º A", "FUNDAMENTAL_ANOS_FINAIS", "9º ano", "e1", "ESPECIALISTA", False,
              (Faixa("MT", "2", "Básico", None, 2), Faixa("MT", "3", "Proficiente", None, 1), Faixa("MT", "", "", None, 1)))
    return Ficha("p1", "Prof Sentinela", escolas=(Escola("e1", "EMEF Alencar", "PROFESSOR", "r1", "Rede Municipal"),), turmas=(t,))


DET = [{"turma_id": TURMA, "nome": "7º A", "etapa": "EF", "ano_escolar": "9º ano", "turno": "Matutino", "demonstracao": True,
        "escola_nome": "EMEF Alencar", "rede_nome": "Rede Municipal"}]
EST = [{"turma_id": TURMA, "estudante_id": ID_A, "nome": "Álvaro Souza", "situacao": "ATIVO"},
       {"turma_id": TURMA, "estudante_id": ID_B, "nome": "Beatriz Lima", "situacao": "ATIVO"},
       {"turma_id": TURMA, "estudante_id": ID_C, "nome": None, "situacao": "ATIVO"}]  # nome social ausente
RES = [{"estudante_id": ID_A, "componente": "MT", "faixa": 2, "nome_da_faixa": "Básico", "proficiencia": "250.5", "nivel": 3},
       {"estudante_id": ID_B, "componente": "MT", "faixa": 3, "nome_da_faixa": "Proficiente", "proficiencia": "280.0", "nivel": 5},
       {"estudante_id": ID_C, "componente": "MT", "faixa": 2, "nome_da_faixa": "Básico", "proficiencia": "240.0", "nivel": 2}]
OBJ = [{"componente": "MT", "faixa": 2, "nivel": 3, "descricao": "Resolver problemas."}, {"componente": "MT", "faixa": 2, "nivel": 2, "descricao": "Reconhecer frações."},
       {"componente": "MT", "faixa": 3, "nivel": 5, "descricao": ""}]
PER = [{"ano": 2026, "escopo": "REDE", "numero": 2, "rotulo": "2º Bimestre", "inicio": date(2026, 4, 21), "fim": date(2026, 7, 8)},
       {"ano": 2026, "escopo": "REDE", "numero": 1, "rotulo": "1º Bimestre", "inicio": date(2026, 2, 1), "fim": date(2026, 4, 20)}]


def _pagina(**kw):
    args = dict(detalhes=DET, estudantes=EST, resultados=RES, objetivos=OBJ, periodos=PER, hoje=date(2026, 5, 10))
    args.update(kw)
    return turma.montar_pagina(_ficha(), TURMA, **args)


def test_pagina_traz_turma_escola_periodo_estacoes_e_alunos_pelo_nome():
    p = _pagina()
    assert p["turma"] == {"id": TURMA, "nome": "7º A", "etapa": "EF", "ano": "9º ano", "turno": "Matutino", "demonstracao": True,
                          "escola": "EMEF Alencar", "rede": "Rede Municipal"}
    assert p["periodo_letivo"]["ano"] == 2026
    assert [(x["rotulo"], x["atual"]) for x in p["periodo_letivo"]["periodos"]] == [("1º Bimestre", False), ("2º Bimestre", True)]
    assert p["total_alunos"] == 3
    basico = next(e for e in p["estacoes"] if e["faixa"] == "2")
    assert basico["nome"] == "Básico" and basico["quantidade"] == 2 and basico["proxima"] == "Proficiente"
    assert [o["nivel"] for o in basico["objetivos"]] == [2, 3]  # em ordem de nível
    assert [a["nome"] for a in basico["alunos"]] == ["Álvaro Souza", "Estudante"]
    prof = next(e for e in p["estacoes"] if e["faixa"] == "3")
    assert prof["proxima"] is None and prof["objetivos"] == []  # texto vazio é omitido
    assert [a["nome"] for a in p["alunos"]] == ["Álvaro Souza", "Beatriz Lima", "Estudante"]
    assert p["alunos"][0]["estacoes"][0] == {"componente": "MT", "faixa": "2", "estacao": "Básico", "proficiencia": 250.5, "nivel": 3}


def test_nao_ha_estudante_id_nem_dado_protegido_na_resposta_P11():
    texto = json.dumps(_pagina(), ensure_ascii=False).lower()
    for proibido in (ID_A, ID_B, ID_C, "estudante_id", "cpf", "matricula", "nascimento", "laudo", "tags", "saude", "sentinela"):
        assert proibido not in texto


def test_nome_social_nunca_vira_nome_civil_P12():
    # a view só entrega o nome social quando o aluno o usa; sem ele, o nome é nulo e vira "Estudante"
    p = _pagina()
    assert "Estudante" in [a["nome"] for a in p["alunos"]]
    sql = consultas.CORPOS_TURMA["turma_estudantes"]
    assert "WHEN s.usa_nome_social THEN NULLIF(s.nome_exibicao, '')" in sql


def test_turma_alheia_nao_tem_pagina_P10():
    assert turma.montar_pagina(_ficha(), OUTRA, DET, EST, RES, OBJ, PER) is None
    assert turma.ler_turma(_ficha(), OUTRA) is None
    assert turma.ler_turma(None, TURMA) is None
    assert turma.nomes_dos_codigos(None, [codigo_do_aluno(ID_A)]) is None
    assert turma.nomes_dos_codigos(_ficha(), []) is None


def test_parte_faltando_nao_quebra_P13():
    p = turma.montar_pagina(_ficha(), TURMA, [], [], [], [], [], hoje=date(2026, 5, 10))
    assert p["periodo_letivo"] is None and p["alunos"] == [] and p["total_alunos"] == 0
    assert p["turma"]["escola"] == "EMEF Alencar" and p["turma"]["ano"] == "9º ano"  # cai nos dados da Ficha
    assert all(e["objetivos"] == [] and e["alunos"] == [] for e in p["estacoes"])


def test_aluno_sem_resultado_aparece_sem_estacao():
    p = _pagina(resultados=RES[:1])
    beatriz = next(a for a in p["alunos"] if a["nome"] == "Beatriz Lima")
    assert beatriz["estacoes"] == []


def test_rotulo_ano_e_unico():
    assert bloco.rotulo_ano("5") == "5º ano" and bloco.rotulo_ano("5º ano") == "5º ano" and bloco.rotulo_ano("3ª série") == "3ª série"
    assert bloco.rotulo_ano("") == ""


def test_sql_da_turma_esta_em_dia_e_sem_dado_pessoal():
    arquivo = Path("specs/20261211-1000-contexto-da-conversa/views_turma.sql").read_text("utf-8")
    assert consultas.sql_das_views(consultas.CORPOS_TURMA) in arquivo
    sql = " ".join(consultas.CORPOS_TURMA.values()).lower()
    for proibido in ("cpf", "data_nascimento", "matricula", "laudo", "possui_laudo", "tags_de_perfil", "bio", "genero"):
        assert proibido not in sql


def test_rota_da_turma_so_entrega_a_turma_da_ficha(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(api_mod, "ficha_da_conta", lambda uid: _ficha())
    chamadas = []

    def falso(ficha, tid):
        chamadas.append(tid)
        return turma.montar_pagina(ficha, tid, DET, EST, RES, OBJ, PER) if ficha else None

    monkeypatch.setattr(api_mod, "ler_turma", falso)
    prof = _professor(tutor)
    r = prof.get(f"/api/edutrilha/contexto/turma/{TURMA}").json()
    assert r["disponivel"] and r["turma"]["nome"] == "7º A" and len(r["alunos"]) == 3
    assert prof.get(f"/api/edutrilha/contexto/turma/{OUTRA}").json() == {"disponivel": False}
    assert prof.get("/api/edutrilha/contexto/turma/nao-e-uuid").json() == {"disponivel": False}
    assert chamadas == [TURMA, OUTRA]  # a turma alheia chega a ler_turma, que a recusa sem tocar no banco (P10); o id inválido nem chega


@pytest.mark.skipif(not os.environ.get("EDUTRILHA_TEST_DB_HOST"), reason="sem banco de desenvolvimento do EduTrilha")
def test_contra_o_banco_de_desenvolvimento(monkeypatch):
    """Somente leitura, pelas views (ou no modo cru). Confere só contagens; nenhum nome é impresso."""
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
            "SELECT turma_id::text FROM trilhas.grupos WHERE deleted_at IS NULL AND faixa IS NOT NULL GROUP BY 1 ORDER BY count(*) DESC LIMIT 1"
        ).fetchone()
    if achado is None:
        pytest.skip("sem turma com estações")
    t = Turma(achado[0], "Turma", faixas=tuple(Faixa(c, str(f), "F", None, 5) for c in ("LP", "MT") for f in (1, 2, 3, 4)))
    ficha = Ficha("p", escolas=(Escola("e", "Escola"),), turmas=(t,))
    pagina = turma.ler_turma(ficha, achado[0])
    assert pagina is not None and pagina["total_alunos"] > 0
    assert pagina["periodo_letivo"] and pagina["periodo_letivo"]["periodos"]
    assert any(e["objetivos"] for e in pagina["estacoes"])
    assert all(a["nome"] for a in pagina["alunos"])
    assert "estudante_id" not in json.dumps(pagina)


def test_resolver_codigos_casa_so_o_que_e_inequivoco():
    linhas = [{"estudante_id": ID_A, "nome": "Álvaro Souza"}, {"estudante_id": ID_B, "nome": "Beatriz Lima"}, {"estudante_id": ID_C, "nome": None}]
    ca, cb, cc = (codigo_do_aluno(i) for i in (ID_A, ID_B, ID_C))
    r = turma.resolver_codigos(linhas, [ca, cb, cc, "ALUNO_FFFFFFFFFF"])
    assert r == {ca: "Álvaro Souza", cb: "Beatriz Lima", cc: "Estudante"}  # sem nome social: nunca o nome civil
    # homônimo de código (impossível na prática, mas nunca mostramos o nome de outra pessoa)
    ambiguas = linhas + [{"estudante_id": ID_A + "x", "nome": "Outro"}]
    monkey = turma.codigo_do_aluno
    turma.codigo_do_aluno = lambda eid: ca if eid in (ID_A, ID_A + "x") else monkey(eid)
    try:
        assert ca not in turma.resolver_codigos(ambiguas, [ca])
    finally:
        turma.codigo_do_aluno = monkey

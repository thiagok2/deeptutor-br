"""Painel do gestor (specs/20261226-2350-painel-do-gestor): uso por conta, alcance e rota."""

from __future__ import annotations

from contextlib import closing
import json
import sqlite3

import pytest

from deeptutor.edutrilha import ficha as ficha_mod
from deeptutor.edutrilha.ficha.modelos import Escola
from deeptutor.edutrilha.gestor.rede import RedeDoGestor
from deeptutor.edutrilha.painel import aprendizagem, gestor, uso
from deeptutor.edutrilha.papel import GESTOR_ESCOLAR, GESTOR_REDE, Papel
from tests.multi_user.test_edutrilha_cota_api import _admin  # noqa: F401
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/painel/gestor"
AGORA = 1_800_000_000.0
DIA = 86400.0


@pytest.fixture(autouse=True)
def _limpa():
    gestor.limpar_cache()
    yield
    gestor.limpar_cache()


def _historico(raiz, mensagens):
    raiz.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(raiz / "chat_history.db")) as conn:
        conn.execute("create table messages (id integer primary key, session_id text, role text, created_at real)")
        conn.executemany("insert into messages (session_id, role, created_at) values (?, ?, ?)", mensagens)
        conn.commit()


def _gasto(raiz, chamadas):
    raiz.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(raiz / "usage.sqlite3")) as conn:
        conn.execute("create table llm_calls (call_id text primary key, started_at real, usage_json text)")
        conn.executemany(
            "insert into llm_calls values (?, ?, ?)",
            [(f"c{i}", t, json.dumps({"total_tokens": n})) for i, (t, n) in enumerate(chamadas)],
        )
        conn.commit()


# --- uso de uma conta ------------------------------------------------------------------------------


def test_conta_sem_arquivos_da_zeros(tmp_path):
    u = uso.uso_da_conta("p1", AGORA - 7 * DIA, raiz=tmp_path)
    assert u == uso.Uso(0, 0, 0)
    assert not u.ativo


def test_conta_conta_so_a_janela(tmp_path):
    desde = AGORA - 7 * DIA
    _historico(
        tmp_path,
        [
            ("s1", "user", AGORA - DIA),
            ("s1", "assistant", AGORA - DIA),
            ("s2", "user", AGORA - 2 * DIA),
            ("s2", "assistant", AGORA - 2 * DIA),
            ("s2", "assistant", AGORA - 2 * DIA),
            ("velha", "assistant", AGORA - 10 * DIA),
        ],
    )
    _gasto(tmp_path, [(AGORA - DIA, 1000), (AGORA - 3 * DIA, 500), (AGORA - 9 * DIA, 9999)])
    u = uso.uso_da_conta("p1", desde, raiz=tmp_path)
    assert u == uso.Uso(conversas=2, respostas=3, tokens=1500)
    assert u.ativo


def test_arquivo_ilegivel_vira_none(tmp_path):
    (tmp_path / "chat_history.db").write_text("não é sqlite")
    assert uso.uso_da_conta("p1", AGORA, raiz=tmp_path) is None


# --- alcance -------------------------------------------------------------------------------------

CONTAS = [
    {"id": "p1", "role": "user", "edutrilha_id": "1", "edutrilha_role": "DOCENTE"},
    {"id": "p2", "role": "user", "edutrilha_id": "2", "edutrilha_role": "DOCENTE"},
    {"id": "p3", "role": "user", "edutrilha_id": "3", "edutrilha_role": "DOCENTE"},
    {"id": "g1", "role": "user", "edutrilha_id": "9", "edutrilha_role": "GESTOR_REDE"},
    {"id": "e1", "role": "user", "edutrilha_id": "8", "edutrilha_role": "GESTOR_ESCOLAR"},
    {"id": "fora", "role": "user", "edutrilha_id": "7", "disabled": True},
]
ESC_A = Escola("A", "Escola A", rede_id="R1", rede_nome="Rede 1")
ESC_B = Escola("B", "Escola B", rede_id="R1", rede_nome="Rede 1")
ESC_C = Escola("C", "Escola C", rede_id="R2", rede_nome="Rede 2")
VINCULOS = {"1": (ESC_A,), "2": (ESC_B,), "3": (ESC_C,), "9": (ESC_A,), "8": (ESC_A,), "7": (ESC_A,)}


@pytest.fixture
def mundo(monkeypatch):
    monkeypatch.setattr(gestor, "_contas", lambda: [dict(c) for c in CONTAS if not c.get("disabled")])
    monkeypatch.setattr(ficha_mod, "escolas_dos_professores", lambda ids, **k: {i: VINCULOS.get(i, ()) for i in ids})
    escolas_de = {"e1": (ESC_A,), "g2": (ESC_A,)}
    monkeypatch.setattr(gestor, "_escolas_do_gestor", lambda papel: escolas_de.get(str(papel.conta), ()))
    redes_de = {"g1": [RedeDoGestor("GESTOR_REDE", "R1", "Rede 1", "MUNICIPAL", "AL")],
                "e1": [RedeDoGestor("GESTOR_ESCOLAR", "R1", "Rede 1", "MUNICIPAL", "AL", escola_id="A")]}

    def _redes(papel):
        if papel.como_rede:
            return [RedeDoGestor("", str(papel.rede_id), "Rede 2", "ESTADUAL", "AL")]
        return redes_de.get(str(papel.conta), [])

    monkeypatch.setattr(gestor, "_redes", _redes)


def test_gestor_da_rede_ve_a_rede(mundo):
    alc = gestor.contas_do_alcance(Papel(GESTOR_REDE, "g1", "GESTOR_REDE"))
    assert alc.tipo == "rede" and alc.nome == "Rede 1"
    assert {c for c, _ in alc.contas} == {"p1", "p2", "g1", "e1"}


def test_gestor_escolar_ve_so_a_escola(mundo):
    """P2: nada de outra escola, mesmo da mesma rede."""
    alc = gestor.contas_do_alcance(Papel(GESTOR_ESCOLAR, "e1", "GESTOR_ESCOLAR"))
    assert alc.tipo == "escola" and alc.nome == "Escola A"
    assert {c for c, _ in alc.contas} == {"p1", "g1", "e1"}


def test_admin_como_gestor_da_rede_ve_a_escolhida(mundo):
    alc = gestor.contas_do_alcance(Papel(GESTOR_REDE, None, "GESTOR_REDE", "R2"))
    assert {c for c, _ in alc.contas} == {"p3"}


def test_gestor_sem_vinculo_nao_tem_alcance(mundo):
    assert gestor.contas_do_alcance(Papel(GESTOR_REDE, "sem-ficha", "GESTOR_REDE")) is None


def test_gestor_da_rede_sem_vinculo_usa_as_escolas_da_ficha(mundo):
    alc = gestor.contas_do_alcance(Papel(GESTOR_REDE, "g2", "GESTOR_REDE"))
    assert alc.nome == "Rede 1" and {c for c, _ in alc.contas} == {"p1", "p2", "g1", "e1"}


def test_resumo_soma_e_marca_parcial(mundo, monkeypatch):
    usos = {"p1": uso.Uso(2, 5, 1000), "p2": uso.Uso(0, 0, 0), "g1": None, "e1": uso.Uso(1, 1, 10), "p3": uso.Uso(1, 2, 7)}
    monkeypatch.setattr(uso, "uso_da_conta", lambda conta, desde, **k: usos[conta])
    monkeypatch.setattr(gestor, "_turmas", lambda papel: (4, {"A", "B"}))
    feito = gestor.resumo(Papel(GESTOR_REDE, "g1", "GESTOR_REDE"), AGORA)
    a = feito["alcance"]
    assert (a["cadastrados"], a["ativos"], a["conversas"], a["respostas"], a["tokens"]) == (4, 2, 3, 6, 1010)
    assert a["parcial"] is True and a["professores"] == 2 and a["turmas"] == 4
    # p1 (Escola A) usou, p2 (Escola B) não; g1 ilegível; e1 é da Escola A.
    assert (a["escolas"], a["escolas_usando"], a["professores_ativos"]) == (2, 1, 1)
    g = feito["geral"]
    assert (g["cadastrados"], g["ativos"], g["tokens"]) == (5, 3, 1017)
    texto = json.dumps(feito)
    for c in CONTAS:  # P1: nenhum id de conta
        assert f'"{c["id"]}"' not in texto


def test_alcance_que_falha_nao_derruba_o_geral(mundo, monkeypatch):
    def quebra(papel):
        raise RuntimeError("banco fora")

    monkeypatch.setattr(gestor, "contas_do_alcance", quebra)
    monkeypatch.setattr(uso, "uso_da_conta", lambda conta, desde, **k: uso.Uso())
    feito = gestor.resumo(Papel(GESTOR_REDE, "g1", "GESTOR_REDE"), AGORA)
    assert feito["alcance"] is None
    assert feito["geral"]["cadastrados"] == 5


def test_resumo_traz_as_questoes_e_a_falha_nao_derruba(mundo, monkeypatch):
    from deeptutor.edutrilha.painel import numeros

    monkeypatch.setattr(numeros, "questoes", lambda agora: {"total": 2721, "portugues": 1300, "matematica": 1421})
    papel = Papel(GESTOR_REDE, "g1", "GESTOR_REDE")
    assert gestor.resumo(papel, AGORA)["questoes"]["total"] == 2721

    def quebra(agora):
        raise RuntimeError("banco fora")

    gestor.limpar_cache()
    monkeypatch.setattr(numeros, "questoes", quebra)
    feito = gestor.resumo(papel, AGORA)
    assert feito["questoes"] is None and feito["alcance"]


def test_gestor_da_rede_ativo_nao_conta_como_escola_usando():
    alc = gestor.Alcance("rede", "R", (("g", "GESTOR_REDE"), ("p", "DOCENTE")), frozenset({"R1"}),
                         (("g", frozenset({"A"})), ("p", frozenset({"B", "sem-turma"}))))
    assert gestor._escolas_usando(alc, {"g", "p"}, {"A", "B"}) == 1


# --- aprendizagem e metas (pedido de 02/01) ---------------------------------------------------------


def _faixa(rodada, nome, alunos, componente="LP", letivo=2026, escola="A"):
    return {"escola_id": escola, "componente": componente, "ano_avaliado": "5º ano", "ano_letivo": letivo,
            "rodada": rodada, "nome_da_rodada": f"r{rodada}", "demonstracao": False, "faixa": 1,
            "nome_da_faixa": nome, "alunos": alunos}


def test_diagnostico_compara_a_ultima_rodada_com_a_primeira():
    feito = aprendizagem.resumir_diagnostico([
        _faixa(1, "Insuficiente", 5), _faixa(1, "Proficiente", 5),
        _faixa(4, "Insuficiente", 2), _faixa(4, "Básico", 2), _faixa(4, "Proficiente", 4), _faixa(4, "Avançado", 2, escola="B"),
        _faixa(1, "Básico", 3, "MT"),
        _faixa(4, "Insuficiente", 99, letivo=2025),  # ano letivo passado não entra
    ])
    lp, mt = feito["itens"]
    assert lp == {"ano": "5º ano", "componente": "LP", "rodada": "r4", "alunos": 10, "adequado_pct": 60,
                  "insuficiente": 2, "adequado_pct_inicial": 50}
    assert mt["adequado_pct_inicial"] is None  # uma rodada só: sem comparação
    assert aprendizagem.resumir_diagnostico([]) is None


def _meta(escola, ideb, meta, etapa="ANOS_INICIAIS", edicao=2025):
    return {"escola_id": escola, "escola_nome": escola, "etapa": etapa, "edicao": edicao, "ideb": ideb,
            "meta_edicao": edicao + 2, "meta_ideb": meta}


def test_metas_contam_quem_chegou_quem_esta_perto_e_as_mais_distantes():
    iniciais, finais = aprendizagem.resumir_metas([
        _meta("A", "6.0", "6.0"), _meta("B", "5.7", "6.0"), _meta("C", "5.0", "6.0"), _meta("D", "4.0", "6.0"),
        _meta("E", "5.2", "6.0"), _meta("velha", "3.0", "6.0", edicao=2019),
        _meta("A", "4.3", "5.0", "ANOS_FINAIS"),
    ])
    assert (iniciais["escolas"], iniciais["na_meta"], iniciais["perto"], iniciais["meta_edicao"]) == (5, 1, 1, 2027)
    assert [e["escola"] for e in iniciais["distantes"]] == ["D", "C", "E"]
    assert finais["unica"] == {"escola": "A", "ideb": 4.3, "meta": 5.0, "falta": 0.7, "link": None}
    com_codigo = aprendizagem.resumir_metas([{**_meta("A", "4.3", "5.0"), "codigo_inep": "27034755"}])[0]["unica"]
    assert com_codigo["link"].endswith("/observatorio/escola/27034755")


def test_sem_banco_o_bloco_nao_aparece(monkeypatch):
    monkeypatch.setattr(aprendizagem.fonte, "consultar", lambda sql, args=(): None)
    assert aprendizagem.ler("rede", {"R1"}) is None
    assert aprendizagem.ler("escola", {"A"}) is None


def test_sql_do_gestor_esta_em_dia_e_so_tem_totais():
    from pathlib import Path

    from deeptutor.edutrilha.contexto.consultas import sql_das_views

    arquivo = Path("specs/20270102-1500-indicadores-do-gestor/views_gestor.sql").read_text("utf-8")
    assert sql_das_views(aprendizagem.CORPOS) in arquivo
    for proibido in ("estudante", "turma_id", "cpf"):
        assert proibido not in " ".join(aprendizagem.CORPOS.values()).lower()


# --- rota ----------------------------------------------------------------------------------------


def test_rota_docente_recebe_403(tutor, catalogo):  # noqa: F811
    assert _professor(tutor).get(BASE).status_code == 403


def test_rota_do_gestor(tutor, catalogo, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha import catalogo as catalogo_mod, papel as papel_mod

    cliente = _professor(tutor)
    monkeypatch.setattr(papel_mod, "papel_da_tela", lambda: Papel(GESTOR_ESCOLAR, "e1", "GESTOR_ESCOLAR"))
    monkeypatch.setattr(papel_mod, "pode_modo_professor", lambda papel: True)
    monkeypatch.setattr(catalogo_mod, "normas_da_rede", lambda papel: "normas-maceio")
    monkeypatch.setattr(gestor, "resumo", lambda papel, agora=None: {"dias": 7, "alcance": None, "geral": None})
    r = cliente.get(BASE)
    assert r.status_code == 200
    assert r.json()["acoes"] == {
        "normas": True,
        "modo_professor": True,
        "equipe": False,
        "leitura": True,
        "escrita": True,
    }


# --- Leitura imersiva e Escrita com IA (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D7) ---------


def test_ferramentas_pela_politica_do_modo_gestor():
    from deeptutor.edutrilha.painel.api import _ferramentas_do_gestor

    assert _ferramentas_do_gestor(Papel(GESTOR_ESCOLAR, "e1", "GESTOR_ESCOLAR")) == {"leitura": True, "escrita": True}
    assert _ferramentas_do_gestor(Papel(GESTOR_REDE, "g1", "GESTOR_REDE")) == {"leitura": True, "escrita": True}
    # o administrador "como gestor da rede": sem conta e sem perfil gravado
    assert _ferramentas_do_gestor(Papel(GESTOR_REDE, None, None, "r1")) == {"leitura": True, "escrita": True}


def test_ferramentas_seguem_a_politica(monkeypatch):
    from deeptutor.edutrilha import politica_docente
    from deeptutor.edutrilha.painel.api import _ferramentas_do_gestor

    sem_leitura = {"allowed_surfaces": ["chat", "books", "escrita_ia"], "allowed_capabilities": ["chat"]}
    monkeypatch.setattr(politica_docente, "politica_do_perfil", lambda perfil, modo=None: sem_leitura)
    assert _ferramentas_do_gestor(Papel(GESTOR_REDE, "g1", "GESTOR_REDE")) == {"leitura": False, "escrita": True}


def test_ferramentas_falham_fechadas(monkeypatch):
    from deeptutor.edutrilha import politica_docente
    from deeptutor.edutrilha.painel.api import _ferramentas_do_gestor

    def quebra(perfil, modo=None):
        raise RuntimeError("política ilegível")

    monkeypatch.setattr(politica_docente, "politica_do_perfil", quebra)
    assert _ferramentas_do_gestor(Papel(GESTOR_REDE, "g1", "GESTOR_REDE")) == {"leitura": False, "escrita": False}

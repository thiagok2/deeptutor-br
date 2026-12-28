"""Alcance da conta (spec 20261226-1810, D1–D2): quais turmas cada perfil usa no modo professor."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from deeptutor.edutrilha.contexto import alcance, ligacao
from deeptutor.edutrilha.contexto import api as api_mod
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma
from deeptutor.edutrilha.gestor.rede import RedeDoGestor
from deeptutor.edutrilha.papel import Papel
from tests.multi_user.edutrilha_papel import ADMIN, na_tela

G7 = Papel("gestor_rede", "g7", "GESTOR_REDE")
T1 = "11111111-1111-4111-8111-111111111111"
T2 = "22222222-2222-4222-8222-222222222222"
T3 = "33333333-3333-4333-8333-333333333333"
FORA = "99999999-9999-4999-8999-999999999999"


def _turma(tid, escola, nome, ano="9º ano"):
    return {"turma_id": tid, "nome": nome, "etapa": "EF", "ano_escolar": ano, "escola_id": escola,
            "escola_nome": {"e1": "Escola Rui Palmeira", "e2": "Escola Jaime Amorim"}[escola],
            "rede_nome": "Rede Municipal de Maceió", "demonstracao": False}


TURMAS = [_turma(T1, "e1", "9º A"), _turma(T2, "e2", "9º B"), _turma(T3, "e1", "5º A", "5º ano")]
FAIXAS = [{"turma_id": T1, "componente": "MT", "faixa": 2, "nome_da_faixa": "Básico", "nivel_complexidade": None, "quantidade": 3}]


@pytest.fixture(autouse=True)
def _limpa(monkeypatch):
    alcance.limpar_cache()
    monkeypatch.setattr(alcance, "_pessoa", lambda conta: f"pessoa-{conta}")
    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda conta: None)
    yield
    alcance.limpar_cache()


def _perfil(monkeypatch, perfil):
    monkeypatch.setattr(alcance, "_perfil", lambda conta: perfil)


def _vinculos(monkeypatch, *vinculos):
    monkeypatch.setattr("deeptutor.edutrilha.gestor.rede.redes_do_gestor", lambda pessoa: list(vinculos))


def _rede(funcao, rede_id="r1", escola_id=""):
    return RedeDoGestor(funcao, rede_id, "Rede Municipal de Maceió", "MUNICIPAL", "AL", "Maceió", "2704302", escola_id)


def test_docente_usa_a_propria_ficha(monkeypatch):
    _perfil(monkeypatch, "DOCENTE")
    propria = Ficha("p", turmas=(Turma(T1, "9º A"),))
    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda conta: propria)
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: pytest.fail("docente não consulta o alcance"))
    assert alcance.ficha_do_alcance("d1") is propria


def test_gestor_da_rede_alcanca_as_turmas_da_rede_agrupadas_por_escola(monkeypatch):
    _perfil(monkeypatch, "GESTOR_REDE")
    _vinculos(monkeypatch, _rede("GESTOR_REDE"))
    pedidos = []
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: pedidos.append((r, e)) or (TURMAS, FAIXAS))
    ficha = alcance.ficha_do_alcance("g1")
    assert pedidos == [(["r1"], [])]
    assert {t.turma_id for t in ficha.turmas} == {T1, T2, T3}
    assert [e.nome for e in ficha.escolas] == ["Escola Jaime Amorim", "Escola Rui Palmeira"]
    t1 = next(t for t in ficha.turmas if t.turma_id == T1)
    assert t1.faixas == (Faixa("MT", "2", "Básico", None, 3),)
    assert alcance.alcanca_turmas("g1") is True


def test_gestor_escolar_alcanca_so_a_escola_do_vinculo(monkeypatch):
    _perfil(monkeypatch, "GESTOR_ESCOLAR")
    _vinculos(monkeypatch, _rede("GESTOR_ESCOLAR", escola_id="e1"), _rede("DOCENTE", escola_id="e2"))
    pedidos = []
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: pedidos.append((r, e)) or ([t for t in TURMAS if t["escola_id"] in e], []))
    ficha = alcance.ficha_do_alcance("g2")
    assert pedidos == [([], ["e1"])]
    assert {t.turma_id for t in ficha.turmas} == {T1, T3}
    assert [e.escola_id for e in ficha.escolas] == ["e1"]


def test_gestor_sem_vinculo_nao_alcanca_nada(monkeypatch):
    _perfil(monkeypatch, "GESTOR_REDE")
    _vinculos(monkeypatch)
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: pytest.fail("sem vínculo não consulta"))
    ficha = alcance.ficha_do_alcance("g3")
    assert ficha is not None and ficha.turmas == ()
    assert alcance.alcanca_turmas("g3") is False


def test_turma_em_que_o_gestor_tambem_da_aula_continua(monkeypatch):
    _perfil(monkeypatch, "GESTOR_ESCOLAR")
    _vinculos(monkeypatch, _rede("GESTOR_ESCOLAR", escola_id="e1"))
    propria = Ficha("p", "Ana", escolas=(Escola("e9", "Outra escola"),), turmas=(Turma(FORA, "8º C", escola_id="e9"),))
    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda conta: propria)
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: ([TURMAS[0]], []))
    ficha = alcance.ficha_do_alcance("g4")
    assert {t.turma_id for t in ficha.turmas} == {T1, FORA}
    assert {e.escola_id for e in ficha.escolas} == {"e1", "e9"}
    assert ficha.nome_exibicao == "Ana"


def test_banco_fora_usa_a_ultima_copia_marcada(monkeypatch):
    _perfil(monkeypatch, "GESTOR_REDE")
    _vinculos(monkeypatch, _rede("GESTOR_REDE"))
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: (TURMAS, []))
    assert alcance.ficha_do_alcance("g5", agora=1000).atual is True
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: None)
    copia = alcance.ficha_do_alcance("g5", agora=1000 + alcance.VALIDADE_SEGUNDOS + 1)
    assert copia.atual is False and len(copia.turmas) == 3


def test_recortar_deixa_so_a_turma_e_a_escola_dela(monkeypatch):
    _perfil(monkeypatch, "GESTOR_REDE")
    _vinculos(monkeypatch, _rede("GESTOR_REDE"))
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: (TURMAS, []))
    recorte = alcance.recortar(alcance.ficha_do_alcance("g6"), T2)
    assert [t.turma_id for t in recorte.turmas] == [T2]
    assert [e.escola_id for e in recorte.escolas] == ["e2"]
    assert alcance.recortar(recorte, FORA).turmas == ()


# --- fora do alcance, nada (R3) ---


@pytest.fixture
def gestor_da_rede(monkeypatch):
    _perfil(monkeypatch, "GESTOR_REDE")
    _vinculos(monkeypatch, _rede("GESTOR_REDE"))
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: (TURMAS, FAIXAS))
    na_tela(monkeypatch, G7)


def test_especialista_so_para_turma_do_alcance(gestor_da_rede, monkeypatch):
    from deeptutor.edutrilha.contexto import parceiro

    pedidas = []
    monkeypatch.setattr(parceiro, "parceiro_da_selecao", lambda ficha, sel: pedidas.append(ficha) or None)
    ligacao._parceiro_da_turma(G7, Selecao.de_dict({"turma_id": T2}))
    assert {t.turma_id for t in pedidas[0].turmas} == {T1, T2, T3}


def test_pagina_da_turma_recusa_turma_de_fora(gestor_da_rede, monkeypatch):
    vistas = []
    monkeypatch.setattr(api_mod, "ler_turma", lambda ficha, tid: vistas.append(tid) or (None if tid not in {t.turma_id for t in ficha.turmas} else {"disponivel": True}))
    assert asyncio.run(api_mod.turma(T2)) == {"disponivel": True}
    assert asyncio.run(api_mod.turma(FORA)) == {"disponivel": False}


def test_rota_de_turmas_devolve_o_alcance_so_para_quem_ve_turmas(gestor_da_rede, monkeypatch):
    resposta = asyncio.run(api_mod.turmas_do_alcance())
    assert {t["id"] for t in resposta["ficha"]["turmas"]} == {T1, T2, T3}
    assert {e["nome"] for e in resposta["ficha"]["escolas"]} == {"Escola Rui Palmeira", "Escola Jaime Amorim"}
    na_tela(monkeypatch, ADMIN)
    assert asyncio.run(api_mod.turmas_do_alcance()) == {"ficha": None}


def test_modo_professor_do_gestor_da_rede_sem_turma_propria(gestor_da_rede, monkeypatch):
    from deeptutor.edutrilha.gestor import acesso

    from deeptutor.edutrilha import papel

    monkeypatch.setattr(acesso, "parceiro_do_turno", lambda uid: "parceiro-do-gestor-maceio")
    assert papel.pode_modo_professor(G7) is True and papel.ve_turmas(G7) is True
    payload = {"content": "oi", "config": {"edutrilha_contexto": {"turma_id": T2}, ligacao.MODO_CHAVE: ligacao.MODO_PROFESSOR}}
    saida = ligacao.aplicar({"guiada": True}, payload)
    assert saida[ligacao.CHAVE] == {"turma_id": T2}


def test_consultas_do_alcance_usam_as_views_e_a_tabela_ja_permitidas():
    from deeptutor.edutrilha.contexto import consultas

    sql = consultas.montar("turma_detalhes", "views", por_escolas=True)
    assert sql == "SELECT * FROM tutor_leitura.turma_detalhes WHERE escola_id = ANY(%s::uuid[])"
    assert "identidade.escolas" in consultas.ESCOLAS_DAS_REDES and "nome" not in consultas.ESCOLAS_DAS_REDES.split("FROM")[0]


# --- bloco, especialistas e registro (D3–D5) ---


def test_bloco_do_gestor_fala_da_turma_e_do_perfil(gestor_da_rede, monkeypatch):
    from deeptutor.edutrilha.contexto.bloco import montar_bloco

    recorte = alcance.recortar(alcance.ficha_do_alcance("g7"), T2)
    bloco = montar_bloco(recorte, Selecao.de_dict({"turma_id": T2}), None, "GESTOR_REDE")
    assert "Perfil: gestor de rede, consultando a turma no lugar do professor." in bloco
    assert "Escola Jaime Amorim" in bloco and "Rui Palmeira" not in bloco


def test_texto_do_contexto_do_gestor_usa_o_recorte(gestor_da_rede, monkeypatch):
    from deeptutor.edutrilha.contexto import bloco as bloco_mod

    vistos = []
    monkeypatch.setattr(ligacao, "montar_bloco", lambda ficha, sel, dados, perfil: vistos.append((ficha, perfil)) or "")
    ligacao.texto_do_contexto(G7, {"turma_id": T2}, "", autor_id="g7")
    ficha, perfil = vistos[0]
    assert [t.turma_id for t in ficha.turmas] == [T2] and perfil == "GESTOR_REDE"
    assert bloco_mod  # o docente segue com a Ficha inteira (test_edutrilha_contexto_ligacao)


def test_login_concede_os_especialistas_do_mapa(monkeypatch):
    from deeptutor.edutrilha.contexto.parceiro import todos_os_especialistas

    assert todos_os_especialistas() == [
        "parceiro-de-matem-tica-9-ano", "parceiro-de-l-ngua-portuguesa-9-ano",
        "parceiro-de-matem-tica-5-ano", "parceiro-de-l-ngua-portuguesa-5-ano",
        "parceiro-de-matem-tica-4-ano", "parceiro-de-l-ngua-portuguesa-4-ano",  # spec 20261227-1700
        "parceiro-de-matem-tica-3-ano", "parceiro-de-l-ngua-portuguesa-3-ano",
        "parceiro-de-matem-tica-8-ano", "parceiro-de-l-ngua-portuguesa-8-ano",
        "parceiro-de-matem-tica-7-ano", "parceiro-de-l-ngua-portuguesa-7-ano",
        "parceiro-de-matem-tica-6-ano", "parceiro-de-l-ngua-portuguesa-6-ano",
        "parceiro-de-matem-tica-2-ano", "parceiro-de-l-ngua-portuguesa-2-ano",
        "parceiro-de-matem-tica-1-ano", "parceiro-de-l-ngua-portuguesa-1-ano",
    ]


def test_registro_uma_vez_por_turma_e_dia_e_so_do_alcance(gestor_da_rede, monkeypatch):
    gravados = []
    monkeypatch.setattr("deeptutor.multi_user.audit.log_usage", lambda *a, **k: gravados.append(a))
    ligacao._consultas_registradas.clear()
    ligacao.registrar_consulta_do_gestor(G7, T2)
    ligacao.registrar_consulta_do_gestor(G7, T2)
    ligacao.registrar_consulta_do_gestor(G7, FORA)
    assert gravados == [("edutrilha_turma", T2, "consulta_do_gestor", {"escola_id": "e2"})]

"""De/para turma e componente -> parceiro (spec roteamento-parceiro): o servidor decide, o navegador não."""

from __future__ import annotations

import pytest

from tests.multi_user.edutrilha_papel import DOCENTE, na_tela

from deeptutor.edutrilha.contexto import ligacao, parceiro
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma

T9 = "11111111-1111-4111-8111-111111111111"
T7 = "22222222-2222-4222-8222-222222222222"
TMISTA = "33333333-3333-4333-8333-333333333333"
GUIADA = {"allowed_capabilities": ["chat"], "guiada": True}
PARCEIRO = "parceiro-de-matem-tica-9-ano"


def _ficha():
    turmas = (
        Turma(T9, "9º A", "ENSINO_FUNDAMENTAL", "9º ano", "e1", "", False, (Faixa("MT", "2", "Básico", None, 3),)),
        Turma(T7, "1ª A", "ENSINO_MEDIO", "1ª série", "e1", "", False, (Faixa("MT", "2", "Básico", None, 3),)),
        Turma(TMISTA, "9º B", "ENSINO_FUNDAMENTAL", "9º ano", "e1", "", False,
              (Faixa("MT", "2", "Básico", None, 1), Faixa("LP", "2", "Básico", None, 1))),
    )
    return Ficha("p1", "Maria", escolas=(Escola("e1", "EMEF"),), turmas=turmas)


def test_ano_chave_aceita_os_formatos_do_banco():
    assert parceiro.ano_chave("9º ano") == "9"
    assert parceiro.ano_chave("9") == "9"
    assert parceiro.ano_chave("3ª série") == "3S"
    assert parceiro.ano_chave("") == ""


def test_componente_da_estacao_decide():
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(T9, "MT", "2")) == PARCEIRO


def test_turma_com_um_componente_sem_estacao():
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(T9)) == PARCEIRO


def test_turma_com_dois_componentes_sem_estacao_fica_sem_parceiro():
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(TMISTA)) is None
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(TMISTA, "MT", "2")) == PARCEIRO


def test_sem_par_no_mapa_ou_sem_turma():
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(T7, "MT", "2")) is None  # ensino médio ainda não tem (o 7º ano ganhou parceiro na spec 20261227-1700)
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(T9, "CN", "2")) is None  # Ciências ainda não tem
    assert parceiro.parceiro_da_selecao(None, Selecao(T9)) is None
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao()) is None


@pytest.fixture
def docente(monkeypatch):
    na_tela(monkeypatch, DOCENTE)
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: type("U", (), {"id": "u", "is_admin": False})())
    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda uid: _ficha())
    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": PARCEIRO}],
    )


def test_turno_do_docente_recebe_o_parceiro_do_de_para(docente):
    payload = {"content": "oi", "config": {"edutrilha_contexto": {"turma_id": T9, "componente": "MT", "faixa": "2"}}}
    assert ligacao.aplicar(GUIADA, payload)["consult_partner_id"] == PARCEIRO


def test_parceiro_mandado_pelo_navegador_e_descartado(docente):
    payload = {
        "content": "oi",
        "consult_partner_id": "outro-parceiro",
        "partner_discussion_group_id": "grupo",
        "config": {"edutrilha_contexto": {"turma_id": T7, "componente": "MT", "faixa": "2"}},
    }
    saida = ligacao.aplicar(GUIADA, payload)
    assert saida["consult_partner_id"] is None
    assert saida["partner_discussion_group_id"] is None


def test_sem_turma_nao_ha_parceiro(docente):
    saida = ligacao.aplicar(GUIADA, {"content": "oi", "consult_partner_id": "x"})
    assert saida["consult_partner_id"] is None


def test_erro_no_de_para_falha_aberta(docente, monkeypatch):
    def quebra(*_a, **_k):
        raise RuntimeError("banco fora")

    monkeypatch.setattr(parceiro, "parceiro_da_selecao", quebra)
    payload = {"content": "oi", "config": {"edutrilha_contexto": {"turma_id": T9}}}
    assert ligacao.aplicar(GUIADA, payload)["consult_partner_id"] is None


def test_parceiro_inexistente_ou_nao_atribuido_cai_no_chat_normal(docente, monkeypatch):
    """Em produção sem o parceiro (ou sem atribuição), a turma conversa normalmente, sem erro de consulta."""
    monkeypatch.setattr("deeptutor.multi_user.partner_access.visible_partner_cards", lambda: [])
    payload = {"content": "oi", "edutrilha_contexto": {"turma_id": "t1", "componente": "MT"}}
    assert ligacao.aplicar(GUIADA, payload)["consult_partner_id"] is None


def test_lp_do_9_ano_tem_par():
    assert parceiro.parceiro_da_selecao(_ficha(), Selecao(T9, "LP", "2")) == "parceiro-de-l-ngua-portuguesa-9-ano"

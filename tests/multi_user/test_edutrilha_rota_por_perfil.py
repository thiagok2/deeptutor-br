"""Consolidação da rota por perfil (spec 20261226-1810, R9), antes do alcance.

O resto do comportamento já é fixado em ``test_edutrilha_gestor.py`` (IBGE, UF, padrão Alagoas, docente sem
parceiro do gestor, destino do gestor vindo do servidor) e em ``test_edutrilha_contexto_ligacao.py`` (modo
professor conferido no servidor). Aqui ficam os casos que faltavam.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from tests.multi_user.edutrilha_papel import DOCENTE, na_tela

from deeptutor.edutrilha.contexto import ligacao

TURMA = "11111111-1111-4111-8111-111111111111"
GUIADA = {"allowed_capabilities": ["chat"], "guiada": True}


@pytest.fixture
def docente(monkeypatch):
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(id="d1", is_admin=False))
    na_tela(monkeypatch, DOCENTE)


def test_docente_o_parceiro_do_navegador_e_descartado_e_vem_da_turma(docente, monkeypatch):
    monkeypatch.setattr(ligacao, "_parceiro_da_turma", lambda papel, selecao: "parceiro-de-matem-tica-9-ano")
    payload = {
        "content": "oi",
        "consult_partner_id": "parceiro-do-gestor-maceio",
        "partner_discussion_group_id": "grupo-qualquer",
        "config": {"edutrilha_contexto": {"turma_id": TURMA, "componente": "MT", "faixa": "2"}},
    }
    saida = ligacao.aplicar(GUIADA, payload)
    assert saida["consult_partner_id"] == "parceiro-de-matem-tica-9-ano"
    assert saida["partner_discussion_group_id"] is None


def test_docente_sem_turma_fica_sem_parceiro_mesmo_pedindo(docente, monkeypatch):
    monkeypatch.setattr(ligacao, "_parceiro_da_turma", lambda papel, selecao: None)
    saida = ligacao.aplicar(GUIADA, {"content": "oi", "consult_partner_id": "parceiro-do-gestor-maceio"})
    assert saida["consult_partner_id"] is None

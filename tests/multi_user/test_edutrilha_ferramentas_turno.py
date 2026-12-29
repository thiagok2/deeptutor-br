"""Companheiro do Co-Writer fechado ao professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D3,
tarefa 4). Nenhum teste chama o modelo: só ``apply_learning_policy`` (antes do turno rodar)."""

from __future__ import annotations

from pathlib import Path

import pytest

from deeptutor.edutrilha.ferramentas import modo as modo_mod, turno
from deeptutor.edutrilha.politica_docente import POLITICA_DOCENTE, POLITICA_GESTOR
from deeptutor.multi_user import learning_access
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

NOTA = {"capability": "chat", "content": "melhore este parágrafo", "note_document_id": "0123abcd"}
BLOCO = {"capability": "chat", "content": "preencha", "note_generation": {"block_id": "b1"}}
COMUM = {"capability": "chat", "content": "oi"}


# --- a função ------------------------------------------------------------------------------------


@pytest.mark.parametrize("payload", [NOTA, BLOCO])
def test_docente_recusado_no_turno_da_nota(payload):
    with pytest.raises(PermissionError, match="ferramenta do gestor"):
        turno.conferir_turno(POLITICA_DOCENTE, payload)


@pytest.mark.parametrize("payload", [NOTA, BLOCO, COMUM])
def test_gestor_passa(payload):
    turno.conferir_turno(POLITICA_GESTOR, payload)


def test_turno_sem_nota_do_docente_passa():
    turno.conferir_turno(POLITICA_DOCENTE, COMUM)
    turno.conferir_turno(POLITICA_DOCENTE, {**COMUM, "note_document_id": None, "note_generation": None})


@pytest.mark.parametrize("policy", [None, {"allowed_surfaces": ["chat"]}])
def test_conta_fora_da_home_guiada_segue_o_upstream(policy):
    turno.conferir_turno(policy, NOTA)


# --- pela política, com contas -------------------------------------------------------------------


def _usuario(tutor, perfil, modo=None):  # noqa: F811
    from deeptutor.multi_user.context import set_current_user
    from deeptutor.multi_user.models import CurrentUser, UserScope

    client, connect = tutor
    connect(_ok([perfil]))
    user_id = _sign_in(client).json()["user_id"]
    if modo:
        assert modo_mod.guardar_modo(user_id, modo)
    usuario = CurrentUser(
        id=user_id, username="edu_x", role="user", scope=UserScope(kind="user", user_id=user_id, root=Path("/tmp") / user_id)
    )
    return set_current_user(usuario)


@pytest.fixture
def sem_cota(monkeypatch):
    from deeptutor.edutrilha.cota import verificacao

    monkeypatch.setattr(verificacao, "verificar_turno", lambda policy, payload: None)


@pytest.mark.parametrize(("perfil", "modo"), [("DOCENTE", None), ("GESTOR_ESCOLAR", "professor"), ("GESTOR_REDE", "professor")])
def test_professor_recusado_pela_politica(tutor, catalogo, sem_cota, perfil, modo):  # noqa: F811
    from deeptutor.multi_user.context import reset_current_user

    token = _usuario(tutor, perfil, modo)
    try:
        with pytest.raises(PermissionError, match="ferramenta do gestor"):
            learning_access.apply_learning_policy(dict(NOTA))
        assert learning_access.apply_learning_policy(dict(COMUM))["capability"] == "chat"  # o chat de sempre segue
    finally:
        reset_current_user(token)


@pytest.mark.parametrize("perfil", ["GESTOR_ESCOLAR", "GESTOR_REDE"])
def test_gestor_no_modo_gestor_aceito(tutor, catalogo, sem_cota, perfil):  # noqa: F811
    from deeptutor.multi_user.context import reset_current_user

    token = _usuario(tutor, perfil)
    try:
        turno_pronto = learning_access.apply_learning_policy(dict(NOTA))
        assert turno_pronto["note_document_id"] == NOTA["note_document_id"]
    finally:
        reset_current_user(token)

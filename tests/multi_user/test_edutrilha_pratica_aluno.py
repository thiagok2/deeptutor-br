"""Perfil ALUNO da Prática (specs/20261227-0037-pratica-do-aluno, tarefa 3).

O aluno não usa IA: nenhum modo de chat e nenhuma superfície do upstream. Se um sync com o upstream mudar a leitura da
política (ex.: lista vazia de superfícies vira "chat e leitura"), um destes falha.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from deeptutor.edutrilha import papel as papel_mod
from deeptutor.edutrilha import politica_docente as pol
from deeptutor.multi_user import identity, learning_access
from deeptutor.multi_user.context import reset_current_user, set_current_user
from deeptutor.multi_user.models import CurrentUser, UserScope

ESTUDANTE = "6f1d2c3b-0000-4000-8000-000000000001"


@pytest.fixture
def aluno(mu_isolated_root):
    """Uma conta de aluno no cadastro do Tutor, como a entrada por código vai criar (D1)."""
    users = identity.load_users()
    users[f"aluno-{ESTUDANTE}"] = {
        "id": "u_aluno",
        "role": "user",
        "hash": "x",
        "disabled": False,
        "full_name": "Aluno Teste",
        "edutrilha_id": ESTUDANTE,
        "edutrilha_role": "ALUNO",
    }
    identity._write_users(users)
    return "u_aluno"


@pytest.fixture
def na_tela(aluno):
    usuario = CurrentUser(
        id=aluno,
        username=f"aluno-{ESTUDANTE}",
        role="user",
        scope=UserScope(kind="user", user_id=aluno, root=Path("/tmp") / aluno),
    )
    token = set_current_user(usuario)
    try:
        yield aluno
    finally:
        reset_current_user(token)


def test_perfil_aluno_nunca_vira_docente(aluno):
    assert pol.perfil_da_conta(aluno) == "ALUNO"
    assert pol.politica_da_conta(aluno) == pol.POLITICA_ALUNO
    assert pol.politica_da_conta(aluno) != pol.POLITICA_DOCENTE


def test_papel_da_conta_e_aluno_e_nao_alcanca_turmas(aluno):
    papel = papel_mod.papel_da_conta(aluno)
    assert papel.tipo == papel_mod.ALUNO and papel.e_aluno
    assert not papel.e_docente and not papel.e_gestor
    assert not papel_mod.ve_turmas(papel)
    assert not papel_mod.alcanca_turmas(papel)
    assert not papel_mod.usa_contexto(papel, {"config": {"edutrilha_modo": "professor"}})


def test_papel_da_tela_e_aluno(na_tela):
    assert papel_mod.papel_da_tela().e_aluno


def test_politica_do_aluno_nao_tem_superficie_vazia():
    # Lista vazia no upstream vira ["chat", "reading"]: a do aluno precisa ter algo e nada do upstream.
    assert pol.POLITICA_ALUNO["allowed_surfaces"] == [pol.SUPERFICIE_DO_ALUNO]
    assert pol.POLITICA_ALUNO["allowed_capabilities"] == []
    assert not pol.POLITICA_ALUNO.get("guiada")


@pytest.mark.parametrize(
    "capacidade",
    ["chat", "deep_question", "mastery_path", "deep_solve", "deep_research", "visualize", "ask_questions",
     "immersive_reading", "video_lesson", "math_animator"],
)
def test_turno_do_aluno_e_recusado_em_qualquer_modo(na_tela, capacidade):
    with pytest.raises(PermissionError):
        learning_access.apply_learning_policy({"capability": capacidade})


def test_turno_sem_modo_tambem_e_recusado(na_tela):
    with pytest.raises(PermissionError):
        learning_access.apply_learning_policy({})


@pytest.mark.parametrize("superficie", ["chat", "reading", "books", "learning", ""])
def test_aluno_nao_tem_superficie_do_upstream(na_tela, superficie):
    with pytest.raises(PermissionError):
        learning_access.assert_learning_surface(superficie)
    assert not learning_access.learning_surface_allowed(superficie)


def test_aluno_nao_le_nem_sobe_material(na_tela):
    with pytest.raises(PermissionError):
        learning_access.assert_learning_material("qualquer", upload=True)
    with pytest.raises(PermissionError):
        learning_access.assert_learning_material("qualquer")
    assert learning_access.allowed_reading_extensions() == set()


def test_conta_sem_perfil_continua_docente(mu_isolated_root):
    # O padrão antigo não muda para quem não é aluno.
    users = identity.load_users()
    users["edu_x"] = {"id": "u_x", "role": "user", "hash": "x", "disabled": False, "edutrilha_id": "x"}
    identity._write_users(users)
    assert pol.perfil_da_conta("u_x") == "DOCENTE"

"""Política por perfil e modo (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D2, tarefa 2)."""

from __future__ import annotations

import pytest

from deeptutor.edutrilha import politica_docente as pol
from deeptutor.edutrilha.ferramentas import modo as modo_mod
from deeptutor.multi_user import learning_access
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

GESTORES = ["GESTOR_ESCOLAR", "GESTOR_REDE"]


def _sem_ferramentas(p):
    assert "mastery_path" not in p["allowed_capabilities"]
    assert "immersive_reading" not in p["allowed_capabilities"]
    assert "reading" not in p["allowed_surfaces"]
    assert pol.SUPERFICIE_ESCRITA_IA not in p["allowed_surfaces"]
    assert p["reading"]["allow_upload"] is False
    assert p["guiada"] is True


def _com_ferramentas(p):
    assert p["allowed_capabilities"] == ["chat", "deep_question", "immersive_reading"]
    assert p["allowed_surfaces"] == ["chat", "books", "reading", pol.SUPERFICIE_ESCRITA_IA]
    assert p["reading"] == {"allow_upload": True, "material_ids": ["*"], "extensions": []}  # sem extensões (D2)
    assert p["guiada"] is True  # dentro da cota


def test_docente_sem_trilha_leitura_nem_escrita():
    _sem_ferramentas(pol.politica_do_perfil("DOCENTE"))
    _sem_ferramentas(pol.politica_do_perfil("DOCENTE", "gestor"))  # modo não vale para o docente


@pytest.mark.parametrize("perfil", GESTORES)
@pytest.mark.parametrize("modo", [None, "gestor", "normas"])
def test_gestor_no_modo_gestor_tem_as_ferramentas(perfil, modo):
    _com_ferramentas(pol.politica_do_perfil(perfil, modo))


@pytest.mark.parametrize("perfil", GESTORES)
def test_gestor_no_modo_professor_fica_como_o_professor(perfil):
    p = pol.politica_do_perfil(perfil, "professor")
    assert p == pol.POLITICA_DOCENTE
    _sem_ferramentas(p)


def test_politica_devolvida_e_copia():
    p = pol.politica_do_perfil("GESTOR_REDE")
    p["allowed_surfaces"].append("tudo")
    assert "tudo" not in pol.POLITICA_GESTOR["allowed_surfaces"]


def test_aluno_igual_a_hoje():
    assert pol.politica_do_perfil(pol.PERFIL_ALUNO, "gestor") == pol.POLITICA_ALUNO


def _conta(tutor, perfil):  # noqa: F811
    client, connect = tutor
    connect(_ok([perfil]))
    return _sign_in(client).json()["user_id"]


def test_gestor_sem_arquivo_de_modo_e_gestor(tutor, catalogo):  # noqa: F811
    _com_ferramentas(learning_access.learning_policy_for_user(_conta(tutor, "GESTOR_ESCOLAR")))


def test_gestor_segue_o_modo_guardado(tutor, catalogo):  # noqa: F811
    conta = _conta(tutor, "GESTOR_REDE")
    assert modo_mod.guardar_modo(conta, "professor")
    _sem_ferramentas(learning_access.learning_policy_for_user(conta))
    assert modo_mod.guardar_modo(conta, "normas")
    _com_ferramentas(learning_access.learning_policy_for_user(conta))


def test_docente_ignora_arquivo_de_modo(tutor, catalogo):  # noqa: F811
    conta = _conta(tutor, "DOCENTE")
    assert modo_mod.guardar_modo(conta, "gestor")
    _sem_ferramentas(learning_access.learning_policy_for_user(conta))


def test_admin_sem_politica(tutor, catalogo):  # noqa: F811
    admin = _conta(tutor, "ADMINISTRADOR")
    assert learning_access.learning_policy_for_user(admin, is_admin=True) is None


def test_admin_como_gestor_da_rede_segue_o_proprio_modo(tutor, catalogo, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha import ver_como

    admin = _conta(tutor, "ADMINISTRADOR")
    monkeypatch.setattr(ver_como, "pessoa_vista", lambda _: None)
    monkeypatch.setattr(ver_como, "rede_vista", lambda _: "2704302")
    _com_ferramentas(learning_access.learning_policy_for_user(admin, is_admin=True))
    assert modo_mod.guardar_modo(admin, "professor", is_admin=True)
    _sem_ferramentas(learning_access.learning_policy_for_user(admin, is_admin=True))


def test_admin_vendo_um_gestor_usa_o_modo_do_admin(tutor, catalogo, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha import ver_como

    gestor = _conta(tutor, "GESTOR_ESCOLAR")
    admin = _conta(tutor, "ADMINISTRADOR")
    assert modo_mod.guardar_modo(gestor, "professor")  # o modo da pessoa não vale para o admin
    monkeypatch.setattr(ver_como, "pessoa_vista", lambda _: gestor)
    _com_ferramentas(learning_access.learning_policy_for_user(admin, is_admin=True))
    assert modo_mod.guardar_modo(admin, "professor", is_admin=True)
    _sem_ferramentas(learning_access.learning_policy_for_user(admin, is_admin=True))

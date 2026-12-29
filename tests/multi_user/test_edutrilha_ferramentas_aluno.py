"""Aluno: zero IA (regra do Thiago, 29/12: a única conta sem IA é a do aluno). Nenhuma rota ``ia`` do inventário, nem a
Trilha, nem o companheiro do Co-Writer abre para o aluno (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor)."""

from __future__ import annotations

import re

from fastapi.testclient import TestClient
import pytest

from deeptutor.edutrilha.ferramentas import inventario
from deeptutor.edutrilha.politica_docente import POLITICA_ALUNO
from deeptutor.multi_user import learning_access
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_pratica_aluno import ESTUDANTE, aluno, na_tela  # noqa: F401

ROTAS_IA = sorted(
    (metodo, prefixo + caminho)
    for prefixo, lista in inventario.ROUTERS.values()
    for (metodo, caminho), tipo in lista.items()
    if tipo == inventario.IA
)
TRILHA = [("GET", "/api/mastery-paths/topics"), ("POST", "/api/mastery-paths/topics/draft"), ("GET", "/api/dashboard/learning-library/mastery")]


@pytest.fixture
def api_do_aluno(tutor, aluno):  # noqa: F811
    from deeptutor.api.main import app
    from deeptutor.services import auth as auth_service

    api = TestClient(app)
    api.cookies.set("dt_token", auth_service.create_token(f"aluno-{ESTUDANTE}", "user"))
    return api


@pytest.mark.parametrize(("metodo", "caminho"), ROTAS_IA + TRILHA)
def test_aluno_recebe_403_em_toda_rota_com_ia(api_do_aluno, metodo, caminho):
    concreto = re.sub(r"\{[^}]+\}", "x1", caminho)
    r = api_do_aluno.request(metodo, concreto, json={} if metodo == "POST" else None)
    assert r.status_code == 403, (caminho, r.status_code)


def test_aluno_sem_turno_de_chat_nem_da_nota(na_tela):  # noqa: F811
    assert POLITICA_ALUNO["allowed_capabilities"] == []
    for payload in ({"capability": "chat"}, {"capability": "chat", "note_document_id": "0123abcd"}):
        with pytest.raises(PermissionError):
            learning_access.apply_learning_policy(payload)

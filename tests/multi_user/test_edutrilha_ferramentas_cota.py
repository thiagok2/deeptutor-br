"""Cota antes das ações de IA que não são turno do chat (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor,
D4, tarefa 5). Nenhum teste chama o modelo: o bloqueio é simulado e os pedidos vão com corpo inválido (422 = passou)."""

from __future__ import annotations

import pytest

from deeptutor.edutrilha.cota import verificacao
from deeptutor.edutrilha.ferramentas import cota, inventario
from deeptutor.multi_user import learning_access
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_ferramentas_rotas import _conta, _gestor_no_modo
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

GUIADA = {"guiada": True, "allowed_surfaces": ["chat"]}
MENSAGEM = "Você chegou ao limite de uso da semana."


@pytest.fixture
def no_limite(monkeypatch):
    chamadas = []

    def bloqueia(user_id, funcao, payload, *, agora=None):
        chamadas.append(user_id)
        raise verificacao.Bloqueio(MENSAGEM)

    monkeypatch.setattr(verificacao, "avaliar", bloqueia)
    return chamadas


@pytest.fixture
def medicao_quebrada(monkeypatch):
    def quebra(*a, **k):
        raise OSError("disco")

    monkeypatch.setattr(verificacao, "avaliar", quebra)


# --- a função ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("metodo", "caminho", "modelo"),
    [
        ("POST", "/api/documents/actions/edit", "/api/documents/actions/edit"),
        ("POST", "/api/notebooks/actions/add-record", "/api/notebooks/actions/add-record"),
        ("POST", "/api/notebooks/actions/add-record-with-summary", None),
        ("GET", "/api/reading/workspaces/w1/ask-hint", "/api/reading/workspaces/{workspace_id}/ask-hint"),
        ("POST", "/api/reading/materials", "/api/reading/materials"),
        ("POST", "/api/reading/library/import-urls", "/api/reading/library/import-urls"),
    ],
)
def test_rotas_com_ia(metodo, caminho, modelo):
    assert cota.rota_com_ia(metodo, caminho, modelo)


@pytest.mark.parametrize(
    ("metodo", "caminho", "modelo"),
    [
        ("GET", "/api/notebooks", "/api/notebooks"),
        ("POST", "/api/notebooks", "/api/notebooks"),
        ("GET", "/api/reading/materials", "/api/reading/materials"),
        ("PUT", "/api/documents/d1", "/api/documents/{doc_id}"),
        ("GET", "/api/reading/workspaces/w1/ask-hint", None),  # com parâmetro, só pelo modelo resolvido
        ("POST", "/api/chat", None),
    ],
)
def test_rotas_sem_ia(metodo, caminho, modelo):
    assert not cota.rota_com_ia(metodo, caminho, modelo)


def test_toda_rota_ia_do_inventario_e_conferida():
    for prefixo, lista in inventario.ROUTERS.values():
        for (metodo, caminho), tipo in lista.items():
            assert cota.rota_com_ia(metodo, prefixo + caminho, prefixo + caminho) is (tipo == inventario.IA)


def test_rota_sem_ia_nem_olha_a_cota(monkeypatch, no_limite):
    monkeypatch.setattr(learning_access, "current_learning_policy", lambda: GUIADA)
    cota.conferir_rota("GET", "/api/notebooks", "/api/notebooks")
    assert no_limite == []


def test_politica_ilegivel_deixa_seguir(monkeypatch, no_limite):
    def quebra():
        raise RuntimeError("sem contexto")

    monkeypatch.setattr(learning_access, "current_learning_policy", quebra)
    cota.conferir_rota("POST", "/api/documents/actions/edit", "/api/documents/actions/edit")


# --- pelas rotas, com contas ---------------------------------------------------------------------


def test_docente_no_limite_nao_gera_resumo_ao_guardar(tutor, catalogo, no_limite):  # noqa: F811
    docente, _ = _conta(tutor, "DOCENTE")
    for caminho in ("/api/notebooks/actions/add-record", "/api/notebooks/actions/add-record-with-summary"):
        r = docente.post(caminho, json={})
        assert r.status_code == 403 and r.json()["detail"] == MENSAGEM, caminho
    assert docente.get("/api/notebooks").status_code == 200  # ler os cadernos continua
    assert docente.post("/api/notebooks", json={"name": "Aulas", "description": ""}).status_code == 200


def test_gestor_no_limite_nao_usa_as_ferramentas(tutor, catalogo, no_limite):  # noqa: F811
    api = _gestor_no_modo(tutor, "gestor")
    for metodo, caminho in (
        ("POST", "/api/documents/actions/edit"),
        ("POST", "/api/reading/materials"),
        ("POST", "/api/reading/library/import-urls"),
        ("GET", "/api/reading/workspaces/w1/ask-hint"),
    ):
        r = api.request(metodo, caminho, json={} if metodo == "POST" else None)
        assert r.status_code == 403 and r.json()["detail"] == MENSAGEM, caminho
    assert api.get("/api/reading/materials").status_code == 200  # ler o que já existe continua (R6.3)


def test_fora_do_limite_passa(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(verificacao, "avaliar", lambda *a, **k: None)
    docente, _ = _conta(tutor, "DOCENTE")
    assert docente.post("/api/notebooks/actions/add-record", json={}).status_code == 422
    api = _gestor_no_modo(tutor, "gestor")
    assert api.post("/api/documents/actions/edit", json={}).status_code == 422


def test_erro_de_medicao_deixa_seguir(tutor, catalogo, medicao_quebrada):  # noqa: F811
    docente, _ = _conta(tutor, "DOCENTE")
    assert docente.post("/api/notebooks/actions/add-record-with-summary", json={}).status_code == 422


def test_admin_nao_confere(tutor, no_limite):  # noqa: F811
    api = _admin()
    assert api.post("/api/notebooks/actions/add-record", json={}).status_code == 422
    assert api.post("/api/documents/actions/edit", json={}).status_code == 422
    assert no_limite == []

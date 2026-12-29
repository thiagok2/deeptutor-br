"""Trilha e ações de IA da escrita fechadas nas rotas (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor,
D3, tarefa 3). Nenhum teste chama o modelo: as ações de IA são pedidas com corpo inválido (422 = passou da guarda)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from deeptutor.edutrilha.ferramentas import modo as modo_mod, rotas
from deeptutor.multi_user import learning_access
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

GUIADA = {"guiada": True, "allowed_surfaces": ["chat"]}
TRILHA = ("/api/mastery-paths", "/api/mastery-paths/abc/topics", "/api/dashboard/learning-library/mastery")
ACOES = (
    "/api/documents/actions/edit",
    "/api/documents/actions/edit-react",
    "/api/documents/actions/edit-react/stream",
    "/api/documents/actions/automark",
)


# --- a função ------------------------------------------------------------------------------------


@pytest.mark.parametrize("caminho", TRILHA)
def test_trilha_vira_superficie_fechada(monkeypatch, caminho):
    monkeypatch.setattr(learning_access, "current_learning_policy", lambda: GUIADA)
    assert rotas.superficie_do_fork(caminho, "GET") == "trilha"
    assert rotas.superficie_do_fork(caminho, "POST") == "trilha"


@pytest.mark.parametrize("caminho", (*ACOES, "/api/documents/actions/nova-acao-do-upstream"))
def test_acoes_de_ia_viram_escrita_ia(monkeypatch, caminho):
    monkeypatch.setattr(learning_access, "current_learning_policy", lambda: GUIADA)
    assert rotas.superficie_do_fork(caminho, "POST") == "escrita_ia"


@pytest.mark.parametrize(
    "caminho",
    ["/api/documents", "/api/documents/d1", "/api/notebooks", "/api/chat", "/api/reading/materials", "/api/mastery"],
)
def test_resto_fica_com_o_upstream(monkeypatch, caminho):
    monkeypatch.setattr(learning_access, "current_learning_policy", lambda: GUIADA)
    assert rotas.superficie_do_fork(caminho, "GET") is None


@pytest.mark.parametrize("policy", [None, {"allowed_surfaces": ["chat"]}])
def test_conta_que_nao_e_guiada_segue_o_upstream(monkeypatch, policy):
    monkeypatch.setattr(learning_access, "current_learning_policy", lambda: policy)
    assert rotas.superficie_do_fork("/api/mastery-paths", "GET") is None
    assert rotas.superficie_do_fork(ACOES[0], "POST") is None


def test_politica_ilegivel_fecha(monkeypatch):
    def quebra():
        raise RuntimeError("sem contexto")

    monkeypatch.setattr(learning_access, "current_learning_policy", quebra)
    assert rotas.superficie_do_fork("/api/mastery-paths", "GET") == "trilha"
    assert rotas.superficie_do_fork(ACOES[0], "POST") == "escrita_ia"


# --- as rotas, com contas ------------------------------------------------------------------------


def _conta(tutor, perfil):  # noqa: F811
    client, connect = tutor
    connect(_ok([perfil]))
    from deeptutor.api.main import app

    api = TestClient(app)
    entrada = _sign_in(client)
    assert entrada.status_code == 200
    for nome, valor in client.cookies.items():
        api.cookies.set(nome, valor)
    return api, entrada.json()["user_id"]


def _gestor_no_modo(tutor, modo):  # noqa: F811
    api, conta = _conta(tutor, "GESTOR_ESCOLAR")
    assert modo_mod.guardar_modo(conta, modo)
    return api


@pytest.fixture
def docente(tutor, catalogo):  # noqa: F811
    return _conta(tutor, "DOCENTE")[0]


def test_trilha_fechada_ao_docente_e_ao_gestor(tutor, catalogo):  # noqa: F811
    docente, _ = _conta(tutor, "DOCENTE")
    for api in (docente, _gestor_no_modo(tutor, "gestor"), _gestor_no_modo(tutor, "professor")):
        assert api.get("/api/mastery-paths/topics").status_code == 403
        assert api.post("/api/mastery-paths/topics/draft", json={}).status_code == 403
        assert api.get("/api/dashboard/learning-library/mastery").status_code == 403


def test_acoes_de_ia_fechadas_ao_docente(docente):
    for caminho in ACOES:
        assert docente.post(caminho, json={}).status_code == 403, caminho


def test_acoes_de_ia_fechadas_ao_gestor_no_modo_professor(tutor, catalogo):  # noqa: F811
    api = _gestor_no_modo(tutor, "professor")
    for caminho in ACOES:
        assert api.post(caminho, json={}).status_code == 403, caminho


def test_acoes_de_ia_passam_da_guarda_para_o_gestor(tutor, catalogo):  # noqa: F811
    api = _gestor_no_modo(tutor, "gestor")
    for caminho in ACOES:
        assert api.post(caminho, json={}).status_code == 422, caminho  # corpo inválido: passou da guarda, sem IA


def test_docente_continua_com_notas_e_cadernos(docente):
    assert docente.get("/api/notebooks").status_code == 200
    assert docente.post("/api/notebooks", json={"name": "Aulas", "description": ""}).status_code == 200
    criada = docente.post("/api/documents", json={"title": "Plano", "content": "# Frações"})
    assert criada.status_code == 200, criada.text
    doc = criada.json()["id"]
    assert docente.get(f"/api/documents/{doc}").status_code == 200
    lida = docente.get(f"/api/documents/{doc}").json()
    editada = docente.put(f"/api/documents/{doc}", json={"title": "Plano 2", "content": "# Frações", "revision": lida.get("revision")})
    assert editada.status_code in (200, 409), editada.text  # 409 só se o formato da revisão mudar; nunca 403
    assert docente.delete(f"/api/documents/{doc}").status_code == 200


def test_leitura_fechada_ao_docente_e_ao_gestor_no_modo_professor(tutor, catalogo):  # noqa: F811
    docente, _ = _conta(tutor, "DOCENTE")
    assert docente.get("/api/reading/materials").status_code == 403
    assert _gestor_no_modo(tutor, "professor").get("/api/reading/materials").status_code == 403


def test_leitura_aberta_ao_gestor_no_modo_gestor(tutor, catalogo):  # noqa: F811
    assert _gestor_no_modo(tutor, "gestor").get("/api/reading/materials").status_code == 200


def test_admin_passa_em_tudo(tutor):  # noqa: F811
    api = _admin()
    assert api.get("/api/mastery-paths/topics").status_code == 200
    assert api.post(ACOES[0], json={}).status_code == 422
    assert api.get("/api/reading/materials").status_code == 200

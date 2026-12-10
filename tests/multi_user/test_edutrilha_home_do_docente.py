"""O que a Home precisa abrir para o professor funcionar (e o que fica fechado).

Achado de 10/12/2026: sem a lista de bases o chat não envia a primeira mensagem,
e a leitura dela era recusada ao professor ("Falha ao carregar bases de conhecimento").
"""

from __future__ import annotations

from fastapi.testclient import TestClient
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401


def _professor(tutor):  # noqa: F811
    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    from deeptutor.api.main import app

    completo = TestClient(app)
    assert _sign_in(client).status_code == 200
    for nome, valor in client.cookies.items():
        completo.cookies.set(nome, valor)
    return completo


def test_a_home_abre_o_que_precisa(tutor, catalogo):  # noqa: F811
    api = _professor(tutor)
    lista = api.get("/api/knowledge-bases/list")
    assert lista.status_code == 200
    assert lista.json() == []  # sem bases: o desvio não abre nada
    assert api.get("/api/settings/llm-options").status_code == 200
    assert api.get("/api/sessions?limit=5").status_code == 200


def test_configuracoes_do_servidor_ficam_fechadas_ao_professor(tutor, catalogo):  # noqa: F811
    api = _professor(tutor)
    for caminho in ("/api/settings", "/api/settings/catalog", "/api/system/status", "/api/partners"):
        assert api.get(caminho).status_code == 403, caminho


def test_professor_guarda_notas_e_cadernos(tutor, catalogo):  # noqa: F811
    api = _professor(tutor)
    assert api.get("/api/notebooks").status_code == 200
    criado = api.post("/api/notebooks", json={"name": "Aulas de frações", "description": ""})
    assert criado.status_code == 200, criado.text


def test_professor_cria_e_le_notas_no_painel_nota(tutor, catalogo):  # noqa: F811
    api = _professor(tutor)
    assert api.get("/api/documents").status_code == 200
    criada = api.post("/api/documents", json={"title": "Plano de aula", "content": "# Frações"})
    assert criada.status_code == 200, criada.text
    assert api.get(f"/api/documents/{criada.json()['id']}").status_code == 200

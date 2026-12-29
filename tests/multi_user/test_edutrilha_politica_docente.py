"""Política do professor e dos gestores (spec home guiada, tarefas 2 e 2b).

Se um sync com o upstream apagar uma das ligações do fork, um destes falha.
"""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401  (fixtures e ajudantes)

from deeptutor.edutrilha import politica_docente as pol
from deeptutor.multi_user import identity, learning_access, model_access
from deeptutor.multi_user.grants import load_grant

PERFIS = ["DOCENTE", "GESTOR_ESCOLAR", "GESTOR_REDE"]
CATALOGO = {
    "services": {
        "llm": {
            "active_profile_id": "p-ativo",
            "active_model_id": "m-ativo",
            "profiles": [
                {
                    "id": "p-ativo",
                    "name": "P",
                    "binding": "openai",
                    "models": [{"id": "m-ativo", "name": "M", "model": "gpt-teste"}],
                }
            ],
        }
    }
}


@pytest.fixture
def catalogo(monkeypatch):
    monkeypatch.setattr(model_access, "admin_catalog", lambda: CATALOGO)


def _conta(user_id: str):
    return identity.get_user_by_id(user_id)[1]


# --- 2b: o perfil é guardado -------------------------------------------------


@pytest.mark.parametrize(
    ("funcoes", "perfil"),
    [
        (["DOCENTE"], "DOCENTE"),
        (["GESTOR_ESCOLAR"], "GESTOR_ESCOLAR"),
        (["GESTOR_REDE"], "GESTOR_REDE"),
        (["ADMINISTRADOR"], "ADMINISTRADOR"),
        (["DOCENTE", "GESTOR_REDE"], "GESTOR_REDE"),
        (["DOCENTE", "ADMINISTRADOR"], "ADMINISTRADOR"),
    ],
)
def test_login_guarda_o_perfil(tutor, catalogo, funcoes, perfil):  # noqa: F811
    client, connect = tutor
    connect(_ok(funcoes))
    user_id = _sign_in(client).json()["user_id"]
    assert _conta(user_id)["edutrilha_role"] == perfil


def test_perfil_acompanha_a_mudanca_no_edutrilha(tutor, catalogo):  # noqa: F811
    client, connect = tutor
    sub = str(uuid4())
    connect(_ok(["DOCENTE"], sub=sub))
    user_id = _sign_in(client).json()["user_id"]
    connect(_ok(["GESTOR_REDE"], sub=sub))
    _sign_in(client)
    assert _conta(user_id)["edutrilha_role"] == "GESTOR_REDE"


def test_status_devolve_o_perfil(tutor, catalogo):  # noqa: F811
    client, connect = tutor
    connect(_ok(["GESTOR_ESCOLAR"]))
    assert _sign_in(client).status_code == 200
    assert client.get("/api/auth/status").json()["perfil"] == "GESTOR_ESCOLAR"


# --- 2: a política ------------------------------------------------------------


@pytest.mark.parametrize("perfil", PERFIS)
def test_cada_perfil_recebe_a_politica_da_tabela(tutor, catalogo, perfil):  # noqa: F811
    client, connect = tutor
    connect(_ok([perfil]))
    user_id = _sign_in(client).json()["user_id"]
    politica = learning_access.learning_policy_for_user(user_id)
    assert politica == pol.POLITICA_POR_PERFIL[perfil]
    # Trilha de Domínio fechada a todos (spec 20261229-0144, R7.4); o gestor (no modo gestor) tem a Leitura imersiva.
    esperado = ["chat", "deep_question"] if perfil == "DOCENTE" else ["chat", "deep_question", "immersive_reading"]
    assert politica["allowed_capabilities"] == esperado
    assert politica["locked_persona"] == ""


def test_mudar_uma_linha_da_tabela_muda_so_aquele_perfil(tutor, catalogo, monkeypatch):  # noqa: F811
    client, connect = tutor
    mais = {**pol.POLITICA_DOCENTE, "allowed_capabilities": ["chat", "deep_question", "mastery_path", "deep_solve"]}
    monkeypatch.setitem(pol.POLITICA_POR_PERFIL, "GESTOR_REDE", mais)
    connect(_ok(["GESTOR_REDE"]))
    rede = _sign_in(client).json()["user_id"]
    connect(_ok(["DOCENTE"]))
    docente = _sign_in(client).json()["user_id"]
    assert "deep_solve" in learning_access.learning_policy_for_user(rede)["allowed_capabilities"]
    assert "deep_solve" not in learning_access.learning_policy_for_user(docente)["allowed_capabilities"]


def test_conta_sem_perfil_gravado_usa_a_politica_do_docente(tutor, catalogo):  # noqa: F811
    client, connect = tutor
    connect(_ok(["GESTOR_REDE"]))
    user_id = _sign_in(client).json()["user_id"]
    users = identity.load_users()
    for record in users.values():
        record.pop("edutrilha_role", None)
    identity._write_users(users)
    assert learning_access.learning_policy_for_user(user_id) == pol.POLITICA_DOCENTE


def test_administrador_e_conta_local_nao_recebem_politica(tutor, catalogo):  # noqa: F811
    client, connect = tutor
    connect(_ok(["ADMINISTRADOR"]))
    admin = _sign_in(client).json()["user_id"]
    assert learning_access.learning_policy_for_user(admin, is_admin=True) is None
    assert learning_access.learning_policy_for_user(admin) is None  # vinculada, mas admin

    users = identity.load_users()
    users["local"] = {"id": "u_local", "role": "user", "hash": "x", "disabled": False}
    identity._write_users(users)
    assert learning_access.learning_policy_for_user("u_local") is None


def test_turno_do_docente_corta_o_que_gasta(tutor, catalogo):  # noqa: F811
    from deeptutor.multi_user.context import reset_current_user, set_current_user
    from deeptutor.multi_user.models import CurrentUser, UserScope

    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    user_id = _sign_in(client).json()["user_id"]
    usuario = CurrentUser(
        id=user_id,
        username="edu_x",
        role="user",
        scope=UserScope(kind="user", user_id=user_id, root=Path("/tmp") / user_id),
    )
    token = set_current_user(usuario)
    try:
        turno = learning_access.apply_learning_policy(
            {
                "capability": "deep_question",
                "persona": "friend",
                "tools": [{"name": "web_search"}],
                "enabled_tools": ["web_search"],
                "knowledge_bases": ["kb"],
                "enable_rag": True,
                "enable_web_search": True,
                "partner_id": "x",
            }
        )
        assert turno["persona"] == ""
        assert turno["tools"] == [] and turno["enable_web_search"] is False
        assert turno["enable_rag"] is False and turno["partner_id"] is None
        for guardado in ("deep_solve", "deep_research", "video_lesson", "visualize"):
            with pytest.raises(PermissionError):
                learning_access.apply_learning_policy({"capability": guardado})
        learning_access.assert_learning_surface("chat")
        # Livros publicados: o docente lê (spec 20261228-0008, D2); criar fica fechado pela permissão por perfil.
        learning_access.assert_learning_surface("books")
        with pytest.raises(PermissionError):
            learning_access.assert_learning_surface("reading")
    finally:
        reset_current_user(token)


# --- 2.3: o modelo do docente ------------------------------------------------


def test_login_concede_o_modelo_ativo_do_administrador(tutor, catalogo):  # noqa: F811
    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    user_id = _sign_in(client).json()["user_id"]
    llm = load_grant(user_id)["models"]["llm"]
    assert llm == [{"profile_id": "p-ativo", "model_ids": ["m-ativo"]}]
    # e o servidor o oferece à conta
    assert [o["model_id"] for o in model_access.redacted_model_access(user_id)["llm"]] == ["m-ativo"]


def test_administrador_do_edutrilha_nao_recebe_concessao(tutor, catalogo):  # noqa: F811
    client, connect = tutor
    connect(_ok(["ADMINISTRADOR"]))
    user_id = _sign_in(client).json()["user_id"]
    assert load_grant(user_id)["models"]["llm"] == []


def test_troca_de_modelo_do_administrador_vale_no_proximo_login(tutor, monkeypatch):  # noqa: F811
    client, connect = tutor
    monkeypatch.setattr(model_access, "admin_catalog", lambda: CATALOGO)
    sub = str(uuid4())
    connect(_ok(["DOCENTE"], sub=sub))
    user_id = _sign_in(client).json()["user_id"]
    novo = {"services": {"llm": {**CATALOGO["services"]["llm"], "active_model_id": "m-novo"}}}
    monkeypatch.setattr(model_access, "admin_catalog", lambda: novo)
    _sign_in(client)
    assert load_grant(user_id)["models"]["llm"][0]["model_ids"] == ["m-novo"]


def test_sem_modelo_ativo_o_login_funciona_e_nao_concede(tutor, monkeypatch, caplog):  # noqa: F811
    client, connect = tutor
    monkeypatch.setattr(model_access, "admin_catalog", lambda: {"services": {"llm": {}}})
    connect(_ok(["DOCENTE"]))
    resposta = _sign_in(client)
    assert resposta.status_code == 200
    assert load_grant(resposta.json()["user_id"])["models"]["llm"] == []
    assert "Sem modelo ativo" in caplog.text


# --- ligações com o upstream --------------------------------------------------


def test_ligacoes_no_upstream_continuam_no_lugar():
    raiz = Path(__file__).resolve().parents[2] / "deeptutor"
    assert "politica_da_conta" in (raiz / "multi_user/learning_access.py").read_text()
    roteador = (raiz / "api/routers/auth.py").read_text()
    assert "para_o_status" in roteador  # perfil da tela (e pessoa vista pelo administrador) no status
    assert "politica_vista" in (raiz / "multi_user/learning_access.py").read_text()  # ver como alguém, ou como gestor da rede
    assert "edutrilha_role" in (raiz / "multi_user/identity.py").read_text()

"""Login pelo EduTrilha (spec 20261208-2340-login).

Se um sync com o upstream apagar uma das ligações do fork, um destes falha.
"""

from __future__ import annotations

import base64
from functools import partial
import json
import logging
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
import httpx
import pytest

from deeptutor.edutrilha import auth as edutrilha
from deeptutor.edutrilha import login, throttle
from deeptutor.multi_user import identity
from deeptutor.services import auth as auth_service

CPF = "52998224725"
SECRET_PASSWORD = "senha-que-nao-pode-vazar"
URL = "https://edutrilha.test"


def _token(**claims) -> str:
    body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    return f"cabecalho.{body}.assinatura"


def _server(status: int = 200, body=None, seen: list | None = None) -> httpx.MockTransport:
    def handle(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(request)
        return httpx.Response(status, json=body if body is not None else {})

    return httpx.MockTransport(handle)


def _ok(funcoes, *, sub=None, nome="Maria Silva", troca=False, seen=None):
    token = _token(
        sub=sub or str(uuid4()), nome=nome, funcoes=funcoes, needsPasswordChange=troca
    )
    return _server(body={"access_token": token}, seen=seen)


@pytest.fixture
def tutor(mu_isolated_root, monkeypatch):
    """Tutor com login ligado, cadastro vazio e EduTrilha configurado."""
    monkeypatch.setattr(auth_service, "AUTH_ENABLED", True)
    monkeypatch.setattr(auth_service, "POCKETBASE_ENABLED", False)
    monkeypatch.setattr(auth_service, "AUTH_SECRET", "segredo-de-teste")
    monkeypatch.setattr(auth_service, "AUTH_USERNAME", "")
    monkeypatch.setattr(auth_service, "AUTH_PASSWORD_HASH", "")
    monkeypatch.setattr(edutrilha, "base_url", lambda: URL)
    monkeypatch.setattr(login, "local_throttle", throttle.Throttle())

    from deeptutor.api.routers import auth as router

    monkeypatch.setattr(router, "AUTH_ENABLED", True)
    monkeypatch.setattr(router, "POCKETBASE_ENABLED", False)
    monkeypatch.setattr(router, "PRIVATE_LOGIN_HOSTS", frozenset())

    app = FastAPI()
    app.include_router(router.router, prefix="/api/auth")

    def connect(transport: httpx.MockTransport) -> None:
        monkeypatch.setattr(edutrilha, "verify", partial(_REAL_VERIFY, transport=transport))

    return TestClient(app), connect


_REAL_VERIFY = edutrilha.verify


def _sign_in(client: TestClient, user: str = CPF, password: str = SECRET_PASSWORD):
    client.cookies.clear()
    return client.post("/api/auth/login", json={"username": user, "password": password})


@pytest.mark.parametrize(
    ("funcoes", "role"),
    [
        (["DOCENTE"], "user"),
        (["GESTOR_ESCOLAR"], "user"),
        (["GESTOR_REDE"], "user"),
        (["ADMINISTRADOR"], "admin"),
        (["DOCENTE", "ADMINISTRADOR"], "admin"),
    ],
)
def test_authorized_roles_get_a_linked_account(tutor, funcoes, role):
    client, connect = tutor
    connect(_ok(funcoes))

    response = _sign_in(client, "529.982.247-25")

    assert response.status_code == 200
    assert response.json()["role"] == role
    ((username, record),) = identity.load_users().items()
    assert username == f"edu_{record['edutrilha_id']}"
    assert record["full_name"] == "Maria Silva"


def test_first_account_of_an_empty_store_is_not_promoted(tutor):
    client, connect = tutor
    connect(_ok(["DOCENTE"]))

    assert _sign_in(client).json()["is_admin"] is False


def test_same_person_keeps_one_account_and_follows_the_role(tutor):
    client, connect = tutor
    sub = str(uuid4())
    connect(_ok(["DOCENTE"], sub=sub))
    first = _sign_in(client).json()["user_id"]
    connect(_ok(["ADMINISTRADOR"], sub=sub, nome="Maria S."))
    second = _sign_in(client).json()

    assert (second["user_id"], second["role"]) == (first, "admin")
    assert len(identity.load_users()) == 1


@pytest.mark.parametrize(
    "funcoes", [[], ["ESTUDANTE"], ["RESPONSAVEL"], ["ASSISTENTE_ESCOLAR", "ASSISTENTE_DE_ALUNO"]]
)
def test_other_roles_are_refused_without_creating_an_account(tutor, funcoes):
    client, connect = tutor
    connect(_ok(funcoes))

    assert _sign_in(client).status_code == 403
    assert identity.load_users() == {}


def test_pending_password_change_is_refused(tutor):
    client, connect = tutor
    connect(_ok(["DOCENTE"], troca=True))

    response = _sign_in(client)

    assert response.status_code == 403
    assert "edutrilha.com.br" in response.json()["detail"]
    assert identity.load_users() == {}


@pytest.mark.parametrize(
    ("transport", "status"),
    [
        (_server(401), 401),
        (_server(429), 429),
        (_server(500), 503),
        (_server(302), 503),
        (_server(200, body={"inesperado": True}), 503),
        (_server(200, body={"access_token": "lixo"}), 503),
    ],
)
def test_refusals_from_edutrilha(tutor, transport, status):
    client, connect = tutor
    connect(transport)

    assert _sign_in(client).status_code == status
    assert identity.load_users() == {}


def test_timeout_is_unavailable_and_not_a_wrong_password(tutor):
    client, connect = tutor

    def slow(request):
        raise httpx.ConnectTimeout("lento", request=request)

    connect(httpx.MockTransport(slow))

    assert _sign_in(client).status_code == 503


def test_password_and_token_are_not_stored_and_cpf_is_never_logged(tutor, caplog):
    """Senha e token nunca vão a disco nem a log. O CPF fica só na conta vinculada,
    para a lista do administrador (spec 20261222-2346-ajustes-tela-do-chat, req. 5)."""
    client, connect = tutor
    seen: list[httpx.Request] = []
    connect(_ok(["DOCENTE"], seen=seen))
    caplog.set_level(logging.DEBUG)

    assert _sign_in(client, "529.982.247-25").status_code == 200

    assert str(seen[0].url) == f"{URL}/api/auth/login"
    stored = identity.USERS_FILE.read_text(encoding="utf-8")
    for secret in (SECRET_PASSWORD, "cabecalho."):
        assert secret not in stored
    for secret in (CPF, "529.982.247-25", SECRET_PASSWORD, "cabecalho."):
        assert secret not in caplog.text
    ((_, record),) = identity.load_users().items()
    assert record["cpf"] == CPF


def test_cpf_appears_only_in_the_admin_user_list(tutor):
    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    teacher = _sign_in(client)
    assert teacher.status_code == 200
    assert CPF not in json.dumps(client.get("/api/auth/profile").json())
    assert client.get("/api/auth/users").status_code in (401, 403)

    connect(_ok(["ADMINISTRADOR"], nome="Admin"))
    assert _sign_in(client, "111.444.777-35").status_code == 200
    users = {u["full_name"]: u for u in client.get("/api/auth/users").json()}

    assert users["Maria Silva"]["cpf"] == CPF
    assert users["Admin"]["cpf"] == "11144477735"


def test_cpf_survives_a_rewrite_of_the_record(tutor):
    person = edutrilha.Person(edutrilha_id=str(uuid4()), name="Maria", is_admin=False)
    username, _ = edutrilha.link_account(person, CPF)

    identity.save_user(username, "outro-hash")

    assert identity.load_users()[username]["cpf"] == CPF


def test_linked_account_never_accepts_a_local_password(tutor, monkeypatch):
    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    _sign_in(client)
    username = next(iter(identity.load_users()))
    # Mesmo que o hash conferisse, a conta vinculada não entra por aqui.
    monkeypatch.setattr(auth_service, "verify_password", lambda *_: True)

    assert _sign_in(client, username, "qualquer").status_code == 401


def test_disabling_ends_the_session_and_blocks_new_logins(tutor):
    client, connect = tutor
    connect(_ok(["DOCENTE"], sub=str(uuid4())))
    token = _sign_in(client).cookies["dt_token"]
    username = next(iter(identity.load_users()))
    assert auth_service.decode_token(token) is not None

    assert edutrilha.set_disabled(username, True)

    assert auth_service.decode_token(token) is None
    assert _sign_in(client).status_code == 403
    edutrilha.set_disabled(username, False)
    assert auth_service.decode_token(token) is not None


def test_status_gives_screens_the_name_instead_of_the_technical_user(tutor):
    client, connect = tutor
    connect(_ok(["DOCENTE"]))
    assert _sign_in(client).status_code == 200

    status = client.get("/api/auth/status").json()

    assert status["username"].startswith("edu_")
    assert status["display_name"] == "Maria Silva"


def test_session_follows_the_stored_role_and_dies_with_the_account(tutor):
    identity.save_user("ana@escola.br", auth_service.hash_password("x" * 8))
    identity.save_user("bia@escola.br", auth_service.hash_password("x" * 8), role="admin")
    token = auth_service.create_token("bia@escola.br", "admin")

    identity.set_role("bia@escola.br", "user")
    assert auth_service.decode_token(token).role == "user"

    identity.delete_user("bia@escola.br")
    assert auth_service.decode_token(token) is None


def test_link_survives_a_rewrite_of_the_record(tutor):
    person = edutrilha.Person(edutrilha_id=str(uuid4()), name="Maria", is_admin=False)
    username, _ = edutrilha.link_account(person)

    identity.save_user(username, "outro-hash")

    assert identity.load_users()[username]["edutrilha_id"] == person.edutrilha_id


def test_local_accounts_block_after_five_failures(tutor):
    client, _ = tutor
    identity.save_user("ana@escola.br", auth_service.hash_password("senha-certa-123"))
    for _ in range(5):
        assert _sign_in(client, "ana@escola.br", "errada").status_code == 401

    assert _sign_in(client, "ana@escola.br", "senha-certa-123").status_code == 429


def test_throttle_window_expires():
    now = [0.0]
    limiter = throttle.Throttle(clock=lambda: now[0])
    for _ in range(throttle.LIMIT):
        limiter.failure("k")
    assert limiter.blocked("k")

    now[0] = throttle.WINDOW_SECONDS

    assert not limiter.blocked("k")


@pytest.mark.parametrize(
    ("peer", "forwarded", "expected"),
    [
        ("127.0.0.1", "", ""),
        ("127.0.0.1", "203.0.113.7, 10.0.0.1", "203.0.113.7"),
        ("203.0.113.9", "1.2.3.4", "203.0.113.9"),
        ("testclient", "1.2.3.4", ""),
    ],
)
def test_client_origin(peer, forwarded, expected):
    request = type(
        "R",
        (),
        {
            "client": type("C", (), {"host": peer})(),
            "headers": {"x-forwarded-for": forwarded},
        },
    )()

    assert login.client_origin(request) == expected


@pytest.mark.parametrize(
    ("configured", "expected"),
    [
        ("https://edutrilha.com.br/", "https://edutrilha.com.br"),
        ("http://localhost:8000", "http://localhost:8000"),
        ("http://edutrilha.com.br", ""),
        ("", ""),
    ],
)
def test_only_https_urls_are_used(monkeypatch, configured, expected):
    monkeypatch.setattr(
        "deeptutor.services.config.load_auth_settings", lambda: {"edutrilha_url": configured}
    )

    assert edutrilha.base_url() == expected


@pytest.mark.parametrize("identifier", ["ana@escola.br", "admin", "1234567890", "529982247250"])
def test_only_a_cpf_goes_to_edutrilha(identifier):
    assert edutrilha.cpf_digits(identifier) == ""


def test_verify_refuses_with_the_same_message_for_any_wrong_credential():
    import asyncio

    with pytest.raises(HTTPException) as error:
        asyncio.run(_REAL_VERIFY(CPF, "x", url=URL, transport=_server(401)))

    assert error.value.detail == "CPF ou senha inválidos"


def test_cpf_is_read_only_by_login_and_the_admin_list():
    """O CPF fica guardado na conta, mas nunca vai para a IA: só o login (grava) e a
    lista do administrador (mostra) podem ler o campo. Código novo que leia ``cpf``
    da conta precisa passar por aqui e justificar."""
    import pathlib
    import re

    raiz = pathlib.Path(edutrilha.__file__).resolve().parents[1]
    permitidos = {
        "edutrilha/auth.py",
        "multi_user/identity.py",
        "api/routers/auth.py",
    }
    leitura = re.compile(r"""(?:get\(\s*|\[\s*)["']cpf["']""")
    achados = sorted(
        str(p.relative_to(raiz))
        for p in raiz.rglob("*.py")
        if leitura.search(p.read_text(encoding="utf-8", errors="ignore"))
    )
    assert set(achados) <= permitidos, achados

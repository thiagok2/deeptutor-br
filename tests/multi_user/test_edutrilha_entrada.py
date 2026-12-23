"""Entrada automática no EduTrilha pelo rodapé (specs/20261223-0815-rodape-e-sobre, requisito 2)."""

from __future__ import annotations

import time
from urllib.parse import urlsplit
from uuid import uuid4

from jose import jwt
import pytest

from deeptutor.edutrilha import auth as edutrilha
from deeptutor.edutrilha import entrada

SEGREDO = "s" * 48
BASE = "https://edutrilha.test"


@pytest.fixture
def ligado(monkeypatch):
    monkeypatch.setenv(entrada.SEGREDO_ENV, SEGREDO)
    monkeypatch.setattr(edutrilha, "base_url", lambda: BASE)


def _ler(url: str) -> dict:
    partes = urlsplit(url)
    assert partes.path == entrada.PORTA
    assert partes.query == ""  # nada na parte que vai ao servidor
    assert partes.fragment.startswith("bilhete=")
    return jwt.decode(
        partes.fragment.removeprefix("bilhete="), SEGREDO, algorithms=["HS256"],
        audience=entrada.PUBLICO, issuer=entrada.EMISSOR,
    )


def test_conta_vinculada_recebe_bilhete_curto_e_so_com_o_id(ligado):
    pessoa = str(uuid4())
    dados = _ler(entrada.url_de_entrada(pessoa))

    assert dados["sub"] == pessoa
    assert dados["exp"] - dados["iat"] == 60
    assert abs(dados["iat"] - time.time()) < 5
    assert set(dados) == {"iss", "aud", "sub", "iat", "exp", "jti"}


def test_cada_bilhete_tem_numero_unico(ligado):
    pessoa = str(uuid4())
    assert _ler(entrada.url_de_entrada(pessoa))["jti"] != _ler(entrada.url_de_entrada(pessoa))["jti"]


def test_sem_vinculo_ou_sem_segredo_abre_como_hoje(monkeypatch):
    monkeypatch.setattr(edutrilha, "base_url", lambda: BASE)
    monkeypatch.setenv(entrada.SEGREDO_ENV, SEGREDO)
    assert entrada.url_de_entrada(None) == BASE + "/"

    monkeypatch.delenv(entrada.SEGREDO_ENV)
    assert entrada.url_de_entrada(str(uuid4())) == BASE + "/"

    monkeypatch.setenv(entrada.SEGREDO_ENV, "curto")  # segredo fraco = desligado
    assert entrada.url_de_entrada(str(uuid4())) == BASE + "/"


def test_endereco_da_tela_separado_so_no_ambiente_local(ligado, monkeypatch):
    monkeypatch.setenv("EDUTRILHA_ENTRADA_URL", "http://localhost:5173/")
    assert entrada.url_de_entrada("u-1").startswith("http://localhost:5173/entrar-pelo-tutor#bilhete=")
    monkeypatch.setenv("EDUTRILHA_ENTRADA_URL", "http://outro.site")  # http fora da própria máquina: ignorado
    assert entrada.url_de_entrada("u-1").startswith(BASE + "/entrar-pelo-tutor#bilhete=")


def test_sem_endereco_do_edutrilha_deixa_a_tela_decidir(monkeypatch):
    monkeypatch.setenv(entrada.SEGREDO_ENV, SEGREDO)
    monkeypatch.setattr(edutrilha, "base_url", lambda: "")
    assert entrada.url_de_entrada(str(uuid4())) == ""


def test_rota_usa_a_conta_logada_e_nao_loga_o_bilhete(ligado, mu_isolated_root, monkeypatch, caplog):
    import logging

    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from deeptutor.edutrilha.ficha import api as ficha_api
    from deeptutor.multi_user import identity
    from deeptutor.multi_user.models import CurrentUser

    person = edutrilha.Person(edutrilha_id=str(uuid4()), name="Maria", is_admin=False)
    username, record = edutrilha.link_account(person, "52998224725")
    monkeypatch.setattr(
        ficha_api, "get_current_user",
        lambda: CurrentUser(id=record["id"], username=username, role="user", scope=None),
    )
    caplog.set_level(logging.DEBUG)
    app = FastAPI()
    app.include_router(ficha_api.router, prefix="/api/edutrilha")

    url = TestClient(app).post("/api/edutrilha/entrada").json()["url"]

    dados = _ler(url)
    assert dados["sub"] == person.edutrilha_id
    assert "52998224725" not in url
    assert url.split("#bilhete=")[1] not in caplog.text
    assert identity.load_users()[username]["edutrilha_id"] == person.edutrilha_id

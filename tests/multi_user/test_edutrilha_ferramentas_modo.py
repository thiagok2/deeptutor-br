"""Modo do gestor guardado no servidor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D1, tarefa 1)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from deeptutor.edutrilha.ferramentas import modo as modo_mod
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/modo"


# --- o módulo ------------------------------------------------------------------------------------


def test_sem_arquivo_e_gestor(tmp_path):
    assert modo_mod.modo_do_gestor("g1", raiz=tmp_path) == "gestor"


@pytest.mark.parametrize("modo", sorted(modo_mod.MODOS))
def test_grava_e_le(tmp_path, modo):
    assert modo_mod.guardar_modo("g1", modo, raiz=tmp_path) is True
    assert modo_mod.modo_do_gestor("g1", raiz=tmp_path) == modo
    assert not list((tmp_path / "edutrilha").glob(".modo-*"))  # sem temporário esquecido


def test_valor_invalido_nao_grava(tmp_path):
    with pytest.raises(ValueError):
        modo_mod.guardar_modo("g1", "aluno", raiz=tmp_path)
    assert not (tmp_path / "edutrilha" / "modo.json").exists()


@pytest.mark.parametrize("conteudo", ["{quebrado", json.dumps({"modo": "aluno"}), json.dumps(["professor"]), ""])
def test_arquivo_ruim_vira_padrao(tmp_path, conteudo):
    p = tmp_path / "edutrilha" / "modo.json"
    p.parent.mkdir(parents=True)
    p.write_text(conteudo, encoding="utf-8")
    assert modo_mod.modo_do_gestor("g1", raiz=tmp_path) == "gestor"


def test_falha_ao_gravar_nao_levanta(tmp_path):
    bloqueio = tmp_path / "edutrilha"
    bloqueio.write_text("sou um arquivo, não uma pasta", encoding="utf-8")
    assert modo_mod.guardar_modo("g1", "professor", raiz=tmp_path) is False


# --- a rota --------------------------------------------------------------------------------------


def _gestor(tutor):  # noqa: F811
    client, connect = tutor
    connect(_ok(["GESTOR_REDE"]))
    from deeptutor.api.main import app

    completo = TestClient(app)
    assert _sign_in(client).status_code == 200
    for nome, valor in client.cookies.items():
        completo.cookies.set(nome, valor)
    return completo


def test_docente_recebe_403(tutor, catalogo):  # noqa: F811
    api = _professor(tutor)
    assert api.get(BASE).status_code == 403
    assert api.post(BASE, json={"modo": "professor"}).status_code == 403


def test_gestor_grava_e_le_o_proprio_modo(tutor, catalogo):  # noqa: F811
    api = _gestor(tutor)
    assert api.get(BASE).json() == {"modo": "gestor"}
    r = api.post(BASE, json={"modo": "professor"})
    assert r.status_code == 200 and r.json() == {"modo": "professor"}
    assert api.get(BASE).json() == {"modo": "professor"}


def test_gestor_valor_invalido_400(tutor, catalogo):  # noqa: F811
    api = _gestor(tutor)
    assert api.post(BASE, json={"modo": "aluno"}).status_code == 400
    assert api.get(BASE).json() == {"modo": "gestor"}


def test_admin_grava_o_proprio(tutor):  # noqa: F811
    api = _admin()
    assert api.post(BASE, json={"modo": "normas"}).status_code == 200
    assert api.get(BASE).json() == {"modo": "normas"}


def test_rota_registrada_no_manifesto():
    manifesto = json.loads(Path("deeptutor/modules/manifests/server.json").read_text(encoding="utf-8"))
    rotas = {r["reference"]: (r.get("options", {}).get("prefix"), r.get("auth")) for r in manifesto["routes"]}
    assert rotas["deeptutor.edutrilha.ferramentas.api:router"] == ("/api/edutrilha", "authenticated")


# --- /api/edutrilha/ferramentas (tarefa 7) -------------------------------------------------------

FERRAMENTAS = "/api/edutrilha/ferramentas"


def test_ferramentas_da_politica():
    from deeptutor.edutrilha import politica_docente as pol
    from deeptutor.edutrilha.ferramentas.api import ferramentas_da_politica

    assert ferramentas_da_politica(None) == {"leitura": True, "escrita_ia": True}
    assert ferramentas_da_politica(pol.politica_do_perfil("DOCENTE")) == {"leitura": False, "escrita_ia": False}
    assert ferramentas_da_politica(pol.politica_do_perfil("GESTOR_REDE")) == {"leitura": True, "escrita_ia": True}
    assert ferramentas_da_politica(pol.politica_do_perfil("GESTOR_REDE", "professor")) == {"leitura": False, "escrita_ia": False}
    assert ferramentas_da_politica(pol.POLITICA_ALUNO) == {"leitura": False, "escrita_ia": False}


def test_rota_ferramentas_por_perfil_e_modo(tutor, catalogo):  # noqa: F811
    assert _professor(tutor).get(FERRAMENTAS).json() == {"leitura": False, "escrita_ia": False}
    gestor = _gestor(tutor)
    assert gestor.get(FERRAMENTAS).json() == {"leitura": True, "escrita_ia": True}
    assert gestor.post(BASE, json={"modo": "professor"}).status_code == 200
    assert gestor.get(FERRAMENTAS).json() == {"leitura": False, "escrita_ia": False}
    assert _admin().get(FERRAMENTAS).json() == {"leitura": True, "escrita_ia": True}

"""Painel do administrador (specs/20261226-2200-painel-do-administrador): contagens e rota só do admin."""

from __future__ import annotations

import json
import os

import pytest

from deeptutor.edutrilha.painel import numeros
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/painel"
AGORA = 1_800_000_000.0

CONTAS = [
    {"id": "a", "role": "admin"},
    {"id": "p1", "role": "user", "edutrilha_id": "1", "edutrilha_role": "DOCENTE", "username": "p1@x.br"},
    {"id": "p2", "role": "user", "edutrilha_id": "2"},  # sem perfil gravado: vale como professor
    {"id": "g1", "role": "user", "edutrilha_id": "3", "edutrilha_role": "GESTOR_REDE"},
    {"id": "e1", "role": "user", "edutrilha_id": "4", "edutrilha_role": "GESTOR_ESCOLAR"},
    {"id": "solto", "role": "user"},
]


@pytest.fixture(autouse=True)
def _limpa():
    numeros.limpar_cache()
    yield
    numeros.limpar_cache()


@pytest.fixture
def contas(monkeypatch):
    monkeypatch.setattr(numeros, "_contas", lambda: [dict(c) for c in CONTAS])


def test_usuarios_por_perfil(contas):
    assert numeros.usuarios(AGORA) == {
        "total": 6,
        "DOCENTE": 2,
        "GESTOR_ESCOLAR": 1,
        "GESTOR_REDE": 1,
        "admin": 1,
        "outros": 1,
    }


def test_ativos_em_7_e_30_dias_sem_o_admin(contas, monkeypatch):
    ultimo = {"a": AGORA, "p1": AGORA - 2 * numeros.DIA, "p2": AGORA - 20 * numeros.DIA, "g1": AGORA - 40 * numeros.DIA}
    monkeypatch.setattr(numeros, "_ultimo_uso", lambda conta: ultimo.get(conta))
    assert numeros.ativos(AGORA) == {"sete_dias": 1, "trinta_dias": 2}


def test_ultimo_uso_le_o_historico_de_conversa(tmp_path, monkeypatch):
    from deeptutor.multi_user import paths

    class _Servico:
        def get_user_root(self):
            return tmp_path

    monkeypatch.setattr(paths, "get_path_service_for_scope", lambda scope: _Servico())
    assert numeros._ultimo_uso("p1") is None
    db = tmp_path / "chat_history.db"
    db.write_text("x")
    os.utime(db, (AGORA, AGORA))
    assert numeros._ultimo_uso("p1") == AGORA


def test_parceiros_separa_gestor_e_especialistas(monkeypatch):
    from deeptutor.edutrilha import catalogo as catalogo_mod
    from deeptutor.edutrilha.contexto import parceiro as parceiro_mod

    monkeypatch.setattr(
        numeros,
        "_ids_dos_parceiros",
        lambda: ["parceiro-do-gestor-maceio", "parceiro-do-gestor-alagoas", "esp-mat", "math-bot"],
    )
    monkeypatch.setattr(catalogo_mod, "especialistas", lambda: ["esp-mat"])
    monkeypatch.setattr(parceiro_mod, "_mapa", lambda: {("MT", "5"): "esp-mat", ("LP", "5"): "esp-que-nao-existe"})
    assert numeros.parceiros(AGORA) == {
        "total": 4,
        "do_gestor": 2,
        "municipios": 1,
        "estaduais": 1,
        "especialistas": 1,
        "portugues": 0,
        "matematica": 1,
        "outros": 1,
    }


def test_questoes_sem_banco_vira_none(monkeypatch):
    from deeptutor.edutrilha.ficha import fonte

    monkeypatch.setattr(fonte, "consultar", lambda *a, **k: None)
    assert numeros.questoes(AGORA) is None
    monkeypatch.setattr(fonte, "consultar", lambda *a, **k: [{"total": 1856, "portugues": 900, "matematica": 956}])
    assert numeros.questoes(AGORA) == {"total": 1856, "portugues": 900, "matematica": 956}


def test_uma_contagem_que_falha_nao_derruba_as_outras(contas, monkeypatch):
    def quebra(agora):
        raise RuntimeError("fora do ar")

    monkeypatch.setitem(numeros.CONTAGENS, "bases", quebra)
    monkeypatch.setitem(numeros.CONTAGENS, "ativos", lambda agora: {"sete_dias": 0, "trinta_dias": 0})
    monkeypatch.setitem(numeros.CONTAGENS, "questoes", lambda agora: None)
    monkeypatch.setitem(numeros.CONTAGENS, "parceiros", lambda agora: {"total": 0})
    feito = numeros.resumo(AGORA)
    assert feito["numeros"]["bases"] is None
    assert feito["numeros"]["usuarios"]["total"] == 6


def test_resumo_so_tem_contagens(contas, monkeypatch):
    """P4: nenhum nome, e-mail ou id de conta sai do painel."""
    monkeypatch.setitem(numeros.CONTAGENS, "ativos", lambda agora: {"sete_dias": 1, "trinta_dias": 1})
    monkeypatch.setitem(numeros.CONTAGENS, "bases", lambda agora: {"total": 3})
    monkeypatch.setitem(numeros.CONTAGENS, "questoes", lambda agora: {"total": 9})
    monkeypatch.setitem(numeros.CONTAGENS, "parceiros", lambda agora: {"total": 2})
    monkeypatch.setitem(numeros.CONTAGENS, "mensagens", lambda agora: {"novas": 1, "total": 4})
    # Uso por ano (spec 20261227-1700): só totais por ano, sem conta.
    monkeypatch.setitem(numeros.CONTAGENS, "uso_por_ano", lambda agora: {"dias": 30, "professores": 1, "anos": [
        {"ano": "4º ano", "tipo": "leve", "professores": 1, "conversa": 1, "conteudo": 0, "folha": 0, "quiz": 0,
         "pratica": 0}]})
    texto = json.dumps(numeros.resumo(AGORA)["numeros"])
    for conta in CONTAS:
        assert f'"{conta["id"]}"' not in texto
    assert "p1@x.br" not in texto
    for chave, grupo in numeros.resumo(AGORA)["numeros"].items():
        if chave != "uso_por_ano":
            assert all(isinstance(v, int) for v in grupo.values())


def test_resumo_guarda_por_60_segundos(contas, monkeypatch):
    chamadas = []
    monkeypatch.setitem(numeros.CONTAGENS, "bases", lambda agora: chamadas.append(agora) or {"total": 1})
    for chave in ("ativos", "questoes", "parceiros", "uso_por_ano", "mensagens"):
        monkeypatch.setitem(numeros.CONTAGENS, chave, lambda agora: None)
    numeros.resumo(AGORA)
    numeros.resumo(AGORA + 30)
    numeros.resumo(AGORA + 61)
    assert chamadas == [AGORA, AGORA + 61]


def test_rota_so_do_admin(tutor, catalogo, monkeypatch):  # noqa: F811
    """P1: professor recebe 403; admin recebe os números e os parceiros que existem."""
    monkeypatch.setattr(numeros, "resumo", lambda agora=None: {"numeros": {"usuarios": {"total": 2}}, "gerado_em": 1.0})
    monkeypatch.setattr(numeros, "_ids_dos_parceiros", lambda: ["parceiro-do-gestor-maceio"])
    assert _professor(tutor).get(BASE).status_code == 403
    resposta = _admin().get(BASE)
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["numeros"]["usuarios"]["total"] == 2
    assert corpo["parceiros_existentes"] == ["parceiro-do-gestor-maceio"]


def test_rota_registrada_no_manifesto():
    from pathlib import Path

    manifesto = json.loads(Path("deeptutor/modules/manifests/server.json").read_text(encoding="utf-8"))
    rotas = {r["reference"]: r.get("options", {}).get("prefix") for r in manifesto["routes"]}
    assert rotas["deeptutor.edutrilha.painel.api:router"] == BASE

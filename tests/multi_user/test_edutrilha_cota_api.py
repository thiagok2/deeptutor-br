"""Rotas da cota: o professor só vê a própria; equipe, zerar e extra são do admin/gestor de rede."""

from __future__ import annotations

from fastapi.testclient import TestClient
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/cota"


def _admin():
    from deeptutor.api.main import app
    from deeptutor.multi_user import identity
    from deeptutor.services import auth as auth_service

    identity.save_user("chefe@escola.br", auth_service.hash_password("x" * 8), role="admin")
    api = TestClient(app)
    api.cookies.set("dt_token", auth_service.create_token("chefe@escola.br", "admin"))
    return api


def _id_do_professor():
    from deeptutor.multi_user.identity import load_users

    return next(r["id"] for r in load_users().values() if r.get("edutrilha_id"))


def test_professor_ve_a_propria_cota_e_nao_a_equipe(tutor, catalogo):  # noqa: F811
    api = _professor(tutor)
    propria = api.get(BASE)
    assert propria.status_code == 200 and propria.json()["ativa"] is True  # sempre ligada
    alvo = _id_do_professor()
    assert api.get(f"{BASE}/equipe").status_code == 403
    assert api.post(f"{BASE}/{alvo}/zerar", json={"alvo": "janela"}).status_code == 403
    assert api.post(f"{BASE}/{alvo}/extra", json={"janela_uu": 1, "semana_uu": 1, "ate": 1}).status_code == 403
    assert api.get(f"{BASE}/historico").status_code == 403


def test_admin_lista_zera_e_da_extra(tutor, catalogo):  # noqa: F811
    _professor(tutor)
    alvo = _id_do_professor()
    admin = _admin()
    linhas = admin.get(f"{BASE}/equipe").json()["professores"]
    assert [l["id"] for l in linhas] == [alvo]
    assert admin.post(f"{BASE}/{alvo}/zerar", json={"alvo": "ambas"}).status_code == 200
    assert admin.post(f"{BASE}/{alvo}/zerar", json={"alvo": "tudo"}).status_code == 422
    assert admin.post(f"{BASE}/naoexiste/zerar", json={"alvo": "janela"}).status_code == 404
    assert admin.post(f"{BASE}/{alvo}/extra", json={"janela_uu": 10, "semana_uu": 20, "ate": 9e9}).status_code == 200
    acoes = [e["action"] for e in admin.get(f"{BASE}/historico").json()["eventos"]]
    assert "cota_zerar" in acoes and "cota_extra" in acoes
    assert admin.get(BASE).json()["livre"] is True  # admin nunca tem limite


def test_limite_pequeno_bloqueia_o_medidor_e_o_admin_zera(tutor, catalogo, monkeypatch):  # noqa: F811
    import time

    from deeptutor.edutrilha.cota import config as cfgmod
    from deeptutor.edutrilha.cota import estado as estado_mod
    from deeptutor.edutrilha.cota.api import _raiz
    from deeptutor.services.llm import usage_ledger as led

    api = _professor(tutor)
    alvo = _id_do_professor()
    cfg = cfgmod.interpretar({"ativa": True, "perfis": {"padrao": {"janela_uu": 100, "semana_uu": 100000}}})
    monkeypatch.setattr(cfgmod, "carregar", lambda *a, **k: cfg)
    agora = time.time()
    raiz = _raiz(alvo)
    estado_mod.abrir_janela(alvo, agora - 600, raiz=raiz)
    led.record_call(
        raiz / "usage.sqlite3",
        {"call_id": "c1", "prompt_tokens": 500, "completion_tokens": 50, "estimated": False},
        started_at=agora - 300,
    )
    antes = api.get(BASE).json()
    assert antes["bloqueado"] is True and antes["motivo"] == "janela" and antes["janela_pct"] == 100
    assert "limite" in antes["mensagem"]
    assert antes["ultima_resposta_pct"] == 700.0  # 700 UU contra o limite de 100 (a tela limita a 100%)

    assert _admin().post(f"{BASE}/{alvo}/zerar", json={"alvo": "janela"}).status_code == 200
    depois = api.get(BASE).json()
    assert depois["bloqueado"] is False and depois["janela_pct"] == 0
    assert (raiz / "usage.sqlite3").exists()  # o registro de uso continua


def test_a_pasta_da_equipe_e_a_do_turno_sao_a_mesma(tutor, catalogo):  # noqa: F811
    """O bloqueio (pasta do dono, no turno) e a tela da equipe (pasta por id) medem no mesmo lugar."""
    from deeptutor.edutrilha.cota.api import _raiz
    from deeptutor.multi_user.context import CurrentUser
    from deeptutor.multi_user.paths import get_owner_path_service, scope_for_user, user_context

    _professor(tutor)
    alvo = _id_do_professor()
    eu = CurrentUser(id=alvo, username="p", role="user", scope=scope_for_user(alvo, is_admin=False))
    with user_context(eu, prepare_paths=True):
        assert get_owner_path_service().get_user_root() == _raiz(alvo)


def test_gestor_de_rede_so_zera_e_ve_professor_da_propria_rede(tutor, catalogo, monkeypatch):  # noqa: F811
    """specs/20261223-1130-tela-de-professores: zerar segue a mesma regra de rede da Ficha."""
    from types import SimpleNamespace

    from deeptutor.edutrilha import ficha as ficha_mod
    from deeptutor.edutrilha.cota import api as cota_rotas
    from deeptutor.edutrilha.ficha import api as ficha_rotas
    from deeptutor.edutrilha.ficha.modelos import Escola
    from deeptutor.multi_user.identity import load_users

    _professor(tutor)
    alvo = _id_do_professor()
    eid = next(r["edutrilha_id"] for r in load_users().values() if r.get("edutrilha_id"))
    gestor = SimpleNamespace(id="g", is_admin=False, username="g")
    monkeypatch.setattr(cota_rotas, "_quem", lambda: (gestor, "GESTOR_REDE"))
    monkeypatch.setattr(ficha_rotas, "_redes_permitidas", lambda u: {"r1"})
    admin = _admin()  # só para passar pela autenticação; quem age vem do _quem trocado

    monkeypatch.setattr(ficha_mod, "escolas_dos_professores", lambda ids, agora=None: {eid: (Escola("e2", "E2", "", "r2", "Rede 2"),)})
    assert admin.post(f"{BASE}/{alvo}/zerar", json={"alvo": "janela"}).status_code == 404
    assert admin.get(f"{BASE}/equipe").json()["professores"] == []

    monkeypatch.setattr(ficha_mod, "escolas_dos_professores", lambda ids, agora=None: {eid: (Escola("e1", "E1", "", "r1", "Rede 1"),)})
    assert admin.post(f"{BASE}/{alvo}/zerar", json={"alvo": "janela"}).status_code == 200
    assert [l["id"] for l in admin.get(f"{BASE}/equipe").json()["professores"]] == [alvo]

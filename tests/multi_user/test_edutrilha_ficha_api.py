"""Rotas da Ficha: o professor vê a própria; ver outro e a lista são do admin/gestor de rede."""

from __future__ import annotations

from tests.multi_user.test_edutrilha_cota_api import _admin, _id_do_professor
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

from deeptutor.edutrilha import ficha as ficha_mod
from deeptutor.edutrilha.ficha.modelos import Escola, Ficha, Turma

BASE = "/api/edutrilha"


def _ficha(pid: str) -> Ficha:
    escola = Escola("e1", "Escola Joaquim Nabuco", "PROFESSOR", "r1", "Rede Municipal de Maceió")
    turma = Turma("t1", "5º A", "FUNDAMENTAL_I", "5", "e1", "TITULAR")
    return Ficha(pid, "Maria da Silva", escolas=(escola,), turmas=(turma,), buscada_em=1.0)


def test_professor_ve_a_propria_ficha_e_nao_a_lista(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(ficha_mod, "ficha_do_professor", lambda pid, raiz=None, agora=None: _ficha(pid))
    api = _professor(tutor)
    r = api.get(f"{BASE}/ficha")
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["integracao"] is True and corpo["ficha"]["escolas"][0]["nome"] == "Escola Joaquim Nabuco"
    assert corpo["ficha"]["turmas"][0]["nome"] == "5º A"
    assert api.get(f"{BASE}/ficha/{_id_do_professor()}").status_code == 403
    assert api.get(f"{BASE}/usuarios").status_code == 403


def test_ficha_desligada_nao_e_erro(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(ficha_mod, "ficha_do_professor", lambda pid, raiz=None, agora=None: None)
    r = _professor(tutor).get(f"{BASE}/ficha")
    assert r.status_code == 200 and r.json()["ficha"] is None


def test_admin_abre_a_ficha_de_um_professor(tutor, catalogo, monkeypatch):  # noqa: F811
    monkeypatch.setattr(ficha_mod, "ficha_do_professor", lambda pid, raiz=None, agora=None: _ficha(pid))
    _professor(tutor)
    admin = _admin()
    r = admin.get(f"{BASE}/ficha/{_id_do_professor()}")
    assert r.status_code == 200 and r.json()["ficha"]["nome"] == "Maria da Silva"
    assert admin.get(f"{BASE}/ficha/naoexiste").status_code == 404


def test_lista_com_busca_por_escola_rede_e_pagina(tutor, catalogo, monkeypatch):  # noqa: F811
    _professor(tutor)
    eid = next(r["edutrilha_id"] for r in __import__("deeptutor.multi_user.identity", fromlist=["x"]).load_users().values() if r.get("edutrilha_id"))
    monkeypatch.setattr(
        ficha_mod,
        "escolas_dos_professores",
        lambda ids, agora=None: {eid: _ficha(eid).escolas},
    )
    admin = _admin()
    todos = admin.get(f"{BASE}/usuarios").json()
    assert todos["integracao"] is True and todos["total"] == 1
    assert todos["itens"][0]["escola"] == "Escola Joaquim Nabuco"
    assert admin.get(f"{BASE}/usuarios", params={"escola": "nabuco"}).json()["total"] == 1
    assert admin.get(f"{BASE}/usuarios", params={"rede": "maceio"}).json()["total"] == 1  # sem acento
    assert admin.get(f"{BASE}/usuarios", params={"escola": "outra"}).json()["total"] == 0
    assert admin.get(f"{BASE}/usuarios", params={"q": "Rede Municipal"}).json()["total"] == 1
    vazia = admin.get(f"{BASE}/usuarios", params={"pagina": 2, "por_pagina": 1}).json()
    assert vazia["itens"] == [] and vazia["total"] == 1
    assert admin.get(f"{BASE}/usuarios", params={"por_pagina": 1000}).status_code == 422


def test_lista_sem_integracao_ainda_lista_e_ignora_filtros_de_escola(tutor, catalogo, monkeypatch):  # noqa: F811
    _professor(tutor)
    monkeypatch.setattr(ficha_mod, "escolas_dos_professores", lambda ids, agora=None: None)
    r = _admin().get(f"{BASE}/usuarios", params={"escola": "qualquer"}).json()
    assert r["integracao"] is False and r["total"] == 1 and r["itens"][0]["escola"] == ""


def test_gestor_de_rede_so_ve_a_propria_rede(tutor, catalogo, monkeypatch):  # noqa: F811
    from types import SimpleNamespace

    from deeptutor.edutrilha.ficha import api as rotas

    gestor = SimpleNamespace(id="g", is_admin=False, username="g")
    contas = [
        ("a", {"id": "ua", "edutrilha_id": "ea", "full_name": "Ana"}),
        ("b", {"id": "ub", "edutrilha_id": "eb", "full_name": "Beto"}),
    ]
    escolas = {
        "eg": (Escola("e1", "E1", "", "r1", "Rede 1"),),
        "ea": (Escola("e1", "E1", "", "r1", "Rede 1"),),
        "eb": (Escola("e2", "E2", "", "r2", "Rede 2"),),
    }
    monkeypatch.setattr(rotas, "_quem", lambda: (gestor, "GESTOR_REDE"))
    monkeypatch.setattr(rotas, "_contas", lambda: contas)
    monkeypatch.setattr(rotas, "_redes_permitidas", lambda u: {"r1"})
    monkeypatch.setattr(ficha_mod, "escolas_dos_professores", lambda ids, agora=None: {i: escolas[i] for i in ids if i in escolas})
    monkeypatch.setattr(ficha_mod, "ficha_do_professor", lambda pid, raiz=None, agora=None: _ficha(pid))
    monkeypatch.setattr(rotas, "_raiz", lambda uid: None)
    api = _admin()  # só para passar pela autenticação; a identidade vem do _quem trocado
    assert [i["nome"] for i in api.get(f"{BASE}/usuarios").json()["itens"]] == ["Ana"]
    assert api.get(f"{BASE}/ficha/ua").status_code == 200
    assert api.get(f"{BASE}/ficha/ub").status_code == 404


def test_redes_permitidas_admin_ve_tudo():
    from types import SimpleNamespace

    from deeptutor.edutrilha.ficha import api as rotas

    assert rotas._redes_permitidas(SimpleNamespace(id="x", is_admin=True)) is None


def test_tela_unica_traz_o_uso_e_o_cpf_so_para_o_administrador(tutor, catalogo, monkeypatch):  # noqa: F811
    """specs/20261223-1130-tela-de-professores: uso da cota na mesma lista; CPF só para o administrador."""
    from types import SimpleNamespace

    from deeptutor.edutrilha.ficha import api as rotas

    _professor(tutor)
    admin = _admin()
    monkeypatch.setattr(ficha_mod, "escolas_dos_professores", lambda ids, agora=None: None)
    item = admin.get(f"{BASE}/usuarios").json()["itens"][0]
    assert set(item["uso"]) == {"janela_pct", "semana_pct", "bloqueado"}
    assert "cpf" in item  # o administrador vê (vazio se a conta entrou antes de o CPF ser guardado)

    gestor = SimpleNamespace(id="g", is_admin=False, username="g")
    monkeypatch.setattr(rotas, "_quem", lambda: (gestor, "GESTOR_REDE"))
    monkeypatch.setattr(rotas, "_redes_permitidas", lambda u: None)
    corpo = admin.get(f"{BASE}/usuarios").json()
    assert corpo["administrador"] is False
    assert all("cpf" not in i for i in corpo["itens"])

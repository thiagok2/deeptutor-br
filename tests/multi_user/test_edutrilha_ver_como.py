"""O administrador vê o Tutor como uma pessoa (specs/20261223-1021-ver-como-pessoa)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from deeptutor.edutrilha import auth as edutrilha
from deeptutor.edutrilha import ver_como
from deeptutor.edutrilha.ficha import api as ficha_api
from deeptutor.edutrilha.ficha.modelos import Escola, Ficha, Turma
from deeptutor.multi_user import learning_access

ADMIN = "admin-1"


def _pessoa(perfil: str, nome: str) -> str:
    person = edutrilha.Person(edutrilha_id=str(uuid4()), name=nome, is_admin=False, perfil=perfil)
    _, record = edutrilha.link_account(person)
    return record["id"]


def _como(monkeypatch, user_id: str, is_admin: bool) -> None:
    monkeypatch.setattr(
        "deeptutor.multi_user.context.get_current_user",
        lambda: SimpleNamespace(id=user_id, username=user_id, role="admin" if is_admin else "user", is_admin=is_admin),
    )


@pytest.fixture
def contas(mu_isolated_root, monkeypatch):
    from deeptutor.edutrilha.contexto import ligacao

    helena = _pessoa("DOCENTE", "Helena Marques")
    sem_turma = _pessoa("DOCENTE", "Carla Sem Turma")
    sonia = _pessoa("GESTOR_ESCOLAR", "Sônia Albuquerque")
    turma = Turma("t1", "9º A", "FUNDAMENTAL_ANOS_FINAIS", "9", "e1", "TITULAR", False, ())
    fichas = {helena: Ficha("p", "Helena", escolas=(Escola("e1", "EM Rui Palmeira"),), turmas=(turma,))}
    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda uid: fichas.get(uid))
    monkeypatch.setattr(ver_como, "_tem_turmas", lambda uid: uid in fichas)
    return SimpleNamespace(helena=helena, sem_turma=sem_turma, sonia=sonia)


def test_sem_ver_como_cada_um_e_a_propria_tela(contas, monkeypatch):
    _como(monkeypatch, contas.helena, is_admin=False)
    assert ver_como.conta_da_tela() == contas.helena
    _como(monkeypatch, ADMIN, is_admin=True)
    assert ver_como.conta_da_tela() is None


def test_administrador_vendo_como_alguem_le_a_tela_dela(contas, monkeypatch):
    _como(monkeypatch, ADMIN, is_admin=True)
    pessoa = ver_como.iniciar(ADMIN, contas.helena)
    assert pessoa == {"conta_id": contas.helena, "nome": "Helena Marques", "perfil": "DOCENTE"}
    assert ver_como.conta_da_tela() == contas.helena
    # a política do turno passa a ser a da pessoa vista (o que ela pode usar)
    assert learning_access.learning_policy_for_user(ADMIN, is_admin=True)["guiada"] is True
    # e o status mostra o perfil dela e quem é
    assert ver_como.para_o_status(ADMIN, True) == ("DOCENTE", pessoa)

    ver_como.encerrar(ADMIN)
    assert ver_como.conta_da_tela() is None
    assert learning_access.learning_policy_for_user(ADMIN, is_admin=True) is None
    assert ver_como.para_o_status(ADMIN, True)[1] is None


def test_quem_nao_e_administrador_nunca_ve_como_outro(contas, monkeypatch):
    ver_como.iniciar(contas.sonia, contas.helena)  # mesmo com um arquivo deixado para a conta comum
    _como(monkeypatch, contas.sonia, is_admin=False)
    assert ver_como.conta_da_tela() == contas.sonia
    assert ver_como.para_o_status(contas.sonia, False) == ("GESTOR_ESCOLAR", None)


def test_conta_que_nao_pode_ser_vista_e_recusada(contas):
    with pytest.raises(ver_como.VerComoRecusado):
        ver_como.iniciar(ADMIN, "nao-existe")


def test_a_escolha_vence_em_8_horas_e_volta_sozinha(contas, monkeypatch):
    ver_como.iniciar(ADMIN, contas.helena)
    arquivo: Path = ver_como._arquivo(ADMIN)
    velho = (datetime.now(timezone.utc) - ver_como.VALIDADE - timedelta(minutes=1)).isoformat()
    arquivo.write_text(json.dumps({"conta": contas.helena, "desde": velho}), encoding="utf-8")
    assert ver_como.pessoa_vista(ADMIN) is None


def test_sorteio_de_professor_so_escolhe_quem_tem_turmas(contas):
    for _ in range(5):
        assert ver_como.sortear(ADMIN, "professor")["conta_id"] == contas.helena
    assert ver_como.sortear(ADMIN, "gestor")["conta_id"] == contas.sonia
    with pytest.raises(ver_como.VerComoRecusado):
        ver_como.sortear(ADMIN, "aluno")


def test_sorteio_sem_ninguem_devolve_nada(mu_isolated_root, monkeypatch):
    monkeypatch.setattr(ver_como, "_tem_turmas", lambda uid: False)
    _pessoa("DOCENTE", "Sem Turma")
    assert ver_como.sortear(ADMIN, "professor") is None


def test_inicio_e_fim_vao_para_a_auditoria(contas, monkeypatch):
    acoes = []
    monkeypatch.setattr("deeptutor.multi_user.audit.log_admin_action", lambda acao, target_user_id=None, summary=None: acoes.append((acao, target_user_id)))
    ver_como.iniciar(ADMIN, contas.helena)
    ver_como.encerrar(ADMIN)
    assert acoes == [("edutrilha.ver_como.inicio", contas.helena), ("edutrilha.ver_como.fim", contas.helena)]


def test_rotas_so_para_administrador_e_a_ficha_da_tela(contas, monkeypatch):
    app = FastAPI()
    app.include_router(ficha_api.router, prefix="/api/edutrilha")
    cliente = TestClient(app)
    for modulo in (ficha_api,):
        monkeypatch.setattr(modulo, "get_current_user", lambda: SimpleNamespace(id=contas.sonia, username="s", is_admin=False))
    _como(monkeypatch, contas.sonia, is_admin=False)
    assert cliente.post("/api/edutrilha/ver-como", json={"conta_id": contas.helena}).status_code == 403
    assert cliente.post("/api/edutrilha/ver-como/sortear", json={"grupo": "professor"}).status_code == 403
    assert cliente.delete("/api/edutrilha/ver-como").status_code == 403
    assert cliente.get("/api/edutrilha/ver-como").json() == {"pessoa": None, "rede": None}

    admin = SimpleNamespace(id=ADMIN, username="admin", role="admin", is_admin=True)
    monkeypatch.setattr(ficha_api, "get_current_user", lambda: admin)
    _como(monkeypatch, ADMIN, is_admin=True)
    assert cliente.post("/api/edutrilha/ver-como", json={"conta_id": "nao-existe"}).status_code == 400
    r = cliente.post("/api/edutrilha/ver-como", json={"conta_id": contas.helena}).json()
    assert r["pessoa"]["nome"] == "Helena Marques"
    assert cliente.get("/api/edutrilha/ver-como").json()["pessoa"]["conta_id"] == contas.helena
    # a Ficha da tela é a da pessoa vista
    assert cliente.get("/api/edutrilha/ficha").json()["conta"]["id"] == contas.helena
    assert cliente.delete("/api/edutrilha/ver-como").json() == {"pessoa": None, "rede": None}
    assert cliente.get("/api/edutrilha/ficha").json()["conta"]["id"] == ADMIN


def test_o_caderno_criado_durante_o_ver_como_fica_com_o_administrador(contas, monkeypatch):
    from deeptutor.edutrilha.contexto import ligacao

    vistos = {}
    monkeypatch.setattr(ligacao, "texto_do_contexto", lambda papel, sel, msg, autor_id=None: vistos.update(conta=papel.conta, autor=autor_id) or "x")
    _como(monkeypatch, ADMIN, is_admin=True)
    ver_como.iniciar(ADMIN, contas.helena)
    ligacao.juntar("", {ligacao.CHAVE: {"turma_id": "t1"}, "content": "questões"})
    assert vistos == {"conta": contas.helena, "autor": ADMIN}


def test_leituras_do_edutrilha_passam_pelo_papel_da_tela():
    """Guarda: quem lê Ficha, perfil ou parceiro para a tela usa o papel da tela (``papel.py``, que olha o ver como),
    não a conta real."""
    raiz = Path(__file__).resolve().parents[2] / "deeptutor"
    assert "pessoa_vista" in (raiz / "edutrilha/papel.py").read_text(encoding="utf-8")
    for arquivo in ("edutrilha/contexto/ligacao.py", "edutrilha/contexto/api.py", "edutrilha/ficha/api.py"):
        texto = (raiz / arquivo).read_text(encoding="utf-8")
        assert "papel_da_tela" in texto or "turmas_da_tela" in texto, arquivo
        assert "ficha_da_conta(user.id)" not in texto and "ficha_da_conta(get_current_user().id)" not in texto, arquivo


def test_sortear_outro_troca_de_pessoa_quando_ha_outra(mu_isolated_root, monkeypatch):
    monkeypatch.setattr(ver_como, "_tem_turmas", lambda uid: True)
    a, b = _pessoa("DOCENTE", "Ana"), _pessoa("DOCENTE", "Bia")
    primeira = ver_como.sortear(ADMIN, "professor")["conta_id"]
    for _ in range(5):
        seguinte = ver_como.sortear(ADMIN, "professor")["conta_id"]
        assert seguinte != primeira and seguinte in {a, b}
        primeira = seguinte

"""Papel da tela, catálogo de parceiros, administrador como gestor da rede e normas da rede (spec 20261226-1810, D8–D10)."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from tests.multi_user.edutrilha_papel import ADMIN, ADMIN_COMO_REDE, DOCENTE, GESTOR_REDE, na_tela

from deeptutor.edutrilha import catalogo, papel, ver_como
from deeptutor.edutrilha.contexto import alcance, ligacao
from deeptutor.edutrilha.ficha.modelos import Escola, Ficha, Turma
from deeptutor.edutrilha.gestor.rede import RedeDoGestor

GUIADA = {"allowed_capabilities": ["chat"], "guiada": True}
T1 = "11111111-1111-4111-8111-111111111111"
MACEIO = RedeDoGestor("", "r1", "Rede Municipal de Maceió", "MUNICIPAL", "AL", "Maceió", "2704302")
OUTRA = RedeDoGestor("", "r2", "Rede Municipal de Murici", "MUNICIPAL", "AL", "Murici", "2705507")
NORMAS = "parceiro-de-normas-maceio"
REDES = [{"rede_id": "r1", "nome": "Rede Municipal de Maceió", "uf": "AL", "municipio": "Maceió",
          "esfera": "MUNICIPAL", "escolas": 7, "turmas": 14}]


@pytest.fixture(autouse=True)
def _limpa():
    alcance.limpar_cache()
    catalogo.limpar_cache()
    ligacao._consultas_registradas.clear()
    yield
    alcance.limpar_cache()
    catalogo.limpar_cache()


def _ficha():
    return Ficha("p", escolas=(Escola("e1", "Escola Rui Palmeira"),), turmas=(Turma(T1, "9º A", escola_id="e1"),))


def _normas(monkeypatch, papeis=("docente", "gestor_escolar", "gestor_rede")):
    monkeypatch.setattr(catalogo, "_mapa_normas", lambda: {"papeis": list(papeis), "municipal": {"2704302": NORMAS}})


def _redes_do_papel(monkeypatch, redes):
    monkeypatch.setattr(catalogo, "redes_do_papel", lambda p, agora=None: list(redes))


# --- papel da tela (D8) ---------------------------------------------------------------------------


def _admin(monkeypatch, pessoa=None, rede=None):
    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", lambda: SimpleNamespace(id="adm", is_admin=True))
    monkeypatch.setattr(ver_como, "pessoa_vista", lambda uid: pessoa)
    monkeypatch.setattr(ver_como, "rede_vista", lambda uid: rede)


def test_administrador_na_propria_tela_e_admin_e_nao_usa_nada_do_professor(monkeypatch):
    _admin(monkeypatch)
    p = papel.papel_da_tela()
    assert p == ADMIN
    assert not papel.ve_turmas(p) and not papel.pode_modo_professor(p)
    na_tela(monkeypatch, p)
    payload = {"content": "oi", "consult_partner_id": "qualquer", "config": {"edutrilha_contexto": {"turma_id": T1}}}
    assert ligacao.aplicar(GUIADA, payload) == payload  # nada muda para o administrador


def test_administrador_vendo_uma_pessoa_recebe_o_papel_dela(monkeypatch):
    _admin(monkeypatch, pessoa="d9")
    monkeypatch.setattr("deeptutor.edutrilha.politica_docente.perfil_da_conta", lambda uid: "DOCENTE" if uid == "d9" else None)
    assert papel.papel_da_tela() == papel.Papel("docente", "d9", "DOCENTE")


def test_administrador_como_gestor_da_rede_tem_o_papel_de_gestor_sem_conta(monkeypatch):
    _admin(monkeypatch, rede="r1")
    p = papel.papel_da_tela()
    assert p.tipo == "gestor_rede" and p.conta is None and p.rede_id == "r1" and p.como_rede and p.chave == "rede:r1"


def test_professor_nunca_tem_modo_professor_nem_rota_de_gestor(monkeypatch):
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: _ficha())
    assert papel.pode_modo_professor(DOCENTE) is False
    assert papel.usa_contexto(DOCENTE, {}) is True
    assert catalogo.parceiro_do_gestor(DOCENTE) is None


def test_gestor_so_usa_contexto_no_modo_professor_e_se_alcanca_turmas(monkeypatch):
    pedido = {"config": {papel.MODO_CHAVE: papel.MODO_PROFESSOR}}
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: _ficha())
    assert papel.usa_contexto(GESTOR_REDE, {}) is False
    assert papel.usa_contexto(GESTOR_REDE, pedido) is True
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: Ficha("p"))
    assert papel.usa_contexto(GESTOR_REDE, pedido) is False


def test_erro_ao_saber_o_papel_nega(monkeypatch):
    def quebra():
        raise RuntimeError("sem contexto")

    monkeypatch.setattr("deeptutor.multi_user.context.get_current_user", quebra)
    assert papel.papel_da_tela() == papel.NENHUM


# --- administrador como gestor da rede (D9) -------------------------------------------------------


def test_alcance_da_rede_escolhida_tem_cache_proprio(monkeypatch):
    pedidos = []
    turmas = [{"turma_id": T1, "nome": "9º A", "ano_escolar": "9", "escola_id": "e1", "escola_nome": "Escola Rui Palmeira"}]
    monkeypatch.setattr(alcance, "_buscar", lambda r, e: pedidos.append((r, e)) or (turmas, []))
    monkeypatch.setattr(alcance, "_escopo", lambda pessoa: pytest.fail("como rede não lê vínculo"))
    ficha = alcance.alcance_do_papel(ADMIN_COMO_REDE)
    assert [t.turma_id for t in ficha.turmas] == [T1] and pedidos == [(["r1"], [])]
    assert alcance.alcance_do_papel(ADMIN_COMO_REDE) is ficha  # cache pela chave "rede:r1"
    assert "rede:r1" in alcance._cache


def test_parceiro_do_gestor_no_como_rede_vem_da_rede_escolhida(monkeypatch):
    _redes_do_papel(monkeypatch, [MACEIO])
    assert catalogo.parceiro_do_gestor(ADMIN_COMO_REDE) == "parceiro-do-gestor-maceio"
    _redes_do_papel(monkeypatch, [RedeDoGestor("", "r9", "Rede X", "MUNICIPAL", "PE", "X", "2600000")])
    assert catalogo.parceiro_do_gestor(ADMIN_COMO_REDE) == "parceiro-do-gestor-alagoas"  # sem próprio: o padrão


def test_turno_do_administrador_como_rede_vai_ao_parceiro_da_rede_e_no_modo_professor_ao_especialista(monkeypatch):
    na_tela(monkeypatch, ADMIN_COMO_REDE)
    _redes_do_papel(monkeypatch, [MACEIO])
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: _ficha())
    monkeypatch.setattr(ligacao, "_parceiro_da_turma", lambda p, s: "parceiro-de-matem-tica-9-ano")
    saida = ligacao.aplicar(GUIADA, {"content": "oi"})
    assert saida["consult_partner_id"] == "parceiro-do-gestor-maceio"
    pedido = {"content": "oi", "config": {"edutrilha_contexto": {"turma_id": T1}, papel.MODO_CHAVE: papel.MODO_PROFESSOR}}
    saida = ligacao.aplicar(GUIADA, pedido)
    assert saida[ligacao.CHAVE] == {"turma_id": T1} and saida["consult_partner_id"] == "parceiro-de-matem-tica-9-ano"


def test_registro_do_administrador_como_rede_vai_ao_log_do_servidor(monkeypatch, caplog):
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: _ficha())
    monkeypatch.setattr("deeptutor.multi_user.audit.log_usage", lambda *a, **k: pytest.fail("log_usage não grava administrador"))
    with caplog.at_level("INFO", logger=ligacao.logger.name):
        ligacao.registrar_consulta_do_gestor(ADMIN_COMO_REDE, T1)
        ligacao.registrar_consulta_do_gestor(ADMIN_COMO_REDE, T1)
    assert sum("consultou a turma" in r.message for r in caplog.records) == 1


@pytest.fixture
def estado(mu_isolated_root, monkeypatch):
    monkeypatch.setattr(ver_como, "redes_com_turma", lambda: REDES)
    monkeypatch.setattr(ver_como, "_registrar", lambda *a, **k: None)


def test_iniciar_rede_exige_rede_com_turma_e_e_exclusivo_com_a_pessoa(estado, monkeypatch):
    with pytest.raises(ver_como.VerComoRecusado):
        ver_como.iniciar_rede("adm", "r-sem-turma")
    ver_como._gravar("adm", {"conta": "alguem"})
    assert ver_como.iniciar_rede("adm", "r1")["nome"] == "Rede Municipal de Maceió"
    assert ver_como.rede_vista("adm") == "r1"
    assert json.loads(ver_como._arquivo("adm").read_text())["rede"] == "r1"
    assert "conta" not in json.loads(ver_como._arquivo("adm").read_text())  # a pessoa saiu
    perfil, faixa = ver_como.para_o_status("adm", True)
    assert perfil == "GESTOR_REDE" and faixa["conta_id"] is None and faixa["rede"]["rede_id"] == "r1"
    ver_como.encerrar("adm")
    assert ver_como.rede_vista("adm") is None


def test_rotas_das_redes_so_para_administrador(estado, monkeypatch):
    from deeptutor.edutrilha.ficha import api as ficha_api

    app = FastAPI()
    app.include_router(ficha_api.router, prefix="/api/edutrilha")
    cliente = TestClient(app)
    monkeypatch.setattr(ficha_api, "get_current_user", lambda: SimpleNamespace(id="g", is_admin=False))
    assert cliente.get("/api/edutrilha/ver-como/redes").status_code == 403
    assert cliente.post("/api/edutrilha/ver-como/rede", json={"rede_id": "r1"}).status_code == 403
    monkeypatch.setattr(ficha_api, "get_current_user", lambda: SimpleNamespace(id="adm", is_admin=True))
    assert cliente.get("/api/edutrilha/ver-como/redes").json() == {"redes": REDES, "disponivel": True}
    assert cliente.post("/api/edutrilha/ver-como/rede", json={"rede_id": "nao"}).status_code == 400
    assert cliente.post("/api/edutrilha/ver-como/rede", json={"rede_id": "r1"}).json()["rede"]["turmas"] == 14
    assert cliente.get("/api/edutrilha/ver-como").json()["rede"]["rede_id"] == "r1"
    assert cliente.delete("/api/edutrilha/ver-como").json() == {"pessoa": None, "rede": None}


def test_meu_parceiro_do_administrador_como_rede(monkeypatch):
    from deeptutor.edutrilha.ficha import api as ficha_api

    na_tela(monkeypatch, ADMIN_COMO_REDE)
    _redes_do_papel(monkeypatch, [MACEIO])
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: _ficha())
    monkeypatch.setattr(catalogo, "_mapa_normas", lambda: {})  # sem parceiro de normas neste teste
    r = ficha_api.meu_parceiro()
    assert r["perfil"] == "GESTOR_REDE" and r["conta"] == "rede:r1" and r["da_aula"] is True
    assert r["parceiro"]["nome"] == "Parceiro do Gestor · Maceió" and r["padrao"] is False
    assert r["papel"] == {"tipo": "gestor_rede", "como_rede": True, "rede_id": "r1", "pode_modo_professor": True, "normas": False}
    na_tela(monkeypatch, ADMIN)
    assert ficha_api.meu_parceiro()["papel"] is None


# --- normas da rede (D10) -------------------------------------------------------------------------


def test_sem_parceiro_de_normas_nao_consulta_o_banco(monkeypatch):
    monkeypatch.setattr(catalogo, "redes_do_papel", lambda p, agora=None: pytest.fail("sem normas, sem banco"))
    monkeypatch.setattr(catalogo, "_mapa_normas", lambda: {"papeis": ["docente"], "municipal": {}, "estadual": {}})
    assert catalogo.normas_da_rede(DOCENTE) is None


def test_mapa_real_tem_maceio_e_alagoas():
    """Spec 20261226-2234: os parceiros de normas de Maceió (municipal) e Alagoas (estadual)."""
    mapa = json.loads(catalogo._NORMAS.read_text(encoding="utf-8"))
    assert mapa["municipal"] == {"2704302": "normas-maceio"} and mapa["estadual"] == {"AL": "normas-alagoas"}


def test_normas_so_para_a_rede_e_os_papeis_do_mapa(monkeypatch):
    _normas(monkeypatch)
    _redes_do_papel(monkeypatch, [MACEIO])
    assert catalogo.normas_da_rede(DOCENTE) == NORMAS
    assert catalogo.normas_da_rede(GESTOR_REDE) == NORMAS
    assert catalogo.normas_da_rede(ADMIN_COMO_REDE) == NORMAS
    assert catalogo.normas_da_rede(ADMIN) is None
    _redes_do_papel(monkeypatch, [OUTRA])
    assert catalogo.normas_da_rede(DOCENTE) is None  # outra rede, outro (nenhum) parceiro
    _normas(monkeypatch, papeis=("gestor_rede",))
    _redes_do_papel(monkeypatch, [MACEIO])
    assert catalogo.normas_da_rede(DOCENTE) is None


def test_turno_de_normas_vai_ao_parceiro_da_rede_sem_turma(monkeypatch):
    na_tela(monkeypatch, DOCENTE)
    _normas(monkeypatch)
    _redes_do_papel(monkeypatch, [MACEIO])
    pedido = {"content": "o que diz a resolução?", "consult_partner_id": "forjado",
              "config": {"edutrilha_contexto": {"turma_id": T1}, papel.MODO_CHAVE: papel.MODO_NORMAS}}
    saida = ligacao.aplicar(GUIADA, pedido)
    assert saida["consult_partner_id"] == NORMAS and ligacao.CHAVE not in saida
    # rede sem parceiro de normas: segue o caminho de sempre do docente (o id forjado é descartado)
    _redes_do_papel(monkeypatch, [OUTRA])
    monkeypatch.setattr(ligacao, "_parceiro_da_turma", lambda p, s: None)
    saida = ligacao.aplicar(GUIADA, pedido)
    assert saida["consult_partner_id"] is None and ligacao.CHAVE in saida


def test_redes_do_papel_por_tipo(monkeypatch):
    from deeptutor.edutrilha.gestor import rede as rede_mod

    pedidos = []
    monkeypatch.setattr(rede_mod, "redes_por_id", lambda ids: pedidos.append(("id", ids)) or [MACEIO])
    monkeypatch.setattr(rede_mod, "redes_das_escolas", lambda ids: pedidos.append(("escolas", ids)) or [MACEIO])
    monkeypatch.setattr(rede_mod, "redes_do_gestor", lambda pessoa: pedidos.append(("gestor", pessoa)) or [MACEIO])
    monkeypatch.setattr("deeptutor.edutrilha.gestor.acesso._pessoa", lambda uid: f"pessoa-{uid}")
    monkeypatch.setattr(ligacao, "ficha_da_conta", lambda uid: _ficha())
    for p in (ADMIN_COMO_REDE, GESTOR_REDE, DOCENTE, ADMIN):
        catalogo.redes_do_papel(p)
    assert pedidos == [("id", ["r1"]), ("gestor", "pessoa-g1"), ("escolas", ["e1"])]


def test_login_concede_normas_e_as_refaz_a_cada_vez(monkeypatch):
    from deeptutor.edutrilha.gestor import acesso

    _normas(monkeypatch)
    _redes_do_papel(monkeypatch, [MACEIO])
    monkeypatch.setattr(acesso, "parceiros_da_conta", lambda uid: [])
    monkeypatch.setattr("deeptutor.edutrilha.politica_docente.perfil_da_conta", lambda uid: "DOCENTE")
    assert catalogo.parceiros_para_conceder("d1") == [
        "parceiro-de-matem-tica-9-ano", "parceiro-de-l-ngua-portuguesa-9-ano",
        "parceiro-de-matem-tica-5-ano", "parceiro-de-l-ngua-portuguesa-5-ano",
        "parceiro-de-matem-tica-4-ano", "parceiro-de-l-ngua-portuguesa-4-ano",
        "parceiro-de-matem-tica-3-ano", "parceiro-de-l-ngua-portuguesa-3-ano",
        "parceiro-de-matem-tica-8-ano", "parceiro-de-l-ngua-portuguesa-8-ano",
        "parceiro-de-matem-tica-7-ano", "parceiro-de-l-ngua-portuguesa-7-ano",
        "parceiro-de-matem-tica-6-ano", "parceiro-de-l-ngua-portuguesa-6-ano",
        "parceiro-de-matem-tica-2-ano", "parceiro-de-l-ngua-portuguesa-2-ano",
        "parceiro-de-matem-tica-1-ano", "parceiro-de-l-ngua-portuguesa-1-ano",
        NORMAS,
    ]
    refeitos = catalogo.refeitos_no_login()
    assert NORMAS in refeitos and "parceiro-do-gestor-maceio" in refeitos
    assert "parceiro-de-matem-tica-9-ano" not in refeitos  # especialista atribuído à mão continua


def test_rota_de_turmas_para_o_administrador_como_rede(monkeypatch):
    from deeptutor.edutrilha.contexto import api as api_mod

    na_tela(monkeypatch, ADMIN_COMO_REDE)
    monkeypatch.setattr(alcance, "alcance_do_papel", lambda p, agora=None: _ficha())
    assert [t["id"] for t in asyncio.run(api_mod.turmas_do_alcance())["ficha"]["turmas"]] == [T1]


def test_politica_da_tela_do_administrador(estado, monkeypatch):
    from deeptutor.edutrilha.politica_docente import POLITICA_POR_PERFIL

    assert ver_como.politica_vista("adm") is None  # na própria tela: tudo, como antes
    ver_como.iniciar_rede("adm", "r1")
    assert ver_como.politica_vista("adm") == POLITICA_POR_PERFIL["GESTOR_REDE"]
    ver_como.encerrar("adm")
    assert ver_como.politica_vista("adm") is None


def test_rota_do_parceiro_mostra_quem_o_turno_usaria(monkeypatch):
    """A tela mostra o mesmo parceiro que o turno usa (``ligacao.destino``)."""
    from deeptutor.edutrilha.contexto import api as api_mod

    monkeypatch.setattr(
        "deeptutor.multi_user.partner_access.visible_partner_cards",
        lambda: [{"partner_id": "parceiro-do-gestor-maceio", "name": "Parceiro do Gestor · Maceió"}],
    )
    na_tela(monkeypatch, ADMIN_COMO_REDE)
    _redes_do_papel(monkeypatch, [MACEIO])
    r = asyncio.run(api_mod.parceiro_da_tela(turma_id="", componente="", faixa="", modo=""))
    assert r == {"parceiro": {"id": "parceiro-do-gestor-maceio", "nome": "Parceiro do Gestor · Maceió"}}
    na_tela(monkeypatch, ADMIN)
    assert asyncio.run(api_mod.parceiro_da_tela(turma_id="", componente="", faixa="", modo="")) == {"parceiro": None}

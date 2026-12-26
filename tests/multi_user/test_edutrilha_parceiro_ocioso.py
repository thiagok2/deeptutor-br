"""Vigia de parceiros parados (spec 20261226-1738, D8)."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
import inspect
from types import SimpleNamespace

import pytest

from deeptutor.edutrilha.parceiros import ocioso


@dataclass
class _Instancia:
    channels: dict = field(default_factory=dict)
    respondendo: bool = False
    running: bool = True

    @property
    def config(self):
        return SimpleNamespace(channels=self.channels)

    @property
    def live_turns(self):
        return {"s": SimpleNamespace(done=not self.respondendo)}


class _Gerente:
    def __init__(self, instancias: dict, auto_start: dict | None = None):
        self._partners = dict(instancias)
        self.auto = auto_start or {}
        self.parados: list[tuple[str, bool]] = []

    def auto_start_enabled(self, partner_id, *, default=False):
        return self.auto.get(partner_id, default)

    async def stop_partner(self, partner_id, *, preserve_auto_start=False):
        self.parados.append((partner_id, preserve_auto_start))
        del self._partners[partner_id]
        return True


@pytest.fixture(autouse=True)
def _limpa(monkeypatch):
    ocioso._ultimo_uso.clear()
    monkeypatch.delenv("EDUTRILHA_PARCEIRO_OCIOSO_MIN", raising=False)
    yield
    ocioso._ultimo_uso.clear()


def _rodar(gerente, agora):
    return asyncio.run(ocioso.conferir(gerente, agora=agora))


def test_descarrega_quem_passou_do_tempo_e_poupa_os_outros():
    gerente = _Gerente(
        {
            "parado": _Instancia(),
            "recente": _Instancia(),
            "com_canal": _Instancia(channels={"telegram": {"enabled": True, "token": "x"}}),
            "respondendo": _Instancia(respondendo=True),
        },
        auto_start={"parado": True},
    )
    for pid in gerente._partners:
        ocioso.marcar_uso(pid, agora=0)
    ocioso.marcar_uso("recente", agora=29 * 60)

    assert _rodar(gerente, agora=30 * 60) == ["parado"]
    assert gerente.parados == [("parado", True)]
    assert set(gerente._partners) == {"recente", "com_canal", "respondendo"}


def test_mantem_a_opcao_de_ligar_ao_reiniciar_como_esta():
    gerente = _Gerente({"sem_opcao": _Instancia()})
    ocioso.marcar_uso("sem_opcao", agora=0)
    _rodar(gerente, agora=31 * 60)
    assert gerente.parados == [("sem_opcao", False)]


def test_opcoes_de_entrega_e_canal_desligado_nao_contam_como_canal():
    assert not ocioso.tem_canal_externo(SimpleNamespace(channels={"send_progress": True}))
    assert not ocioso.tem_canal_externo(SimpleNamespace(channels={"telegram": {"enabled": False}}))
    assert ocioso.tem_canal_externo(SimpleNamespace(channels={"telegram": {"token": "x"}}))


def test_sem_marca_conta_a_partir_da_primeira_conferencia():
    gerente = _Gerente({"ligado_pelo_botao": _Instancia()})
    assert _rodar(gerente, agora=1000 * 60) == []
    assert _rodar(gerente, agora=1030 * 60) == ["ligado_pelo_botao"]


def test_zero_desliga_o_recurso(monkeypatch):
    monkeypatch.setenv("EDUTRILHA_PARCEIRO_OCIOSO_MIN", "0")
    gerente = _Gerente({"parado": _Instancia()})
    ocioso.marcar_uso("parado", agora=0)
    assert _rodar(gerente, agora=10_000 * 60) == []


def test_tempo_por_configuracao(monkeypatch):
    monkeypatch.setenv("EDUTRILHA_PARCEIRO_OCIOSO_MIN", "10")
    gerente = _Gerente({"parado": _Instancia()})
    ocioso.marcar_uso("parado", agora=0)
    assert _rodar(gerente, agora=10 * 60) == ["parado"]


def test_guardas_de_sync_no_upstream():
    from deeptutor.api import main
    from deeptutor.api.routers import partners

    assert "marcar_uso(partner_id)" in inspect.getsource(partners._ensure_running_partner)
    assert "from deeptutor.edutrilha.parceiros.ocioso import vigiar" in inspect.getsource(main)

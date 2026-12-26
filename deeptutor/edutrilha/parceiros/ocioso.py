"""Descarrega o parceiro parado (spec 20261226-1738, D8).

Um parceiro sem canal externo sai da memória depois de
``EDUTRILHA_PARCEIRO_OCIOSO_MIN`` minutos (padrão 30; 0 desliga) sem uso.
A conferência roda a cada 5 minutos, em cada processo, sobre os parceiros que
ele mesmo carregou. A próxima conversa o carrega de novo
(``_ensure_running_partner``).
"""

from __future__ import annotations

import asyncio
import logging
import os
import time
from typing import Any

logger = logging.getLogger(__name__)

INTERVALO_S = 5 * 60
PADRAO_MIN = 30
# Chaves de ``config.channels`` que são opções de entrega, não canais.
_OPCOES_DE_ENTREGA = {"send_progress", "send_tool_hints", "send_max_retries"}

_ultimo_uso: dict[str, float] = {}


def minutos_ocioso() -> float:
    bruto = os.environ.get("EDUTRILHA_PARCEIRO_OCIOSO_MIN", "").strip()
    if not bruto:
        return float(PADRAO_MIN)
    try:
        return max(0.0, float(bruto))
    except ValueError:
        logger.warning("EDUTRILHA_PARCEIRO_OCIOSO_MIN inválido (%r); usando %s", bruto, PADRAO_MIN)
        return float(PADRAO_MIN)


def marcar_uso(partner_id: str, agora: float | None = None) -> None:
    _ultimo_uso[partner_id] = time.monotonic() if agora is None else agora


def tem_canal_externo(config: Any) -> bool:
    canais = getattr(config, "channels", None) or {}
    if not isinstance(canais, dict):
        return bool(canais)
    for nome, valor in canais.items():
        if nome in _OPCOES_DE_ENTREGA:
            continue
        if isinstance(valor, dict) and valor.get("enabled") is False:
            continue
        if valor:
            return True
    return False


def _respondendo(instance: Any) -> bool:
    turnos = getattr(instance, "live_turns", None) or {}
    return any(not getattr(turno, "done", True) for turno in turnos.values())


def _desde(partner_id: str, instance: Any, agora: float) -> float:
    if partner_id in _ultimo_uso:
        return agora - _ultimo_uso[partner_id]
    # Nunca marcado (ligado pelo botão ou ao reiniciar): conta a partir de agora.
    _ultimo_uso[partner_id] = agora
    return 0.0


def quem_descarregar(manager: Any, agora: float, limite_s: float) -> list[str]:
    escolhidos: list[str] = []
    for partner_id, instance in list(getattr(manager, "_partners", {}).items()):
        if not getattr(instance, "running", False):
            continue
        if tem_canal_externo(getattr(instance, "config", None)):
            continue
        if _respondendo(instance):
            continue
        if _desde(partner_id, instance, agora) >= limite_s:
            escolhidos.append(partner_id)
    return escolhidos


async def conferir(manager: Any, agora: float | None = None) -> list[str]:
    """Uma volta do vigia. Devolve os parceiros descarregados."""
    minutos = minutos_ocioso()
    if minutos <= 0:
        return []
    agora = time.monotonic() if agora is None else agora
    feitos: list[str] = []
    for partner_id in quem_descarregar(manager, agora, minutos * 60):
        try:
            # Mantém a opção "ligar ao reiniciar" como está salva (o upstream,
            # ao preservar, trata a falta da opção como ligada).
            manter = bool(manager.auto_start_enabled(partner_id, default=False))
            await manager.stop_partner(partner_id, preserve_auto_start=manter)
            _ultimo_uso.pop(partner_id, None)
            feitos.append(partner_id)
            logger.info("Parceiro '%s' descarregado após %s min sem uso", partner_id, minutos)
        except Exception:
            logger.exception("Falha ao descarregar o parceiro '%s'", partner_id)
    return feitos


async def vigiar(manager: Any, intervalo_s: float = INTERVALO_S) -> None:
    while True:
        await asyncio.sleep(intervalo_s)
        try:
            await conferir(manager)
        except Exception:
            logger.exception("Falha no vigia de parceiros parados")

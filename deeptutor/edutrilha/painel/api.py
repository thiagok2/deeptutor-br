"""Rota do Painel: ``/api/edutrilha/painel``. Registrada em ``modules/manifests/server.json``.

Só administrador (specs/20261226-2200-painel-do-administrador, D4). Devolve só contagens e os ids
dos parceiros que existem, para a tela habilitar as ações que abrem conversa com um parceiro.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from deeptutor.edutrilha.painel import numeros
from deeptutor.multi_user.context import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("")
def painel() -> dict[str, Any]:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só o administrador vê o painel.")
    try:
        existentes = numeros._ids_dos_parceiros()
    except Exception:
        logger.warning("painel: lista de parceiros indisponível", exc_info=True)
        existentes = []
    return {**numeros.resumo(), "parceiros_existentes": existentes}

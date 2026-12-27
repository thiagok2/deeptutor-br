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


@router.get("/gestor")
def painel_do_gestor() -> dict[str, Any]:
    """O Painel do gestor (specs/20261226-2350-painel-do-gestor, D5): só totais do alcance e do geral, e as ações."""
    from deeptutor.edutrilha import catalogo
    from deeptutor.edutrilha.painel import gestor
    from deeptutor.edutrilha.papel import GESTOR_REDE, papel_da_tela, pode_modo_professor

    papel = papel_da_tela()
    if not papel.e_gestor:
        raise HTTPException(status_code=403, detail="Só o gestor vê este painel.")

    def _ou_falso(ler) -> bool:
        try:
            return bool(ler())
        except Exception:
            logger.warning("painel do gestor: ação indisponível", exc_info=False)
            return False

    acoes = {
        "normas": _ou_falso(lambda: catalogo.normas_da_rede(papel) is not None),
        "modo_professor": _ou_falso(lambda: pode_modo_professor(papel)),
        # A tela de equipe e cota: gestor da rede (e o administrador como gestor da rede), como em cota/api.py.
        "equipe": papel.tipo == GESTOR_REDE,
    }
    return {**gestor.resumo(papel), "acoes": acoes}

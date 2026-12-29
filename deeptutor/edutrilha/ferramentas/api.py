"""Rotas das ferramentas: ``/api/edutrilha/modo`` e ``/api/edutrilha/ferramentas``. Registrada em
``modules/manifests/server.json``.

specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor:
- D1: a tela do gestor grava aqui o modo escolhido, para o servidor limitar o gestor no modo professor também nas rotas que
  não são turno do chat;
- D9: a tela pergunta quais ferramentas a conta tem (lido da política atual, um lugar só).
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from deeptutor.edutrilha.ferramentas import modo as modo_mod
from deeptutor.multi_user.context import get_current_user

router = APIRouter()

PERFIS_DE_GESTOR = frozenset({"GESTOR_ESCOLAR", "GESTOR_REDE"})


class PedidoDeModo(BaseModel):
    modo: str


def _pode_ter_modo() -> tuple[str, bool]:
    """``(conta, admin)`` de quem pode gravar o modo: gestor, ou administrador (grava o próprio). Senão 403."""
    user = get_current_user()
    if user.is_admin:
        return user.id, True
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    if perfil_da_conta(user.id) not in PERFIS_DE_GESTOR:
        raise HTTPException(status_code=403, detail="Só o gestor troca de modo.")
    return user.id, False


@router.get("/modo")
def ler_modo() -> dict[str, Any]:
    conta, admin = _pode_ter_modo()
    return {"modo": modo_mod.modo_do_gestor(conta, is_admin=admin)}


@router.post("/modo")
def gravar_modo(pedido: PedidoDeModo) -> dict[str, Any]:
    conta, admin = _pode_ter_modo()
    if pedido.modo not in modo_mod.MODOS:
        raise HTTPException(status_code=400, detail="Modo inválido.")
    if not modo_mod.guardar_modo(conta, pedido.modo, is_admin=admin):
        raise HTTPException(status_code=500, detail="Não foi possível guardar o modo.")
    return {"modo": pedido.modo}


def ferramentas_da_politica(policy: dict[str, Any] | None) -> dict[str, bool]:
    """Leitura imersiva e Escrita com IA pela política; sem política (administrador) tem tudo."""
    if policy is None:
        return {"leitura": True, "escrita_ia": True}
    from deeptutor.edutrilha.politica_docente import SUPERFICIE_ESCRITA_IA

    superficies = set(policy.get("allowed_surfaces") or ())
    capacidades = set(policy.get("allowed_capabilities") or ())
    return {
        "leitura": "reading" in superficies and "immersive_reading" in capacidades,
        "escrita_ia": SUPERFICIE_ESCRITA_IA in superficies,
    }


@router.get("/ferramentas")
def ferramentas() -> dict[str, bool]:
    from deeptutor.multi_user.learning_access import current_learning_policy

    try:
        return ferramentas_da_politica(current_learning_policy())
    except Exception:
        return {"leitura": False, "escrita_ia": False}  # na dúvida a tela não oferece; o servidor decide de todo jeito

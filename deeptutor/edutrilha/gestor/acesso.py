"""Acesso do gestor ao parceiro: quais parceiros a conta recebe no login e para qual a conversa vai.

Falha sempre vira "sem parceiro" (nega); nunca derruba o login nem o turno.
"""

from __future__ import annotations

import logging

from deeptutor.edutrilha.gestor.rede import PERFIS_GESTOR, parceiros_do_gestor, redes_do_gestor

logger = logging.getLogger(__name__)


def e_gestor(user_id: str) -> bool:
    """Conta vinculada ao EduTrilha com perfil de gestor (escola ou rede)."""
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    return perfil_da_conta(user_id) in PERFIS_GESTOR


def parceiros_da_conta(user_id: str) -> list[str]:
    """Parceiros que o vínculo do gestor indica (lê o banco do EduTrilha); ``[]`` se não for gestor ou em erro."""
    try:
        if not e_gestor(user_id):
            return []
        from deeptutor.multi_user.identity import get_user_by_id

        found = get_user_by_id(user_id)
        pessoa = str((found[1] if found else {}).get("edutrilha_id") or "")
        return parceiros_do_gestor(redes_do_gestor(pessoa))
    except Exception:
        logger.warning("gestor: não foi possível resolver os parceiros da conta", exc_info=False)
        return []


def parceiro_do_turno(user_id: str) -> str | None:
    """Parceiro para onde a conversa do gestor vai: o primeiro já concedido à conta no login, ou ``None``.

    Lê a concessão (arquivo local), não o banco: o turno não espera a rede. Com mais de um parceiro, vale o
    primeiro, que é o do primeiro vínculo (ponto em aberto da spec: T1d).
    """
    try:
        if not e_gestor(user_id):
            return None
        from deeptutor.multi_user.grants import load_grant

        for item in load_grant(user_id).get("partners") or []:
            pid = str(item.get("partner_id") or item.get("id") or "").strip()
            if pid:
                return pid
    except Exception:
        logger.warning("gestor: não foi possível ler os parceiros concedidos", exc_info=False)
    return None

"""Acesso do gestor ao parceiro: quais parceiros a conta recebe no login e para qual a conversa vai.

Gestor sem parceiro próprio (rede fora das quatro, sem código IBGE ou banco fora do ar) recebe o padrão, o de
Alagoas (spec 20261223-0859-acesso-por-perfil, D1). Erro nunca derruba o login nem o turno.
"""

from __future__ import annotations

import logging
import os

from deeptutor.edutrilha.gestor.rede import PERFIS_GESTOR, _mapa, parceiros_do_gestor, redes_do_gestor

logger = logging.getLogger(__name__)

# Endereço público do Observatório; as páginas de rede ficam embaixo dele.
OBSERVATORIO_URL = (os.environ.get("EDUTRILHA_OBSERVATORIO_URL") or "https://edutrilha.com.br/observatorio").rstrip("/")


def e_gestor(user_id: str) -> bool:
    """Conta vinculada ao EduTrilha com perfil de gestor (escola ou rede)."""
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    return perfil_da_conta(user_id) in PERFIS_GESTOR


def parceiro_padrao() -> str:
    """Parceiro de quem é gestor sem parceiro próprio (D1 da spec acesso-por-perfil: o de Alagoas)."""
    try:
        return str((_mapa().get("padrao") or {}).get("parceiro") or "").strip()
    except Exception:
        logger.warning("gestor: mapa ilegível; sem parceiro padrão", exc_info=False)
        return ""


def _pessoa(user_id: str) -> str:
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(user_id)
    return str((found[1] if found else {}).get("edutrilha_id") or "")


def parceiros_proprios(user_id: str) -> list[str]:
    """Parceiros que o vínculo do gestor indica (lê o banco do EduTrilha); ``[]`` se não houver ou em erro."""
    try:
        if not e_gestor(user_id):
            return []
        return parceiros_do_gestor(redes_do_gestor(_pessoa(user_id)))
    except Exception:
        logger.warning("gestor: não foi possível resolver os parceiros da conta", exc_info=False)
        return []


def parceiros_da_conta(user_id: str) -> list[str]:
    """Parceiros concedidos ao gestor no login: os do vínculo, ou o padrão (Alagoas) quando não há nenhum.

    Docente e conta sem perfil de gestor: ``[]``.
    """
    if not e_gestor(user_id):
        return []
    proprios = parceiros_proprios(user_id)
    if proprios:
        return proprios
    padrao = parceiro_padrao()
    return [padrao] if padrao else []


def todos_os_parceiros_do_gestor() -> set[str]:
    """Todos os ids de parceiro do gestor que o mapa conhece (para separar dos especialistas do professor)."""
    try:
        mapa = _mapa()
        ids = {*mapa.get("municipal", {}).values(), *mapa.get("estadual", {}).values()}
        padrao = (mapa.get("padrao") or {}).get("parceiro")
        if padrao:
            ids.add(padrao)
        return {str(i) for i in ids if i}
    except Exception:
        return set()


def apresentacao(partner_id: str) -> dict[str, str] | None:
    """Nome, rede e endereço do Observatório do parceiro, como a tela mostra; ``None`` se o mapa não o conhece."""
    try:
        tela = (_mapa().get("telas") or {}).get(partner_id)
    except Exception:
        return None
    if not isinstance(tela, dict):
        return None
    return {
        "id": partner_id,
        "nome": str(tela.get("nome") or ""),
        "rede": str(tela.get("rede") or ""),
        "observatorio_url": OBSERVATORIO_URL + str(tela.get("observatorio") or ""),
    }


def parceiro_do_turno(user_id: str) -> str | None:
    """Parceiro para onde a conversa do gestor vai: o primeiro já concedido à conta no login, ou ``None``.

    Lê a concessão (arquivo local), não o banco: o turno não espera a rede. Com mais de um parceiro, vale o
    primeiro, que é o do primeiro vínculo (ponto em aberto da spec: T1d).
    """
    try:
        if not e_gestor(user_id):
            return None
        from deeptutor.multi_user.grants import load_grant

        do_gestor = todos_os_parceiros_do_gestor()
        for item in load_grant(user_id).get("partners") or []:
            pid = str(item.get("partner_id") or item.get("id") or "").strip()
            # Só parceiro do gestor: um especialista do professor atribuído à mesma conta não vira destino.
            if pid and pid in do_gestor:
                return pid
    except Exception:
        logger.warning("gestor: não foi possível ler os parceiros concedidos", exc_info=False)
    return None

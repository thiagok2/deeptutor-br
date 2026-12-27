"""Catálogo dos parceiros do EduTrilha: qual parceiro atende cada papel (spec 20261226-1810, D10). Um lugar só.

| Tipo             | Mapa                                     | Decide pela                          | Quem usa                          |
|------------------|------------------------------------------|--------------------------------------|-----------------------------------|
| Do gestor        | ``gestor/mapa_parceiros_gestor.json``    | rede (IBGE, UF; senão o padrão AL)   | gestor (e admin como gestor)      |
| Especialista     | ``contexto/mapa_parceiros.json``         | turma e componente                   | docente, gestor no modo professor |
| Normas da rede   | ``parceiros_normas.json``                | rede (IBGE, UF)                      | os papéis listados no mapa        |

Parceiro novo de um desses tipos é uma linha no mapa dele, sem código. Os mapas continuam onde estavam porque a
busca e a conferência de números do gestor também os leem. Falha nega: sem parceiro, o turno segue como está.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from pathlib import Path
import time
from typing import TYPE_CHECKING, Any

from deeptutor.edutrilha.papel import Papel, papel_da_conta

if TYPE_CHECKING:
    from deeptutor.edutrilha.contexto.selecao import Selecao
    from deeptutor.edutrilha.ficha.modelos import Ficha
    from deeptutor.edutrilha.gestor.rede import RedeDoGestor

logger = logging.getLogger(__name__)

_NORMAS = Path(__file__).with_name("parceiros_normas.json")
VALIDADE_SEGUNDOS = 600.0
_redes_cache: dict[str, tuple[float, list[RedeDoGestor]]] = {}


# --- do gestor ----------------------------------------------------------------------------------


def parceiro_do_gestor(papel: Papel) -> str | None:
    """O parceiro da rede do gestor: o concedido no login; no "como gestor da rede", o da rede escolhida."""
    from deeptutor.edutrilha.gestor import acesso
    from deeptutor.edutrilha.gestor.rede import _mapa, parceiro_por_rede

    try:
        if not papel.e_gestor:
            return None
        if not papel.como_rede:
            return acesso.parceiro_do_turno(papel.conta)
        redes = redes_do_papel(papel)
        return (parceiro_por_rede(_mapa(), redes[0]) if redes else None) or acesso.parceiro_padrao() or None
    except Exception:
        logger.warning("catálogo: não consegui saber o parceiro do gestor", exc_info=False)
        return None


# --- especialista -------------------------------------------------------------------------------


def especialista_da_turma(ficha: Ficha | None, selecao: Selecao) -> str | None:
    """O especialista para a turma (e componente) escolhidos, se a turma está no alcance (``ficha``)."""
    from deeptutor.edutrilha.contexto.parceiro import parceiro_da_selecao

    return parceiro_da_selecao(ficha, selecao)


def especialistas() -> list[str]:
    from deeptutor.edutrilha.contexto.parceiro import todos_os_especialistas

    return todos_os_especialistas()


# --- normas da rede -----------------------------------------------------------------------------


def _mapa_normas() -> dict[str, Any]:
    try:
        return json.loads(_NORMAS.read_text(encoding="utf-8"))
    except Exception:
        logger.warning("parceiros_normas.json ilegível; sem parceiro de normas", exc_info=False)
        return {}


def normas_da_rede(papel: Papel) -> str | None:
    """O parceiro de normas da rede do papel, se o mapa tem um para ela e o papel pode usá-lo; senão ``None``."""
    from deeptutor.edutrilha.gestor.rede import parceiro_por_rede

    mapa = _mapa_normas()
    if not (mapa.get("municipal") or mapa.get("estadual")):
        return None  # sem nenhum parceiro de normas, nem consulta o banco
    if papel.tipo not in set(mapa.get("papeis") or ()):
        return None
    for rede in redes_do_papel(papel):
        pid = parceiro_por_rede(mapa, rede)
        if pid:
            return str(pid)
    return None


def redes_do_papel(papel: Papel, agora: float | None = None) -> list[RedeDoGestor]:
    """As redes do papel: as do vínculo (gestor), as das escolas (docente) ou a escolhida (admin como gestor)."""
    from deeptutor.edutrilha.gestor import rede as rede_mod

    if papel.chave is None:
        return []
    agora = time.time() if agora is None else agora
    guardada = _redes_cache.get(papel.chave)
    if guardada and agora - guardada[0] < VALIDADE_SEGUNDOS:
        return guardada[1]
    try:
        if papel.como_rede:
            redes = rede_mod.redes_por_id([str(papel.rede_id)])
        elif papel.e_gestor:
            from deeptutor.edutrilha.gestor.acesso import _pessoa

            redes = rede_mod.redes_do_gestor(_pessoa(str(papel.conta)))
        elif papel.e_docente:
            from deeptutor.edutrilha.contexto.ligacao import ficha_da_conta

            ficha = ficha_da_conta(str(papel.conta))
            redes = rede_mod.redes_das_escolas([e.escola_id for e in (ficha.escolas if ficha else ())])
        else:
            redes = []
    except Exception:
        logger.warning("catálogo: não consegui ler as redes do papel", exc_info=False)
        return []
    _redes_cache[papel.chave] = (agora, redes)
    return redes


# --- concessão no login -------------------------------------------------------------------------


def parceiros_para_conceder(conta: str) -> list[str]:
    """Os parceiros do catálogo para a conta: o do gestor primeiro (é o que a conversa dele usa), os especialistas
    e o de normas da rede. Cada parte falha sozinha, sem derrubar o login."""
    from deeptutor.edutrilha.gestor.acesso import parceiros_da_conta

    papel = papel_da_conta(conta)
    partes: list[str] = []
    for nome, ler in (
        ("do gestor", lambda: parceiros_da_conta(conta)),
        ("especialistas", especialistas),
        ("normas", lambda: [p] if (p := normas_da_rede(papel)) else []),
    ):
        try:
            partes.extend(ler())
        except Exception:
            logger.warning("catálogo: parceiros %s ilegíveis; login segue sem eles", nome, exc_info=False)
    return list(dict.fromkeys(partes))


@dataclass(frozen=True)
class Refeitos:
    """Ids que o login refaz a cada vez, pelo vínculo de hoje (não são "atribuídos à mão")."""

    do_gestor: frozenset[str]
    normas: frozenset[str]

    def __contains__(self, pid: object) -> bool:
        return pid in self.do_gestor or pid in self.normas


def refeitos_no_login() -> Refeitos:
    """Os parceiros do gestor e os de normas que o catálogo conhece.

    Os especialistas não entram: um especialista atribuído à mão pelo Administrador continua valendo.
    """
    from deeptutor.edutrilha.gestor.acesso import todos_os_parceiros_do_gestor

    mapa = _mapa_normas()
    normas = {str(p) for p in (*(mapa.get("municipal") or {}).values(), *(mapa.get("estadual") or {}).values()) if p}
    return Refeitos(frozenset(todos_os_parceiros_do_gestor()), frozenset(normas))


def limpar_cache() -> None:
    _redes_cache.clear()

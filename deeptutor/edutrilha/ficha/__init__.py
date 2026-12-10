"""Ficha do professor (spec 20261210-1200-ficha-do-professor): uma consulta ao banco do EduTrilha.

Cache curto em memória; se o banco não responde, devolve a última ficha boa (marcada
``atual=False``) por até 24 h, guardada em JSON. Nunca levanta erro: sem dado, ``None``,
e cada tela cai para o comportamento de antes.
"""

from __future__ import annotations

from dataclasses import replace
import json
import logging
from pathlib import Path
import time

from deeptutor.edutrilha.ficha import fonte
from deeptutor.edutrilha.ficha.modelos import Escola, Ficha

logger = logging.getLogger(__name__)

VALIDADE_SEGUNDOS = 600.0  # a ficha "fresca"
RESERVA_SEGUNDOS = 24 * 3600.0  # a cópia de reserva ainda serve se o banco cair

_cache: dict[str, tuple[float, Ficha]] = {}
_cache_escolas: dict[str, tuple[float, tuple[Escola, ...]]] = {}


def _arquivo(raiz: Path | None) -> Path:
    if raiz is None:
        from deeptutor.multi_user.paths import get_owner_path_service

        raiz = get_owner_path_service().get_user_root()
    return raiz / "edutrilha" / "ficha.json"


def _ler_reserva(raiz: Path | None, agora: float) -> Ficha | None:
    try:
        arquivo = _arquivo(raiz)
        if not arquivo.exists():
            return None
        ficha = Ficha.de_dict(json.loads(arquivo.read_text("utf-8")))
        if agora - ficha.buscada_em > RESERVA_SEGUNDOS:
            return None
        return replace(ficha, atual=False)
    except Exception:
        logger.warning("ficha: reserva ilegível", exc_info=True)
        return None


def _gravar_reserva(ficha: Ficha, raiz: Path | None) -> None:
    try:
        arquivo = _arquivo(raiz)
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        tmp = arquivo.with_suffix(".tmp")
        tmp.write_text(json.dumps(ficha.para_dict(), allow_nan=False), "utf-8")
        tmp.replace(arquivo)
    except Exception:
        logger.warning("ficha: não consegui gravar a reserva", exc_info=True)


def ficha_do_professor(
    professor_id: str, *, raiz: Path | None = None, agora: float | None = None
) -> Ficha | None:
    """A ficha do professor, ou ``None`` (desligada, sem dados ou banco fora sem reserva)."""
    try:
        agora = time.time() if agora is None else agora
        guardada = _cache.get(professor_id)
        if guardada and agora - guardada[0] < VALIDADE_SEGUNDOS:
            return guardada[1]
        if not fonte.url_do_banco():
            return None
        ficha = fonte.buscar(professor_id)
        if ficha is not None:
            ficha = replace(ficha, buscada_em=agora)
            _cache[professor_id] = (agora, ficha)
            _gravar_reserva(ficha, raiz)
            return ficha
        if guardada:
            return replace(guardada[1], atual=False)
        return _ler_reserva(raiz, agora)
    except Exception:
        logger.warning("ficha: erro inesperado", exc_info=True)
        return None


def escolas_dos_professores(
    professores: list[str], *, agora: float | None = None
) -> dict[str, tuple[Escola, ...]] | None:
    """Escolas de vários professores (para a lista da equipe), com cache de 10 min.

    ``None`` quando a Ficha está desligada ou o banco não respondeu e não há nada guardado.
    Professor sem vínculo aparece como ``()``.
    """
    try:
        agora = time.time() if agora is None else agora
        resultado: dict[str, tuple[Escola, ...]] = {}
        faltam: list[str] = []
        for pid in professores:
            guardada = _cache_escolas.get(pid)
            if guardada and agora - guardada[0] < VALIDADE_SEGUNDOS:
                resultado[pid] = guardada[1]
            else:
                faltam.append(pid)
        if faltam:
            if not fonte.url_do_banco():
                return None
            lidas = fonte.buscar_escolas(faltam)
            if lidas is None:
                # banco fora: usa o que houver guardado, mesmo velho
                for pid in faltam:
                    antiga = _cache_escolas.get(pid)
                    if antiga:
                        resultado[pid] = antiga[1]
                return resultado or None
            for pid in faltam:
                escolas = lidas.get(pid, ())
                _cache_escolas[pid] = (agora, escolas)
                resultado[pid] = escolas
        return resultado
    except Exception:
        logger.warning("ficha: erro inesperado nas escolas", exc_info=True)
        return None

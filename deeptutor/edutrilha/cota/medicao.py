"""Medida em unidades de uso (UU): entrada×1 + cache×0,1 + saída×4 (pesos na configuração).

Chamada sem token nunca conta zero: usa a estimativa por caracteres. E, se nem
isso existir, **não conta** (melhor medir a menos do que barrar por engano).
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

CARACTERES_POR_TOKEN = 4.0


def _n(valor: Any) -> float:
    try:
        n = float(valor)
    except (TypeError, ValueError):
        return 0.0
    return n if n == n and n > 0 else 0.0


def uu_da_chamada(chamada: dict[str, Any], pesos: dict[str, float], *, caracteres: int = 0) -> float:
    """UU de uma chamada do registro de uso. ``prompt_tokens`` já inclui o cache lido."""
    prompt = _n(chamada.get("prompt_tokens"))
    saida = _n(chamada.get("completion_tokens"))
    cache = min(_n(chamada.get("cache_read_input_tokens")), prompt)
    if prompt == 0 and saida == 0:
        total = _n(chamada.get("total_tokens"))
        if total:
            prompt = total  # só o total: trata tudo como entrada (pesa menos que saída)
        elif caracteres > 0:
            prompt = caracteres / CARACTERES_POR_TOKEN
        else:
            return 0.0
    return (prompt - cache) * pesos["entrada"] + cache * pesos["cache"] + saida * pesos["saida"]


def uu_total(
    chamadas: Iterable[tuple[float, dict[str, Any]]],
    pesos: dict[str, float],
    *,
    a_partir_de: float,
    ate: float | None = None,
) -> float:
    """Soma as UU das chamadas ``(instante, chamada)`` no intervalo ``[a_partir_de, ate)``."""
    soma = 0.0
    for instante, chamada in chamadas:
        if instante >= a_partir_de and (ate is None or instante < ate):
            soma += uu_da_chamada(chamada, pesos)
    return soma

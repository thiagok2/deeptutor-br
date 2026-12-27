"""A seleção do professor: no máximo uma turma e, dentro dela, uma estação (R4.1, R4.3) ou só o componente
(turma sem estação, spec 20261227-1700 D3)."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any
import uuid

_COMPONENTE = re.compile(r"^[A-Za-z]{1,16}$")
_FAIXA = re.compile(r"^[0-9]{1,2}$")


@dataclass(frozen=True)
class Selecao:
    turma_id: str | None = None
    componente: str | None = None
    faixa: str | None = None

    @property
    def tem_turma(self) -> bool:
        return self.turma_id is not None

    @property
    def tem_estacao(self) -> bool:
        return self.turma_id is not None and self.componente is not None and self.faixa is not None

    @classmethod
    def de_dict(cls, bruto: Any) -> "Selecao":
        """Lê o que o navegador mandou. Qualquer valor inválido vira "sem seleção"; nunca levanta erro."""
        if not isinstance(bruto, dict):
            return cls()
        turma = _uuid(bruto.get("turma_id"))
        if turma is None:
            return cls()  # estação sem turma é descartada
        componente = bruto.get("componente")
        faixa = bruto.get("faixa")
        faixa = None if faixa is None else str(faixa)
        comp_ok = isinstance(componente, str) and bool(_COMPONENTE.match(componente))
        if comp_ok and faixa and _FAIXA.match(faixa):
            return cls(turma, componente.upper(), faixa)
        if comp_ok and faixa is None:
            # Turma sem estação (anos leves e de conteúdo): só o componente (spec 20261227-1700, D3).
            return cls(turma, componente.upper())
        return cls(turma)


def _uuid(valor: Any) -> str | None:
    try:
        return str(uuid.UUID(str(valor))) if valor else None
    except (ValueError, AttributeError, TypeError):
        return None

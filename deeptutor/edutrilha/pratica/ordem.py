"""A próxima questão do aluno (spec 20261227-0037, D5). Função pura: nada de banco, nada de relógio.

Pontuação (maior primeiro):
- revisão vencida: antes de tudo (+100), as erradas na frente (+10);
- ainda não feita +4; feita e errada +1; feita e certa 0;
- nível dentro da estação atual +3;
- descritor fraco do aluno na avaliação +2.
Desempate estável por ``hash(estudante, questão)``: cada aluno tem a sua ordem, que não muda de uma visita para outra.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
import hashlib


@dataclass(frozen=True)
class Historico:
    feita: bool = False
    ultima_certa: bool = False


def _desempate(estudante_id: str, questao_id: str) -> int:
    return int.from_bytes(hashlib.sha256(f"{estudante_id}:{questao_id}".encode()).digest()[:8], "big")


def pontos(
    questao_id: str,
    nivel: int | None,
    descritor: str,
    historico: Historico,
    *,
    vencida: bool = False,
    niveis_da_estacao: frozenset[int] = frozenset(),
    fracos: frozenset[str] = frozenset(),
) -> int:
    total = 0
    if vencida:
        total += 100 + (10 if not historico.ultima_certa else 0)
    if not historico.feita:
        total += 4
    elif not historico.ultima_certa:
        total += 1
    if nivel is not None and nivel in niveis_da_estacao:
        total += 3
    if descritor in fracos:
        total += 2
    return total


def ordenar(
    estudante_id: str,
    candidatas: Iterable[tuple[str, int | None, str]],
    historicos: Mapping[str, Historico],
    *,
    vencidas: frozenset[str] = frozenset(),
    niveis_da_estacao: frozenset[int] = frozenset(),
    fracos: frozenset[str] = frozenset(),
) -> list[str]:
    """Ids das candidatas ``(id, nível, descritor)`` na ordem em que o aluno deve vê-las."""
    vazio = Historico()
    return [
        qid
        for _, _, qid in sorted(
            (
                -pontos(
                    qid,
                    nivel,
                    descritor,
                    historicos.get(qid, vazio),
                    vencida=qid in vencidas,
                    niveis_da_estacao=niveis_da_estacao,
                    fracos=fracos,
                ),
                _desempate(estudante_id, qid),
                qid,
            )
            for qid, nivel, descritor in candidatas
        )
    ]

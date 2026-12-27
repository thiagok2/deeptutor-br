"""Quiz gamificado (spec 20261227-1343, D2–D4): pontos, sequência, questão difícil, posição e conquistas.

Só funções puras: quem lê e grava é ``repositorio.gravar_tentativa(..., jogo=True)`` e ``quizzes``. Sem IA. Os números
ficam aqui em cima e podem ser ajustados sem DDL (os pontos já gravados não mudam: D1).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any

BASE = 100  # pontos por acerto
BONUS_SEQUENCIA = 20  # por acerto seguido, a partir do 2º
TETO_SEQUENCIA = 100
BONUS_DIFICIL = 50
LIMITE_DIFICIL = 40  # acerto (%) abaixo do qual a questão é difícil
MINIMO_TURMA = 5  # respostas dos colegas neste quiz para valer o acerto da turma
MINIMO_HISTORICO = 20  # respostas "primeira" no banco todo para valer o histórico
FAIXAS = (10, 25, 50)  # "entre os N% com mais pontos"

CONQUISTAS = ("terminou", "sequencia_3", "sequencia_5", "dificil", "sem_erro", "virada")


@dataclass(frozen=True)
class Lance:
    """O que a resposta rendeu no jogo (devolvido por ``gravar_tentativa`` com ``jogo=True``)."""

    primeira: bool
    pontos: int
    sequencia: int
    total: int
    dificil: dict[str, Any] | None


def sequencia(anteriores: list[bool], acertou: bool) -> int:
    """Acertos seguidos contando esta resposta (0 se errou)."""
    if not acertou:
        return 0
    seguidos = 0
    for a in reversed(anteriores):
        if not a:
            break
        seguidos += 1
    return seguidos + 1


def pontos(acertou: bool, seq: int, dificil: bool) -> int:
    if not acertou:
        return 0
    return BASE + min(BONUS_SEQUENCIA * max(seq - 1, 0), TETO_SEQUENCIA) + (BONUS_DIFICIL if dificil else 0)


def _pct(certas: int, feitas: int) -> int:
    return round(100 * certas / feitas) if feitas else 0


def e_dificil(turma: tuple[int, int], historico: tuple[int, int] | None = None) -> dict[str, Any] | None:
    """``{acerto, fonte}`` se a questão é difícil agora, senão ``None``.

    ``turma``: (certas, feitas) dos colegas nesta questão, neste quiz. Com respostas suficientes, só ela decide.
    ``historico``: (certas, feitas) das tentativas "primeira" no banco todo, usado quando a turma ainda respondeu pouco.
    """
    certas, feitas = turma
    if feitas >= MINIMO_TURMA:
        acerto = _pct(certas, feitas)
        return {"acerto": acerto, "fonte": "turma"} if acerto < LIMITE_DIFICIL else None
    if historico and historico[1] >= MINIMO_HISTORICO:
        acerto = _pct(*historico)
        return {"acerto": acerto, "fonte": "historico"} if acerto < LIMITE_DIFICIL else None
    return None


def total(linhas: list[dict[str, Any]]) -> int:
    """Soma dos pontos; resposta sem pontos gravados (antes da DDL) vale ``BASE`` se acertou."""
    return sum(int(r["pontos"]) if r.get("pontos") is not None else (BASE if r["acertou"] else 0) for r in linhas)


def maior_sequencia(acertos: list[bool]) -> int:
    maior = atual = 0
    for a in acertos:
        atual = atual + 1 if a else 0
        maior = max(maior, atual)
    return maior


def sequencia_atual(acertos: list[bool]) -> int:
    return sequencia(acertos[:-1], acertos[-1]) if acertos else 0


def _virada(acertos: list[bool]) -> bool:
    """Errou duas seguidas e depois acertou três seguidas."""
    return any(
        not acertos[i] and not acertos[i + 1] and all(acertos[i + 2 : i + 5]) for i in range(len(acertos) - 4)
    )


def conquistas(respostas: list[dict[str, Any]], total_de_questoes: int) -> list[str]:
    """As conquistas do aluno no quiz, na ordem de ``CONQUISTAS``. ``respostas`` em ordem, com ``acertou`` e
    ``dificil``."""
    acertos = [bool(r["acertou"]) for r in respostas]
    terminou = total_de_questoes > 0 and len(acertos) >= total_de_questoes
    maior = maior_sequencia(acertos)
    tem = {
        "terminou": terminou,
        "sequencia_3": maior >= 3,
        "sequencia_5": maior >= 5,
        "dificil": any(r["acertou"] and r.get("dificil") for r in respostas),
        "sem_erro": terminou and all(acertos),
        "virada": _virada(acertos),
    }
    return [c for c in CONQUISTAS if tem[c]]


def faixa(meus: int, turma: list[int]) -> int | None:
    """Em que fatia de cima o aluno está (10, 25 ou 50%), ou ``None``. ``turma`` inclui o próprio aluno."""
    if len(turma) < 2:
        return None
    acima = sum(1 for p in turma if p > meus)
    lugar = 100 * (acima + 1) / len(turma)
    return next((f for f in FAIXAS if lugar <= f), None)


def falta_para_subir(meus: int, turma: list[int]) -> int:
    """Acertos (a ``BASE`` pontos) que faltam para passar a próxima pontuação acima; 0 no topo."""
    acima = [p for p in turma if p > meus]
    if not acima:
        return 0
    return max(1, math.ceil((min(acima) - meus + 1) / BASE))


def posicao(meus: int, acertos: list[bool], turma: list[int]) -> dict[str, Any]:
    """A posição do aluno (D3): ``turma`` só com números, já com os pontos do aluno."""
    return {
        "pontos": meus,
        "sequencia": sequencia_atual(acertos),
        "maior_sequencia": maior_sequencia(acertos),
        "jogaram": len(turma),
        "faixa": faixa(meus, turma),
        "acima_de": sum(1 for p in turma if p < meus),
        "falta_para_subir": falta_para_subir(meus, turma),
        "turma": sorted(turma),
    }

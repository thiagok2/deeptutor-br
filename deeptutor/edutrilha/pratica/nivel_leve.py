"""Nível do aluno nos anos leves (spec 20261227-1700, D5). Função pura, testável sem banco.

O EduTrilha não tem diagnóstico do 3º, 4º, 6º, 7º e 8º ano: o nível sai das últimas respostas do aluno no Tutor
(Prática e quiz), por componente. É calculado na leitura e nunca gravado.

- últimas ``JANELA`` (20) respostas no componente;
- com menos de ``MINIMO`` (10) respostas: ``None`` ("sem nível", o material vale para a turma toda);
- acerto abaixo de 50%: "apoio"; de 50% a 75%: "caminho"; acima de 75%: "avancando".
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Literal

Nivel = Literal["apoio", "caminho", "avancando"]

JANELA = 20
MINIMO = 10
NIVEIS: tuple[Nivel, ...] = ("apoio", "caminho", "avancando")
NOMES_DOS_NIVEIS: dict[str, str] = {
    "apoio": "Precisa de apoio",
    "caminho": "No caminho",
    "avancando": "Avançando",
}
# As questões dos anos leves gravam o nível como 1, 2 e 3 em ``tutor.questoes``.
NUMERO_DO_NIVEL: dict[str, int] = {"apoio": 1, "caminho": 2, "avancando": 3}


def nivel_do_aluno(acertos: Sequence[bool]) -> Nivel | None:
    """``acertos``: as respostas do aluno no componente, da mais recente para a mais antiga."""
    ultimas = list(acertos)[:JANELA]
    if len(ultimas) < MINIMO:
        return None
    taxa = sum(1 for a in ultimas if a) / len(ultimas)
    if taxa < 0.5:
        return "apoio"
    if taxa <= 0.75:
        return "caminho"
    return "avancando"


def niveis_da_questao(nivel: Nivel | None) -> frozenset[int]:
    """Os níveis de questão que sobem na ordem do aluno; sem nível, nenhum (as três valem igual)."""
    return frozenset({NUMERO_DO_NIVEL[nivel]}) if nivel else frozenset()


def contagem(por_aluno: Iterable[Sequence[bool]]) -> dict[str, int]:
    """Quantos alunos há em cada nível (e "sem_nivel"), para a página da turma. Sem nomes."""
    total = {n: 0 for n in NIVEIS} | {"sem_nivel": 0}
    for acertos in por_aluno:
        total[nivel_do_aluno(acertos) or "sem_nivel"] += 1
    return total

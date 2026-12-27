"""Ranking do quiz com modo jogo (specs/20261227-1532-ajustes-do-acompanhamento, D10).

O professor vê a lista completa, com nome. O aluno vê, só quando o professor libera e o quiz já fechou, os 5 primeiros
com o nome curto ("Ana S.") e o próprio lugar. Nada de id ou código de colega sai para o aluno.
Empate de pontos: mais acertos, depois o nome.
"""

from __future__ import annotations

import threading
import time
from typing import Any

from deeptutor.edutrilha.pratica import jogo, painel, quizzes, repositorio

TOP_DO_ALUNO = 5
CACHE = 30.0  # segundos: com o quiz fechado, o ranking não muda, e a turma inteira abre o resultado junta

_PARTICULAS = {"da", "das", "de", "do", "dos", "e", "d'"}
_guardados: dict[str, tuple[float, list[dict[str, Any]]]] = {}
_trava = threading.Lock()


def nome_curto(nome: str) -> str:
    """Primeiro nome mais a inicial do último sobrenome: "ANA MARIA DA SILVA" → "Ana S."."""
    partes = [p for p in (nome or "").split() if p]
    if not partes:
        return "Aluno"
    primeiro = partes[0][:1].upper() + partes[0][1:].lower()
    sobrenomes = [p for p in partes[1:] if p.lower() not in _PARTICULAS]
    return f"{primeiro} {sobrenomes[-1][:1].upper()}." if sobrenomes else primeiro


def classificar(respostas: list[dict[str, Any]], nomes: dict[str, str]) -> list[dict[str, Any]]:
    """Quem jogou (e está na turma), em ordem: pontos, acertos, nome. ``respostas`` vem em ordem de criação."""
    em_ordem: dict[str, list[dict[str, Any]]] = {}
    for r in respostas:
        if r["estudante_id"] in nomes:
            em_ordem.setdefault(r["estudante_id"], []).append(r)
    lista = [
        {
            "estudante_id": e,
            "nome": nomes[e],
            "pontos": jogo.total(dele),
            "certas": sum(1 for r in dele if r["acertou"]),
            "respondidas": len({r["questao_id"] for r in dele}),
            "maior_sequencia": jogo.maior_sequencia([bool(r["acertou"]) for r in dele]),
        }
        for e, dele in em_ordem.items()
    ]
    lista.sort(key=lambda a: (-a["pontos"], -a["certas"], a["nome"].casefold()))
    for lugar, a in enumerate(lista, start=1):
        a["lugar"] = lugar
    return lista


def do_quiz(quiz: quizzes.Quiz, *, cache: bool = False) -> list[dict[str, Any]]:
    agora = time.monotonic()
    if cache:
        with _trava:
            guardado = _guardados.get(quiz.id)
            if guardado and agora - guardado[0] < CACHE:
                return guardado[1]
    nomes = {a.estudante_id: a.nome for a in repositorio.alunos_da_turma(quiz.turma_id)}
    lista = classificar(painel.respostas_do_quiz(quiz.id), nomes)
    with _trava:
        _guardados[quiz.id] = (agora, lista)
    return lista


def esquecer() -> None:
    with _trava:
        _guardados.clear()


def para_o_aluno(lista: list[dict[str, Any]], estudante_id: str) -> dict[str, Any]:
    """O que o aluno vê: top 5 com o nome curto, o próprio lugar e quantos jogaram. Sem id, sem código."""
    meu = next((a["lugar"] for a in lista if a["estudante_id"] == estudante_id), None)
    return {
        "primeiros": [
            {"lugar": a["lugar"], "nome_curto": nome_curto(a["nome"]), "pontos": a["pontos"]}
            for a in lista[:TOP_DO_ALUNO]
        ],
        "meu_lugar": meu,
        "jogaram": len(lista),
    }


def mostra_ao_aluno(quiz: quizzes.Quiz) -> bool:
    """As três condições da R7: modo jogo, o professor liberou e o quiz já fechou."""
    return quiz.modo_jogo and quiz.ranking_para_alunos and quiz.estado() == "encerrado"

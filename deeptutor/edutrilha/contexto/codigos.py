"""Identificador de aluno no que vai ao modelo (R6.5, P9).

``ALUNO_`` + 10 caracteres de um hash do id do aluno (``ALUNO_7F3A9C21B4``): o mesmo aluno tem sempre o mesmo
identificador, em qualquer turma, estação, turno ou conversa, então o nome pode ser posto no lugar dele na
tela sem saber de que estação a mensagem falava. Não é o UUID inteiro (curto, barato, difícil de o modelo
errar) e não revela o desempenho, e o hash vale para qualquer tipo de id (inclusive os ordenados por tempo). A conferência de quem pode ver o nome é do servidor (``turma.py``).
"""

from __future__ import annotations

from collections.abc import Iterable
import hashlib
import re

PREFIXO = "ALUNO_"
TAMANHO = 10
PADRAO = re.compile(rf"{PREFIXO}[0-9A-F]{{{TAMANHO}}}")


def codigo_do_aluno(estudante_id: str) -> str:
    resumo = hashlib.sha256(str(estudante_id).strip().lower().encode("utf-8")).hexdigest()
    return f"{PREFIXO}{resumo[:TAMANHO].upper()}"


def atribuir(estudante_ids: Iterable[str]) -> dict[str, str]:
    """``{estudante_id: identificador}``. Estável por aluno, não depende do grupo."""
    return {str(i): codigo_do_aluno(i) for i in dict.fromkeys(str(i) for i in estudante_ids)}


def achar_codigos(texto: str) -> list[str]:
    return list(dict.fromkeys(PADRAO.findall(texto or "")))

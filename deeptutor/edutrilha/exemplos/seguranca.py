"""Filtros que barram o pacote antes de ele chegar a uma conta (spec 20270101-0050, D2).

Nada de CPF, de saldo do PDDE (o saldo em conta do caixa escolar nunca aparece), de nome de pessoa da lista de
bloqueio nem de dado de aluno. Nome de escola não é nome de pessoa: fica.
"""

from __future__ import annotations

import re

from deeptutor.edutrilha.fontes.pagina import CPF

_SALDO = re.compile(r"\bsaldos?\b", re.IGNORECASE)
_PDDE = re.compile(r"\bPDDE\b", re.IGNORECASE)
_NOME = r"[A-ZÁÂÃÉÊÍÓÔÕÚÇ][a-záâãéêíóôõúç]+"
_ALUNO = re.compile(rf"\b(?:alun[oa]|estudante|criança)\s+{_NOME}\s+{_NOME}")
_DADO_DE_ALUNO = re.compile(r"\bdata de nascimento\b|\bnome da mãe\b|\bNIS\b", re.IGNORECASE)


def problemas(texto: str, *, nomes_bloqueados: tuple[str, ...] = ()) -> list[str]:
    """O que o filtro pegou no texto, uma linha por achado (vazio quando passa)."""
    achados: list[str] = []
    for numero, linha in enumerate(texto.splitlines(), start=1):
        if CPF.search(linha):
            achados.append(f"linha {numero}: padrão de CPF")
        if _SALDO.search(linha) and _PDDE.search(linha):
            achados.append(f"linha {numero}: saldo junto de PDDE")
        if _ALUNO.search(linha) or _DADO_DE_ALUNO.search(linha):
            achados.append(f"linha {numero}: possível dado de aluno")
        baixa = linha.lower()
        for nome in nomes_bloqueados:
            if nome and nome.lower() in baixa:
                achados.append(f"linha {numero}: nome da lista de bloqueio")
    return achados


class PacoteInseguro(Exception):
    """Algum arquivo do pacote não passou nos filtros."""

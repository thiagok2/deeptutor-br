"""Prepara um .md do gestor para a busca do DeepTutor: cada pedaço passa a se explicar sozinho.

Por que existe: o DeepTutor corta o arquivo em trechos de ~512 tokens. Sem isto, o trecho do meio de uma tabela ou de uma
escola chega ao modelo sem o nome da escola, da rede ou da seção, e a nota de uma escola é lida como a nota da rede
(visto na rodada 1 das perguntas-teste, 21/12/2026). O original em conhecimento/gestor/ não muda; só a cópia publicada.
Cada pedaço começa com [arquivo › título › seção] e a tabela cortada repete o cabeçalho. Três quebras de linha separam os
pedaços: é o separador de parágrafo que o cortador do DeepTutor respeita antes de qualquer outro.
"""
from __future__ import annotations

import re

import tiktoken

LIMITE = 400  # tokens por pedaço, com folga para os 512 do DeepTutor (que ainda desconta o caminho do arquivo)
_ENC = tiktoken.get_encoding("cl100k_base")


def _tk(s: str) -> int:
    return len(_ENC.encode(s))


def _partir_linha(ln: str, limite: int) -> list[str]:
    """Parágrafo maior que o limite: parte no fim de frase. Linha de tabela nunca é partida."""
    if _tk(ln) <= limite or ln.startswith("|"):
        return [ln]
    partes, atual = [], ""
    for frase in re.split(r"(?<=[.;]) (?=\S)", ln):
        if atual and _tk(atual + " " + frase) > limite:
            partes.append(atual)
            atual = frase
        else:
            atual = f"{atual} {frase}".strip()
    return partes + [atual]


def _pedacos(corpo: list[str], limite: int) -> list[str]:
    """Junta linhas até o limite; se a quebra cai dentro de uma tabela, repete o cabeçalho dela."""
    saida: list[str] = []
    atual: list[str] = []
    cab: list[str] = []
    linhas = [p for ln in corpo for p in _partir_linha(ln, limite)]
    for i, ln in enumerate(linhas):
        if ln.startswith("|"):
            if i + 1 < len(linhas) and re.match(r"^\|[\s:|-]+\|$", linhas[i + 1]):
                cab = [ln, linhas[i + 1]]
        else:
            cab = []
        if atual and _tk("\n".join([*atual, ln])) > limite:
            # não deixar o cabeçalho sozinho no fim de um pedaço
            if cab and atual[-len(cab):] == cab[: len(cab)] and len(atual) > len(cab):
                atual = atual[: -len(cab)]
            elif cab and atual[-1] == cab[0]:
                atual = atual[:-1]
            saida.append("\n".join(atual).strip())
            atual = [*cab] if cab and ln not in cab else ([cab[0]] if cab and ln == cab[1] else [])
        atual.append(ln)
    saida.append("\n".join(atual).strip())
    return [s for s in saida if s]


def preparar(texto: str, nome: str) -> str:
    titulos: dict[int, str] = {}
    blocos: list[tuple[str, list[str]]] = []
    corpo: list[str] = []

    def trilha() -> str:
        return " › ".join([nome, *(titulos[n] for n in sorted(titulos))])

    for ln in re.sub(r"\n{3,}", "\n\n", texto).split("\n"):
        m = re.match(r"^(#{1,4}) (.+)", ln)
        if m:
            if any(c.strip() for c in corpo):
                blocos.append((trilha(), corpo))
            n = len(m[1])
            titulos = {k: v for k, v in titulos.items() if k < n} | {n: m[2].strip()}
            corpo = []
        else:
            corpo.append(ln)
    if any(c.strip() for c in corpo):
        blocos.append((trilha(), corpo))
    saida = []
    for t, c in blocos:
        saida += [f"[{t}]\n{p}" for p in _pedacos(c, max(150, LIMITE - _tk(t)))]
    return "\n\n\n".join(saida) + "\n"

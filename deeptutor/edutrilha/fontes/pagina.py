"""A página de um arquivo da base, sem leitura crítica (specs/20261226-2359-fonte-em-todas-as-respostas, D3).

Mesmo formato das páginas do piloto (``web/features/edutrilha/fontes/geradas/*.json``), montado na hora a partir do
``.md`` que o modelo leu. Sem anotação: só o que vale para todo arquivo:
- o título, a apresentação (primeiro parágrafo) e o "Como ler" ficam separados;
- a palavra "Uso:" do começo da apresentação sai (é para o modelo), o texto fica;
- linhas "Contexto: ..." dentro das seções saem (repetem o contexto para a busca);
- texto com CPF não vira página.

As bases do gestor são publicadas "fatiadas" para a busca: cada pedaço começa com ``[arquivo › título › seção › …]``
e uma linha "Contexto: …". ``desfatiar`` devolve o formato de ``.md`` comum (``#``, ``##``, ``###``) antes de montar.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import re
from typing import Any

CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|(?<![\d.,])\d{11}(?![\d.,])")
_SO_PARA_O_MODELO_NAS_SECOES = ("Contexto: ",)


_TRILHA = re.compile(r"^\[([^\]]+\.md) › (.+)\]\s*$")


def desfatiar(texto: str) -> str:
    """Arquivo fatiado → ``.md`` comum: a trilha vira títulos (só quando muda) e a linha "Contexto:" de cada pedaço sai."""
    linhas = texto.split("\n")
    if not linhas or not _TRILHA.match(linhas[0]):
        return texto
    saida: list[str] = []
    anterior: list[str] = []
    pular_contexto = False
    for linha in linhas:
        m = _TRILHA.match(linha)
        if m:
            partes = [p.strip() for p in m.group(2).split(" › ")]
            comum = 0
            while comum < min(len(partes), len(anterior)) and partes[comum] == anterior[comum]:
                comum += 1
            for nivel in range(comum, len(partes)):
                saida += ["", "#" * min(nivel + 1, 6) + " " + partes[nivel], ""]
            anterior = partes
            pular_contexto = True
            continue
        if pular_contexto and linha.startswith("Contexto: "):
            pular_contexto = False
            continue
        if linha.strip():
            pular_contexto = False
        saida.append(linha)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(saida)).strip() + "\n"


class ErroDaPagina(Exception):
    """O arquivo não pode virar página (ex.: dado de pessoa)."""


def _secoes(linhas: list[str]) -> list[tuple[str | None, list[str]]]:
    blocos: list[tuple[str | None, list[str]]] = [(None, [])]
    for linha in linhas:
        if linha.startswith("## "):
            blocos.append((linha[3:].strip(), [linha]))
        else:
            blocos[-1][1].append(linha)
    return blocos


def montar(texto: str, arquivo: str, atualizado_em: str | None = None) -> dict[str, Any]:
    texto = desfatiar(texto)
    if CPF.search(texto):
        raise ErroDaPagina("texto com CPF")
    linhas = texto.split("\n")
    titulo = ""
    if linhas and linhas[0].startswith("# "):
        titulo = linhas[0][2:].strip()
        linhas = linhas[1:]
    blocos = _secoes(linhas)
    cabeca = "\n".join(blocos[0][1]).strip()
    apresentacao = cabeca.split("\n\n")[0].strip() if cabeca else ""
    sobra = cabeca[len(apresentacao) :].strip()
    apresentacao = re.sub(r"^Uso:\s*", "", apresentacao)
    origem, resto = "", []
    for t, bloco in blocos[1:]:
        corpo_do_bloco = [l for l in bloco if not l.startswith(_SO_PARA_O_MODELO_NAS_SECOES)]
        if t and t.lower() == "como ler" and not origem:
            origem = "\n".join(corpo_do_bloco[1:]).strip()
        else:
            resto.append("\n".join(corpo_do_bloco))
    corpo = "\n".join(([sobra, ""] if sobra else []) + resto).strip()
    return {
        "arquivo": arquivo,
        "titulo": titulo or arquivo.removesuffix(".md"),
        "titulo_original": titulo,
        "apresentacao": apresentacao,
        "origem": origem,
        "corpo": corpo,
        "observatorio": None,
        "atualizado_em": atualizado_em,
        "situacao": "sem revisão",
    }


def pagina_do_arquivo(caminho: Path) -> dict[str, Any]:
    quando = datetime.fromtimestamp(caminho.stat().st_mtime, tz=timezone.utc).date().isoformat()
    return montar(caminho.read_text(encoding="utf-8"), caminho.name, quando)

"""Caderno do banco nos anos leves: habilidades, nível e cotas (spec 20261228-2203, D2 e D3). Funções puras.

Nos anos leves (3º, 4º, 6º, 7º e 8º), a questão grava a habilidade BNCC em ``descritor_codigo`` (ex.: EF07MA13, EF35LP03)
e o nível como 1 (Precisa de apoio), 2 (No caminho) ou 3 (Avançando).
"""

from __future__ import annotations

import re
from typing import Any

from deeptutor.edutrilha.pratica.nivel_leve import NOMES_DOS_NIVEIS, NUMERO_DO_NIVEL, Nivel

MAXIMO_DE_HABILIDADES = 5
_CODIGO = re.compile(r"\bEF\d{2}(MA|LP)\d{2}\b", re.I)
_AREA = {"MT": "MA", "LP": "LP"}  # componente do Tutor → área do código BNCC

NOME_DO_NUMERO: dict[int, str] = {n: NOMES_DOS_NIVEIS[k] for k, n in NUMERO_DO_NIVEL.items()}

# A ordem importa: "no caminho" antes de "apoio" não colide, mas "mais difíceis" precisa vencer "dificuldade".
_PEDIDOS_DE_NIVEL: tuple[tuple[Nivel, re.Pattern[str]], ...] = (
    ("avancando", re.compile(r"avan[çc]ad|avan[çc]ando|mais dif[íi]ce|desafi|\bdif[íi]ceis\b", re.I)),
    ("caminho", re.compile(r"no caminho|intermedi[áa]ri|n[íi]vel m[ée]dio", re.I)),
    ("apoio", re.compile(r"precisa(m)? de apoio|\bapoio\b|dificuldade|mais f[áa]ce|\bf[áa]ceis\b|b[áa]sic", re.I)),
)


def _codigos(texto: str, componente: str) -> list[str]:
    vistos: list[str] = []
    for m in _CODIGO.finditer(texto or ""):
        codigo = m.group(0).upper()
        if m.group(1).upper() == _AREA.get(componente.upper()) and codigo not in vistos:
            vistos.append(codigo)
    return vistos[:MAXIMO_DE_HABILIDADES]


def habilidades_da_mensagem(mensagem: str, componente: str) -> list[str]:
    """Códigos BNCC do componente citados na mensagem, na ordem, sem repetir; no máximo 5."""
    return _codigos(mensagem, componente)


def habilidades_da_quinzena(quinzena: dict[str, Any] | None, componente: str) -> list[str]:
    """Os códigos do campo ``habilidade`` da quinzena (o principal e os de "Junto: ...")."""
    if not quinzena:
        return []
    return _codigos(str(quinzena.get("habilidade") or ""), componente)


def nivel_da_mensagem(mensagem: str) -> Nivel | None:
    """O nível pedido pelo professor, ou ``None`` quando a mensagem não fala de nível."""
    for nivel, padrao in _PEDIDOS_DE_NIVEL:
        if padrao.search(mensagem or ""):
            return nivel
    return None


def cotas(quantidade: int, nivel: Nivel | None = None) -> dict[int, int]:
    """Quantas questões de cada nível (1, 2, 3). Sem nível: a divisão 3/3/2 da meta; com nível: todas nele."""
    quantidade = max(0, int(quantidade))
    if nivel is not None:
        return {NUMERO_DO_NIVEL[nivel]: quantidade}
    # Maior resto sobre 3/8, 3/8 e 2/8: soma sempre bate, e com 3 ou mais questões os três níveis aparecem.
    alvo = {1: 3 * quantidade / 8, 2: 3 * quantidade / 8, 3: 2 * quantidade / 8}
    saida = {n: int(v) for n, v in alvo.items()}
    sobra = quantidade - sum(saida.values())
    for n in sorted(alvo, key=lambda n: (-(alvo[n] - saida[n]), n))[:sobra]:
        saida[n] += 1
    return saida

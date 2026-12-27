"""Os anos escolares que têm prática (specs/20261227-1608-pratica-em-abas-e-calendario, D1).

A decisão fica num ponto só, no servidor; a tela pergunta e nunca testa o ano por conta própria. Hoje o banco de
questões é só de 9º ano. Antes de pôr outro ano aqui, o sorteio do quiz, a próxima questão e os descritores têm de
filtrar pelo ano da turma (fica para outra spec).
"""

from __future__ import annotations

import re

ANOS_COM_PRATICA: tuple[str, ...] = ("9",)


def numero_do_ano(ano_escolar: str | None) -> str | None:
    """ "9º ano" / "9º Ano A" / "9" → "9"; sem número no começo → None."""
    achado = re.match(r"\s*(\d{1,2})", str(ano_escolar or ""))
    return achado.group(1) if achado else None


def ano_tem_pratica(ano_escolar: str | None) -> bool:
    return numero_do_ano(ano_escolar) in ANOS_COM_PRATICA

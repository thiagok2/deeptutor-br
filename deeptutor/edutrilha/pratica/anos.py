"""Os anos escolares: o tipo de cada um e os que têm prática.

Specs 20261227-1608 (D1) e 20261227-1700-especialistas-por-ano (D1). A decisão fica num ponto só, no servidor; a tela
pergunta e nunca testa o ano por conta própria.

- ``prova``: ano do Saeb (5º e 9º), com especialista completo e estações do EduTrilha;
- ``leve``: anos sem avaliação externa (3º, 4º, 6º, 7º, 8º), com parceiro leve e 3 níveis calculados pelo Tutor;
- ``conteudo``: 1º e 2º ano, só conteúdo ao professor (sem divisão da turma, sem questões, sem prática).

Um ano só entra em ``ANOS_COM_PRATICA`` quando o banco de questões dele estiver carregado (abertura por etapa).
"""

from __future__ import annotations

import re
from typing import Literal

TipoDoAno = Literal["prova", "leve", "conteudo"]

TIPO_DO_ANO: dict[str, TipoDoAno] = {
    "1": "conteudo",
    "2": "conteudo",
    "3": "leve",
    "4": "leve",
    "5": "prova",
    "6": "leve",
    "7": "leve",
    "8": "leve",
    "9": "prova",
}

ANOS_COM_PRATICA: tuple[str, ...] = ("3", "4", "5", "6", "7", "8", "9")


def numero_do_ano(ano_escolar: str | None) -> str | None:
    """ "9º ano" / "9º Ano A" / "9" → "9"; sem número no começo → None."""
    achado = re.match(r"\s*(\d{1,2})", str(ano_escolar or ""))
    return achado.group(1) if achado else None


def tipo_do_ano(ano_escolar: str | None) -> TipoDoAno | None:
    """Tipo do ano do ensino fundamental; ``None`` fora do 1º–9º ou no ensino médio ("3ª série")."""
    texto = str(ano_escolar or "").lower()
    if "série" in texto or "serie" in texto:
        return None
    return TIPO_DO_ANO.get(numero_do_ano(ano_escolar) or "")


def ano_avaliado(ano_escolar: str | None, padrao: str = "9º ano") -> str:
    """O rótulo do ano como o banco grava (``tutor.questoes`` e descritores): "5º Ano B" → "5º ano"."""
    numero = numero_do_ano(ano_escolar)
    return f"{numero}º ano" if numero else padrao


def ano_tem_pratica(ano_escolar: str | None) -> bool:
    return numero_do_ano(ano_escolar) in ANOS_COM_PRATICA

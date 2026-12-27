"""Registro do uso do professor em ``tutor.uso_professor`` (spec 20261227-1700, R6 e D7).

Uma função só, que falha aberta: erro no registro nunca derruba a ação do professor. A conversa conta no máximo uma
vez por conta, turma e dia (P5): um conjunto em memória evita ir ao banco a cada mensagem, e o índice único garante
o mesmo entre processos.
"""

from __future__ import annotations

from datetime import date
import logging
import threading
from typing import Literal

logger = logging.getLogger(__name__)

Acao = Literal["conversa", "conteudo", "folha", "quiz", "pratica"]
ACOES: tuple[str, ...] = ("conversa", "conteudo", "folha", "quiz", "pratica")

_conversas: set[tuple[str, str, date]] = set()
_lock = threading.Lock()


def _ano_da_turma(turma_id: str | None) -> str:
    if not turma_id:
        return ""
    try:
        from deeptutor.edutrilha.pratica import repositorio

        return str((repositorio.turma(turma_id) or {}).get("ano_escolar") or "")
    except Exception:
        return ""


def registrar(
    acao: Acao,
    *,
    conta: str | None = None,
    professor_id: str | None = None,
    turma_id: str | None = None,
    ano_escolar: str | None = None,
    hoje: date | None = None,
) -> bool:
    """Grava uma ação; ``True`` se gravou (ou já constava a conversa do dia). Nunca levanta."""
    try:
        if acao not in ACOES:
            return False
        conta = (conta or (f"edu_{professor_id}" if professor_id else "")).strip()
        if not conta:
            return False
        dia = hoje or date.today()
        if acao == "conversa":
            chave = (conta, turma_id or "", dia)
            with _lock:
                if chave in _conversas:
                    return True
        from deeptutor.edutrilha.pratica import banco
        from deeptutor.edutrilha.pratica.anos import tipo_do_ano

        ano = ano_escolar if ano_escolar is not None else _ano_da_turma(turma_id)
        with banco.cursor() as cur:
            cur.execute(
                "insert into tutor.uso_professor (conta, professor_id, turma_id, ano_escolar, tipo_ano, acao, dia) "
                "values (%s, %s, %s, %s, %s, %s, %s) on conflict do nothing",
                (conta, professor_id or None, turma_id or None, ano or "", tipo_do_ano(ano), acao, dia),
            )
        if acao == "conversa":
            with _lock:
                if len(_conversas) > 50_000:  # memória limitada: esvazia de vez em quando (o índice segura)
                    _conversas.clear()
                _conversas.add(chave)
        return True
    except Exception:
        logger.warning("uso: não registrou %s", acao, exc_info=False)
        return False


def esquecer() -> None:
    """Só para testes."""
    with _lock:
        _conversas.clear()

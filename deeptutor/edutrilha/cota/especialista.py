"""Consumo do especialista na cota de quem perguntou.

O parceiro roda ancorado ao espaço do administrador, e o uso dele cai na base do administrador
(``session_id`` = ``partner:<parceiro>:<sessão>``). Sem isto, a cota do professor não veria o
gasto do especialista, que é a maior parte do uso. Aqui a consulta termina e as chamadas dessa
sessão, feitas desde o começo da consulta, são copiadas para a base do professor que perguntou.

Falha aberta: erro aqui nunca derruba a resposta. ``call_id`` é chave primária, então repetir não duplica.
"""

from __future__ import annotations

from contextlib import closing
import json
import logging
import sqlite3
import time

logger = logging.getLogger(__name__)


def atribuir_ao_professor(parceiro_id: str, sessao_do_parceiro: str, desde: float) -> int:
    """Copia para a base do professor as chamadas do parceiro nesta consulta. Devolve quantas."""
    try:
        if not parceiro_id or not sessao_do_parceiro:
            return 0
        from deeptutor.multi_user.context import get_current_user
        from deeptutor.multi_user.paths import get_admin_path_service
        from deeptutor.services.llm.usage_ledger import ledger_path, record_call

        if get_current_user().is_admin:
            return 0  # o administrador não tem cota; o uso já está na base dele
        origem = get_admin_path_service().get_user_root() / "usage.sqlite3"
        destino = ledger_path()
        if not origem.exists() or origem == destino:
            return 0
        sessao = f"partner:{parceiro_id}:{sessao_do_parceiro}"
        with closing(sqlite3.connect(f"{origem.as_uri()}?mode=ro", uri=True, timeout=5)) as conn:
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE name = 'llm_calls'").fetchone():
                return 0
            linhas = conn.execute(
                "SELECT started_at, turn_id, source, usage_json FROM llm_calls "
                "WHERE session_id = ? AND started_at >= ? AND started_at <= ?",
                (sessao, desde - 2.0, time.time() + 2.0),
            ).fetchall()
        for inicio, turno, fonte, bruto in linhas:
            record_call(
                destino,
                json.loads(bruto),
                started_at=inicio,
                session_id=sessao,
                turn_id=turno,
                source=fonte or "especialista",
            )
        return len(linhas)
    except Exception:
        logger.warning("cota: não consegui atribuir o uso do especialista ao professor", exc_info=True)
        return 0

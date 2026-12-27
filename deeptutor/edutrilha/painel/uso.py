"""O uso de uma conta numa janela: conversas, respostas e tokens (specs/20261226-2350-painel-do-gestor, D4).

Lê só arquivos da conta, em modo leitura:

- ``chat_history.db`` (``messages``): respostas = mensagens do Tutor; conversas = sessões com alguma mensagem na janela.
- ``usage.sqlite3`` (``llm_calls``): tokens = soma de ``total_tokens``. Inclui o gasto dos parceiros, que
  ``cota/especialista.py`` já copia para a conta de quem conversou.

Conta sem arquivo = zeros. Arquivo ilegível = ``None`` (quem soma marca o total como parcial).
"""

from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
import json
import logging
from pathlib import Path
import sqlite3

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Uso:
    conversas: int = 0
    respostas: int = 0
    tokens: int = 0

    @property
    def ativo(self) -> bool:
        return self.respostas > 0

    def __add__(self, outro: "Uso") -> "Uso":
        return Uso(self.conversas + outro.conversas, self.respostas + outro.respostas, self.tokens + outro.tokens)


def raiz_da_conta(conta_id: str) -> Path:
    from deeptutor.multi_user.paths import get_path_service_for_scope, scope_for_user

    return get_path_service_for_scope(scope_for_user(conta_id, is_admin=False)).get_user_root()


def _abrir(caminho: Path) -> sqlite3.Connection:
    return sqlite3.connect(f"{caminho.as_uri()}?mode=ro", uri=True, timeout=5)


def _tem_tabela(conn: sqlite3.Connection, nome: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (nome,)).fetchone() is not None


def _conversas_e_respostas(caminho: Path, desde: float) -> tuple[int, int]:
    if not caminho.exists():
        return 0, 0
    with closing(_abrir(caminho)) as conn:
        if not _tem_tabela(conn, "messages"):
            return 0, 0
        conversas, respostas = conn.execute(
            "SELECT count(DISTINCT session_id), coalesce(sum(role = 'assistant'), 0) FROM messages WHERE created_at >= ?",
            (desde,),
        ).fetchone()
        return int(conversas or 0), int(respostas or 0)


def _tokens(caminho: Path, desde: float) -> int:
    if not caminho.exists():
        return 0
    with closing(_abrir(caminho)) as conn:
        if not _tem_tabela(conn, "llm_calls"):
            return 0
        total = 0
        for (bruto,) in conn.execute("SELECT usage_json FROM llm_calls WHERE started_at >= ?", (desde,)):
            try:
                total += int(json.loads(bruto).get("total_tokens") or 0)
            except (ValueError, TypeError, AttributeError):
                continue
        return total


def uso_da_conta(conta_id: str, desde: float, *, raiz: Path | None = None) -> Uso | None:
    """Conversas, respostas e tokens da conta desde ``desde``; ``None`` se algum arquivo não pôde ser lido."""
    try:
        raiz = raiz or raiz_da_conta(conta_id)
        conversas, respostas = _conversas_e_respostas(raiz / "chat_history.db", desde)
        return Uso(conversas, respostas, _tokens(raiz / "usage.sqlite3", desde))
    except Exception:
        logger.warning("painel do gestor: uso de uma conta ilegível", exc_info=False)
        return None

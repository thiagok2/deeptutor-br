"""Rotas HTTP da conta guiada que gastam modelo fora do turno de chat.

``GASTAM``: passam pela cota (barradas quando o limite estoura).
``MEDIDAS``: gastam pouco ou automaticamente (dicas após a resposta); entram na medição,
mas nunca são barradas, para não quebrar a tela.
Todas as demais rotas da superfície ``chat`` são ``livres``. Rota nova do upstream fica livre
(deixar usar) e o teste ``test_edutrilha_cota_rotas`` só emite um aviso, nunca falha.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

GASTAM: frozenset[tuple[str, str]] = frozenset(
    {
        ("POST", "/api/notebooks/actions/add-record"),
        ("POST", "/api/notebooks/actions/add-record-with-summary"),
        ("POST", "/api/mastery-paths/topics/draft"),
        ("POST", "/api/mastery-paths/progress/{book_id}/generate-from-notebook"),
        ("POST", "/api/mastery-paths/progress/{book_id}/generate-from-reading"),
        ("POST", "/api/mastery-paths/progress/{book_id}/import-from-book"),
    }
)
MEDIDAS: frozenset[tuple[str, str]] = frozenset(
    {
        ("GET", "/api/sessions/{session_id}/ask-hint"),
        ("GET", "/api/mastery-paths/topics/{path_id}/ask-hint"),
    }
)


def verificar_rota(metodo: str, caminho: str | None) -> None:
    """Chamado por ``require_learning_surface``. Só levanta ``PermissionError`` por limite estourado."""
    try:
        if (str(metodo).upper(), caminho or "") not in GASTAM:
            return
        from deeptutor.edutrilha.cota.verificacao import verificar_turno
        from deeptutor.multi_user.learning_access import current_learning_policy

        verificar_turno(current_learning_policy(), {})
    except PermissionError:
        raise
    except Exception:
        logger.warning("cota: erro ao verificar a rota %s; deixando passar", caminho, exc_info=True)

"""Superfícies do fork para rotas do upstream (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D3).

Chamada no começo de ``api/routers/auth._learning_surface_for_path`` (uma linha do fork). Devolve a superfície para a
conta da home guiada, ou ``None`` para o upstream seguir como está:

| Caminho                                                           | Superfície   | Quem tem                |
|-------------------------------------------------------------------|--------------|-------------------------|
| ``/api/mastery-paths…``, ``/api/dashboard/learning-library/mastery…`` | ``trilha``   | ninguém da conta guiada |
| ``/api/documents/actions/…`` (as rotas ``ia`` do Caderno)          | ``escrita_ia`` | gestor no modo gestor |

O upstream manda essas rotas para "chat" (Trilha) ou para o desvio dos cadernos (``superficie_dos_cadernos``), que o
professor tem. Falha fecha: sem saber a política, a rota pedida aqui fica com a superfície fechada.
"""

from __future__ import annotations

import logging

from deeptutor.edutrilha.ferramentas.inventario import CADERNO, caminhos_com_ia
from deeptutor.edutrilha.politica_docente import SUPERFICIE_ESCRITA_IA

logger = logging.getLogger(__name__)

SUPERFICIE_TRILHA = "trilha"  # nenhuma política do fork a tem
RAIZES_DA_TRILHA = ("/api/mastery-paths", "/api/dashboard/learning-library/mastery")
RAIZ_DAS_ACOES = "/api/documents/actions"
_IA_DO_CADERNO = caminhos_com_ia(CADERNO, "/api")


def _sob(caminho: str, raiz: str) -> bool:
    return caminho == raiz or caminho.startswith(f"{raiz}/")


def _superficie_pedida(caminho: str, metodo: str) -> str | None:
    if any(_sob(caminho, raiz) for raiz in RAIZES_DA_TRILHA):
        return SUPERFICIE_TRILHA
    # A raiz cobre ação nova do upstream ainda fora do inventário (o teste do inventário também acusa).
    if _sob(caminho, RAIZ_DAS_ACOES) or (metodo.upper(), caminho) in _IA_DO_CADERNO:
        return SUPERFICIE_ESCRITA_IA
    return None


def superficie_do_fork(caminho: str, metodo: str = "GET") -> str | None:
    """A superfície que o fork impõe à conta guiada; ``None`` deixa o upstream decidir."""
    normalizado = "/" + str(caminho or "").lstrip("/")
    superficie = _superficie_pedida(normalizado, metodo)
    if superficie is None:
        return None
    try:
        from deeptutor.multi_user.learning_access import current_learning_policy

        policy = current_learning_policy()
    except Exception:
        logger.warning("ferramentas: política ilegível; %s fica fechada", normalizado, exc_info=False)
        return superficie
    if policy is None or not policy.get("guiada"):
        return None  # administrador, conta local ou conta de aprendiz do upstream: o upstream decide
    return superficie

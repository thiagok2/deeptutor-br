"""O modo do gestor guardado no servidor, por conta (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D1).

Antes o modo ficava só no navegador e chegava ao servidor apenas dentro do turno do chat. As rotas da Leitura imersiva e
da Escrita com IA não o recebiam, então o servidor não tinha como limitar o gestor no modo professor. Agora a tela grava o
modo aqui (``POST /api/edutrilha/modo``) e a política da conta o lê (``politica_docente.politica_da_conta``).

Leitura tolerante: sem arquivo, valor inválido ou erro → ``"gestor"`` (o padrão da tela). Duas abas em modos diferentes:
vale o último gravado. A escrita é atômica e nunca levanta para quem chama.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import tempfile

logger = logging.getLogger(__name__)

GESTOR = "gestor"
PROFESSOR = "professor"
NORMAS = "normas"
MODOS = frozenset({GESTOR, PROFESSOR, NORMAS})
PADRAO = GESTOR


def _raiz_da_conta(user_id: str, is_admin: bool) -> Path:
    from deeptutor.multi_user.paths import get_path_service_for_scope, scope_for_user

    return get_path_service_for_scope(scope_for_user(user_id, is_admin=is_admin)).get_user_root()


def _caminho(user_id: str, *, is_admin: bool = False, raiz: Path | None = None) -> Path:
    return (raiz if raiz is not None else _raiz_da_conta(user_id, is_admin)) / "edutrilha" / "modo.json"


def modo_do_gestor(user_id: str, *, is_admin: bool = False, raiz: Path | None = None) -> str:
    """O modo guardado da conta; ``"gestor"`` quando não há nada guardado ou não dá para ler."""
    try:
        p = _caminho(user_id, is_admin=is_admin, raiz=raiz)
        if not p.exists():
            return PADRAO
        modo = str((json.loads(p.read_text("utf-8")) or {}).get("modo") or "")
        return modo if modo in MODOS else PADRAO
    except Exception:
        logger.warning("modo do gestor ilegível (%s); usando o padrão", user_id, exc_info=False)
        return PADRAO


def guardar_modo(user_id: str, modo: str, *, is_admin: bool = False, raiz: Path | None = None) -> bool:
    """Grava o modo; ``ValueError`` para valor fora de ``MODOS``; ``False`` (e registra) se não conseguiu gravar."""
    if modo not in MODOS:
        raise ValueError(f"modo inválido: {modo!r}")
    try:
        p = _caminho(user_id, is_admin=is_admin, raiz=raiz)
        p.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=".modo-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"modo": modo}, f)
            os.replace(tmp, p)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return True
    except Exception:
        logger.warning("não consegui gravar o modo do gestor (%s)", user_id, exc_info=True)
        return False

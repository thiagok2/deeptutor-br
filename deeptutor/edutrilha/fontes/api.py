"""Rota das páginas das fontes: ``GET /api/edutrilha/fontes/{arquivo}`` (specs/20261226-2359, D3).

Mostra o ``.md`` que o modelo leu, guardado com cada base indexada (``knowledge_bases/<base>/raw/``), só das bases
dos parceiros que a pessoa pode ver. Registrada em ``modules/manifests/server.json``.
"""

from __future__ import annotations

import logging
from pathlib import Path
import re
from typing import Any

from fastapi import APIRouter, HTTPException

from deeptutor.edutrilha.fontes import pagina as pagina_mod

logger = logging.getLogger(__name__)

router = APIRouter()

NOME = re.compile(r"^[\w.-]+\.md$")
_cache: dict[tuple[str, float], dict[str, Any]] = {}


def _pastas_das_bases() -> list[Path]:
    """As pastas ``raw`` das bases dos parceiros que a pessoa vê (o admin vê todos)."""
    from deeptutor.multi_user.partner_access import visible_partner_cards
    from deeptutor.services.partners.workspace import ensure_partner_workspace

    pastas: list[Path] = []
    for card in visible_partner_cards():
        pid = str(card.get("partner_id") or "")
        if not pid:
            continue
        try:
            raiz = ensure_partner_workspace(pid) / "knowledge_bases"
        except Exception:
            logger.warning("fontes: espaço do parceiro ilegível", exc_info=False)
            continue
        if raiz.is_dir():
            pastas.extend(p / "raw" for p in sorted(raiz.iterdir()) if (p / "raw").is_dir())
    return pastas


def achar(arquivo: str, pastas: list[Path]) -> list[Path]:
    """Os caminhos do arquivo nas pastas (sem repetir o mesmo conteúdo de bases copiadas)."""
    achados: dict[bytes, Path] = {}
    for pasta in pastas:
        caminho = pasta / arquivo
        if caminho.is_file() and caminho.resolve().parent == pasta.resolve():
            achados.setdefault(caminho.read_bytes(), caminho)
    return list(achados.values())


@router.get("/{arquivo}")
def fonte(arquivo: str) -> dict[str, Any]:
    if not NOME.match(arquivo):
        raise HTTPException(status_code=404, detail="Fonte não encontrada.")
    caminhos = achar(arquivo, _pastas_das_bases())
    if not caminhos:
        raise HTTPException(status_code=404, detail="Fonte não encontrada.")
    if len(caminhos) > 1:
        logger.warning("fontes: %s aparece com conteúdos diferentes em %d bases", arquivo, len(caminhos))
        raise HTTPException(status_code=409, detail="Há mais de um arquivo com este nome; não dá para saber qual.")
    caminho = caminhos[0]
    chave = (str(caminho), caminho.stat().st_mtime)
    if chave not in _cache:
        try:
            _cache[chave] = pagina_mod.pagina_do_arquivo(caminho)
        except pagina_mod.ErroDaPagina:
            raise HTTPException(status_code=404, detail="Fonte não encontrada.") from None
    return _cache[chave]

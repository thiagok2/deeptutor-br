"""Estado da cota por conta. Hoje em JSON por conta; trocar por ``tutor.cota_estado`` é mexer só aqui.

Leitura tolerante: arquivo ausente ou quebrado vira estado vazio (e um aviso no log).
A escrita é atômica (arquivo temporário + ``os.replace``) e nunca levanta para quem chama:
falhar ao gravar o estado não pode impedir o professor de usar o Tutor.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import tempfile
from typing import Any

logger = logging.getLogger(__name__)

VERSAO = 1
_CAMPOS = ("janela_inicio", "zerado_janela_em", "zerado_semana_em", "extra", "avisou")


def _caminho(conta_id: str, raiz: Path | None) -> Path:
    if raiz is None:
        from deeptutor.multi_user.paths import get_owner_path_service

        raiz = get_owner_path_service().get_user_root()
    return raiz / "edutrilha" / "cota.json"


def ler(conta_id: str, *, raiz: Path | None = None) -> dict[str, Any]:
    try:
        p = _caminho(conta_id, raiz)
        if not p.exists():
            return {"versao": VERSAO}
        bruto = json.loads(p.read_text("utf-8"))
        if not isinstance(bruto, dict):
            raise ValueError("estado não é um objeto")
        return {k: bruto[k] for k in ("versao", *_CAMPOS) if k in bruto}
    except Exception:
        logger.warning("estado da cota ilegível (%s); usando vazio", conta_id, exc_info=True)
        return {"versao": VERSAO}


def gravar(conta_id: str, estado: dict[str, Any], *, raiz: Path | None = None) -> bool:
    """Grava o estado; devolve ``False`` (e registra) se não conseguiu. Nunca levanta."""
    try:
        p = _caminho(conta_id, raiz)
        p.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=".cota-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump({"versao": VERSAO, **estado}, f, allow_nan=False)
            os.replace(tmp, p)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        return True
    except Exception:
        logger.warning("não consegui gravar o estado da cota (%s)", conta_id, exc_info=True)
        return False


def abrir_janela(conta_id: str, agora: float, *, raiz: Path | None = None) -> dict[str, Any]:
    estado = ler(conta_id, raiz=raiz)
    estado["janela_inicio"] = agora
    gravar(conta_id, estado, raiz=raiz)
    return estado


def zerar(
    conta_id: str, alvo: str, agora: float, por_quem: str, *, raiz: Path | None = None
) -> dict[str, Any]:
    """Zera ``janela``, ``semana`` ou ``ambas`` gravando só a marca de tempo.

    O registro de uso **não é tocado**: continua valendo para as estatísticas.
    """
    if alvo not in ("janela", "semana", "ambas"):
        raise ValueError(f"alvo inválido: {alvo!r}")
    estado = ler(conta_id, raiz=raiz)
    if alvo in ("janela", "ambas"):
        estado["zerado_janela_em"] = agora
    if alvo in ("semana", "ambas"):
        estado["zerado_semana_em"] = agora
    gravar(conta_id, estado, raiz=raiz)
    logger.info("cota zerada: conta=%s alvo=%s por=%s", conta_id, alvo, por_quem)
    return estado

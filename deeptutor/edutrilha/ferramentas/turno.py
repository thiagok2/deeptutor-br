"""O companheiro do Co-Writer fechado ao professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D3).

A IA da página de notas do Co-Writer é uma conversa no chat: o turno leva ``note_document_id`` (e, ao preencher um bloco,
``note_generation``). Chamada em ``multi_user/learning_access.apply_learning_policy`` (uma linha do fork): sem a superfície
``escrita_ia`` na política, o turno é recusado. O professor continua guardando, lendo e editando notas pelas rotas.
"""

from __future__ import annotations

from typing import Any

from deeptutor.edutrilha.politica_docente import SUPERFICIE_ESCRITA_IA

MENSAGEM = "A conversa com a IA no caderno é uma ferramenta do gestor. Suas notas continuam aqui."
CHAVES_DA_NOTA = ("note_document_id", "note_generation")


def turno_da_nota(payload: dict[str, Any]) -> bool:
    return any(payload.get(chave) for chave in CHAVES_DA_NOTA)


def conferir_turno(policy: dict[str, Any] | None, payload: dict[str, Any]) -> None:
    """Levanta ``PermissionError`` para turno da nota de conta guiada sem ``escrita_ia``; senão não faz nada."""
    if not policy or not policy.get("guiada"):
        return  # administrador e contas fora da home guiada seguem o upstream
    if turno_da_nota(payload) and SUPERFICIE_ESCRITA_IA not in set(policy.get("allowed_surfaces") or ()):
        raise PermissionError(MENSAGEM)

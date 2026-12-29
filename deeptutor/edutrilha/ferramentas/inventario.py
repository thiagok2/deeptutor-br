"""Inventário das rotas do upstream que importam às ferramentas (specs/20261229-0144-painel-do-professor-e-ferramentas-do-
gestor, D10, reforço de sync de 29/12).

Cada rota é ``ia`` (chama o modelo fora de um turno do chat) ou ``sem_ia``. O teste
``tests/multi_user/test_edutrilha_ferramentas_inventario.py`` compara esta lista com as rotas registradas: se um sync com
o upstream trouxer rota nova (ou tirar uma), o teste falha e a rota é classificada aqui antes de publicar. Sem isso, uma
rota nova de IA nasceria aberta ao professor (o resto de ``/api/documents`` e ``/api/notebooks`` é dele, pelas notas) ou
fora da cota (a leitura é do gestor).

As chaves são ``(MÉTODO, caminho do router)``, sem o prefixo do manifesto; ``PREFIXO`` diz o prefixo de cada router.
"""

from __future__ import annotations

IA = "ia"
SEM_IA = "sem_ia"

# Caderno (Co-Writer, ``api/routers/co_writer.py``): só o ``EditAgent`` chama o modelo (as quatro ``actions``). A conversa
# do companheiro é turno do chat (``note_document_id``) e não passa por estas rotas.
CADERNO: dict[tuple[str, str], str] = {
    ("POST", "/documents/actions/edit"): IA,
    ("POST", "/documents/actions/edit-react"): IA,
    ("POST", "/documents/actions/edit-react/stream"): IA,
    ("POST", "/documents/actions/automark"): IA,
    ("GET", "/documents/history"): SEM_IA,
    ("GET", "/documents/history/{operation_id}"): SEM_IA,
    ("GET", "/documents/tool-calls/{operation_id}"): SEM_IA,
    ("GET", "/documents"): SEM_IA,
    ("POST", "/documents"): SEM_IA,
    ("POST", "/documents/import/docx"): SEM_IA,
    ("POST", "/documents/export/docx"): SEM_IA,
    ("GET", "/documents/flashcards/export"): SEM_IA,
    ("GET", "/documents/{doc_id}"): SEM_IA,
    ("PUT", "/documents/{doc_id}"): SEM_IA,
    ("DELETE", "/documents/{doc_id}"): SEM_IA,
    ("GET", "/documents/{doc_id}/suggestions"): SEM_IA,
    ("POST", "/documents/{doc_id}/suggestions/{suggestion_id}"): SEM_IA,  # aplica ou recusa uma sugestão já feita
    ("GET", "/documents/{doc_id}/backlinks"): SEM_IA,
    ("POST", "/documents/{doc_id}/assets"): SEM_IA,
    ("GET", "/documents/{doc_id}/assets/{name}"): SEM_IA,
    ("POST", "/documents/{doc_id}/clips"): SEM_IA,
    ("GET", "/documents/review/due"): SEM_IA,
    ("GET", "/documents/{doc_id}/flashcards/export"): SEM_IA,
    ("POST", "/documents/{doc_id}/review"): SEM_IA,  # nota da revisão espaçada, sem modelo
    ("POST", "/documents/{doc_id}/suggestions"): SEM_IA,  # guarda uma sugestão escrita pelo turno do chat
    ("GET", "/documents/{doc_id}/threads"): SEM_IA,
    ("POST", "/documents/{doc_id}/threads"): SEM_IA,
    ("DELETE", "/documents/{doc_id}/threads/{session_id}"): SEM_IA,
}

# Cadernos de registros (``api/routers/notebook.py``). Achado de 29/12: guardar um registro sem resumo pronto gera o
# resumo pelo modelo (``NotebookSummarizeAgent``), nas duas rotas ``add-record``. É o "guardar no caderno" do professor.
CADERNOS: dict[tuple[str, str], str] = {
    ("GET", "/notebooks/health"): SEM_IA,
    ("GET", "/notebooks"): SEM_IA,
    ("GET", "/notebooks/statistics"): SEM_IA,
    ("POST", "/notebooks"): SEM_IA,
    ("GET", "/notebooks/{notebook_id}"): SEM_IA,
    ("PUT", "/notebooks/{notebook_id}"): SEM_IA,
    ("DELETE", "/notebooks/{notebook_id}"): SEM_IA,
    ("POST", "/notebooks/actions/add-record"): IA,
    ("POST", "/notebooks/actions/add-record-with-summary"): IA,
    ("DELETE", "/notebooks/{notebook_id}/records/{record_id}"): SEM_IA,
    ("GET", "/notebooks/records/{record_id}/location"): SEM_IA,
    ("PUT", "/notebooks/{notebook_id}/records/{record_id}"): SEM_IA,
    ("POST", "/notebooks/{notebook_id}/records/{record_id}/actions/copy"): SEM_IA,
    ("POST", "/notebooks/{notebook_id}/records/{record_id}/actions/move"): SEM_IA,
    ("GET", "/notebooks/{notebook_id}/export"): SEM_IA,
}

# Leitura imersiva (``api/routers/reading.py``). A conversa ao lado do material é turno do chat (``immersive_reading``)
# e já passa pela cota. Fora do turno, chamam o modelo: a dica de pergunta (``ask-hint``, modelo de tarefa, guardada por
# 30 min) e o envio de material, que pode transcrever áudio e vídeo (voz) ou descrever imagens (``image_caption``, hoje
# desligado nas configurações). Organizar notas e mandar ao caderno só copiam texto.
LEITURA: dict[tuple[str, str], str] = {
    ("GET", "/library/materials"): SEM_IA,
    ("POST", "/library/duplicate-check"): SEM_IA,
    ("POST", "/library/import-urls"): IA,
    ("POST", "/library/import-zim-article"): IA,
    ("POST", "/materials/{material_id}/retry"): IA,
    ("GET", "/workspaces"): SEM_IA,
    ("GET", "/workspaces/index"): SEM_IA,
    ("POST", "/workspaces"): SEM_IA,
    ("GET", "/workspaces/{workspace_id}"): SEM_IA,
    ("GET", "/workspaces/{workspace_id}/ask-hint"): IA,
    ("PATCH", "/workspaces/{workspace_id}"): SEM_IA,
    ("DELETE", "/workspaces/{workspace_id}"): SEM_IA,
    ("POST", "/workspaces/{workspace_id}/materials"): SEM_IA,
    ("PUT", "/workspaces/{workspace_id}/materials/order"): SEM_IA,
    ("PUT", "/workspaces/{workspace_id}/materials/{material_id}/active"): SEM_IA,
    ("DELETE", "/workspaces/{workspace_id}/materials/{material_id}"): SEM_IA,
    ("GET", "/workspaces/{workspace_id}/sessions"): SEM_IA,
    ("POST", "/workspaces/{workspace_id}/sessions"): SEM_IA,
    ("PATCH", "/workspaces/{workspace_id}/sessions/{session_id}"): SEM_IA,
    ("DELETE", "/workspaces/{workspace_id}/sessions/{session_id}"): SEM_IA,
    ("POST", "/workspaces/{workspace_id}/sessions/{session_id}/links"): SEM_IA,
    ("DELETE", "/workspaces/{workspace_id}/sessions/{session_id}/links/{target_session_id}"): SEM_IA,
    ("POST", "/workspaces/{workspace_id}/notes/organize"): SEM_IA,
    ("POST", "/workspaces/{workspace_id}/notebook"): SEM_IA,
    ("GET", "/supported-formats"): SEM_IA,
    ("GET", "/materials"): SEM_IA,
    ("POST", "/materials"): IA,
    ("GET", "/materials/{material_id}"): SEM_IA,
    ("GET", "/materials/{material_id}/epub-pairing-candidates"): SEM_IA,
    ("GET", "/epub-pairings"): SEM_IA,
    ("POST", "/epub-pairings"): SEM_IA,
    ("DELETE", "/epub-pairings/{pairing_id}"): SEM_IA,
    ("DELETE", "/materials/{material_id}"): SEM_IA,
    ("GET", "/materials/{material_id}/transcript"): SEM_IA,
    ("GET", "/materials/{material_id}/units/{locator}"): SEM_IA,
    ("GET", "/materials/{material_id}/revisions"): SEM_IA,
    ("GET", "/materials/{material_id}/revisions/{revision}/units/{locator}"): SEM_IA,
    ("GET", "/materials/{material_id}/raw"): SEM_IA,
    ("GET", "/materials/{material_id}/render"): SEM_IA,
    ("GET", "/materials/{material_id}/assets/{asset_name}"): SEM_IA,
    ("GET", "/materials/{material_id}/media"): SEM_IA,
    ("GET", "/materials/{material_id}/media/{name}"): SEM_IA,
    ("GET", "/materials/{material_id}/annotations"): SEM_IA,
    ("GET", "/materials/{material_id}/position"): SEM_IA,
    ("PUT", "/materials/{material_id}/position"): SEM_IA,
    ("GET", "/materials/{material_id}/bookmarks"): SEM_IA,
    ("POST", "/materials/{material_id}/bookmarks"): SEM_IA,
    ("DELETE", "/materials/{material_id}/bookmarks/{bookmark_id}"): SEM_IA,
    ("PUT", "/materials/{material_id}/annotations"): SEM_IA,
    ("DELETE", "/materials/{material_id}/annotations/{annotation_id}"): SEM_IA,
    ("GET", "/materials/{material_id}/export"): SEM_IA,
}

# Extensões da leitura (``api/routers/reading_extensions.py``). Fechadas ao gestor pela política (``extensions: []``);
# as que chamam o modelo ou a voz ficam ``ia`` mesmo assim, para a cota valer se um dia abrirem.
LEITURA_EXTENSOES: dict[tuple[str, str], str] = {
    ("GET", "/extensions"): SEM_IA,
    ("POST", "/materials/{material_id}/read-aloud"): IA,
    ("POST", "/materials/{material_id}/extensions/{extension_id}/actions/{action}"): IA,
    ("POST", "/materials/{material_id}/extensions/quiz/answers"): SEM_IA,  # grava as respostas; a correção já veio pronta
    ("GET", "/materials/{material_id}/quiz/rewards"): SEM_IA,
}

# Router (referência do manifesto) → (prefixo, inventário).
ROUTERS: dict[str, tuple[str, dict[tuple[str, str], str]]] = {
    "deeptutor.api.routers.co_writer:router": ("/api", CADERNO),
    "deeptutor.api.routers.notebook:router": ("/api", CADERNOS),
    "deeptutor.api.routers.reading:router": ("/api/reading", LEITURA),
    "deeptutor.api.routers.reading_extensions:router": ("/api/reading", LEITURA_EXTENSOES),
}


def rotas_com_ia() -> frozenset[tuple[str, str]]:
    """``(MÉTODO, modelo de caminho completo)`` de todas as rotas ``ia`` do inventário (as que a cota confere)."""
    return frozenset(par for prefixo, lista in ROUTERS.values() for par in caminhos_com_ia(lista, prefixo))


def caminhos_com_ia(inventario: dict[tuple[str, str], str], prefixo: str) -> frozenset[tuple[str, str]]:
    """``(MÉTODO, caminho completo)`` das rotas ``ia`` de um inventário."""
    return frozenset((metodo, prefixo + caminho) for (metodo, caminho), tipo in inventario.items() if tipo == IA)

"""Rota da ficha do livro (specs/20261228-1540-vitrine-dos-livros, D2). Só o administrador grava."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel

from deeptutor.edutrilha.livros.ficha import (
    Ficha,
    LivroGerando,
    LivroNaoEncontrado,
    TituloInvalido,
    gravar_ficha,
    gravar_titulo,
)
from deeptutor.multi_user.context import get_current_user

router = APIRouter()


@router.put("/{book_id}/ficha")
def salvar_ficha(book_id: str, ficha: Ficha) -> dict[str, dict[str, str]]:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só a equipe preenche a ficha do livro.")
    try:
        return {"ficha": gravar_ficha(book_id, ficha)}
    except LivroNaoEncontrado:
        raise HTTPException(status_code=404, detail="Livro não encontrado.") from None
    except LivroGerando:
        raise HTTPException(status_code=409, detail="Espere o livro terminar de gerar.") from None


class PedidoDeTitulo(BaseModel):
    titulo: str


@router.put("/{book_id}/titulo")
def salvar_titulo(book_id: str, pedido: PedidoDeTitulo) -> dict[str, str]:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só a equipe muda o título do livro.")
    try:
        return {"titulo": gravar_titulo(book_id, pedido.titulo)}
    except TituloInvalido as e:
        raise HTTPException(status_code=422, detail=str(e)) from None
    except LivroNaoEncontrado:
        raise HTTPException(status_code=404, detail="Livro não encontrado.") from None
    except LivroGerando:
        raise HTTPException(status_code=409, detail="Espere o livro terminar de gerar.") from None


# ─── Capa do livro (specs/20261228-1625-capa-por-ia, D2) ──────────────────────────────────────────────────────────
# GET para quem pode abrir o livro; POST e DELETE só para o administrador.

from fastapi.responses import FileResponse  # noqa: E402

from deeptutor.edutrilha.livros import capa as _capa  # noqa: E402


@router.get("/{book_id}/capa")
def baixar_capa(book_id: str) -> FileResponse:
    from deeptutor.multi_user.book_access import resolve_book

    resolvido = resolve_book(book_id)
    if resolvido is None:
        raise HTTPException(status_code=404, detail="Livro não encontrado.")
    caminho = _capa.caminho_da_capa(resolvido.engine.storage, book_id)
    if not caminho.is_file():
        raise HTTPException(status_code=404, detail="Este livro não tem capa.")
    # A URL da tela leva ?v=<versão>: uma capa nova muda a URL, então o cache pode ser longo.
    return FileResponse(
        caminho, media_type="image/webp", headers={"Cache-Control": "private, max-age=31536000, immutable"}
    )


@router.post("/{book_id}/capa")
async def gerar_capa(book_id: str) -> dict[str, dict]:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só a equipe gera a capa do livro.")
    try:
        return {"capa": await _capa.gerar_capa(book_id)}
    except LivroNaoEncontrado:
        raise HTTPException(status_code=404, detail="Livro não encontrado.") from None
    except LivroGerando:
        raise HTTPException(status_code=409, detail="Espere o livro terminar de gerar.") from None
    except _capa.CapaFalhou as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None


@router.delete("/{book_id}/capa")
def apagar_capa(book_id: str) -> dict[str, bool]:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só a equipe apaga a capa do livro.")
    try:
        _capa.apagar_capa(book_id)
    except LivroNaoEncontrado:
        raise HTTPException(status_code=404, detail="Livro não encontrado.") from None
    except LivroGerando:
        raise HTTPException(status_code=409, detail="Espere o livro terminar de gerar.") from None
    return {"apagada": True}


# ─── Publicação (specs/20261228-0008-livros-publicados, D3) ───────────────────────────────────────────────────────
# Só o administrador vê a lista e publica. Quem lê não precisa da lista: a permissão por perfil já filtra os livros.


from deeptutor.edutrilha.livros import publicacao as _publicacao  # noqa: E402


class PedidoDePublicacao(BaseModel):
    publicado: bool


@router.get("/publicados")
def livros_publicados() -> dict[str, list[str]]:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só a equipe vê a lista de publicados.")
    return {"livros": sorted(_publicacao.publicados())}


@router.put("/{book_id}/publicacao")
def mudar_publicacao(book_id: str, pedido: PedidoDePublicacao) -> dict:
    if not get_current_user().is_admin:
        raise HTTPException(status_code=403, detail="Só a equipe publica livros.")
    try:
        return _publicacao.publicar(book_id, pedido.publicado)
    except LookupError:
        raise HTTPException(status_code=404, detail="Livro não encontrado.") from None
    except _publicacao.LivroNaoPronto as exc:
        raise HTTPException(status_code=409, detail=f"Ainda não dá para publicar: {exc}") from None

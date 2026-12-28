"""Rota da ficha do livro (specs/20261228-1540-vitrine-dos-livros, D2). Só o administrador grava."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from deeptutor.edutrilha.livros.ficha import Ficha, LivroGerando, LivroNaoEncontrado, gravar_ficha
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

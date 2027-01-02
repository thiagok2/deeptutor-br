"""Ficha do livro: autor, revisor, tipo, componente e ano (specs/20261228-1540-vitrine-dos-livros, D1 e D2).

Fica em ``book.metadata["edutrilha_ficha"]``, sem mudar o modelo do upstream. Gravar a ficha não mexe em
``updated_at``, ``revision`` nem no conteúdo: não é edição do livro. Ler e gravar acontecem sem ``await`` no meio,
como pede a nota de ``deeptutor/book/storage.py``.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from deeptutor.book.models import Book, BookStatus
from deeptutor.book.storage import BookStorage, get_book_storage
from deeptutor.multi_user.paths import get_admin_path_service

CHAVE = "edutrilha_ficha"
TIPOS = ("serie", "questoes", "livreto", "gestor")
COMPONENTES = ("LP", "MT")


class LivroNaoEncontrado(LookupError):
    pass


class LivroGerando(RuntimeError):
    pass


class Ficha(BaseModel):
    model_config = ConfigDict(extra="forbid")

    autor: str = Field("", max_length=160)
    revisor: str = Field("", max_length=160)
    tipo: Literal["", "serie", "questoes", "livreto", "gestor"] = ""
    componente: Literal["", "LP", "MT"] = ""
    ano: str = Field("", max_length=12)

    @field_validator("autor", "revisor", "ano", mode="before")
    @classmethod
    def _apara(cls, valor: Any) -> Any:
        return " ".join(valor.split()) if isinstance(valor, str) else valor

    def limpa(self) -> dict[str, str]:
        """Só os campos preenchidos; campo vazio some."""
        return {k: v for k, v in self.model_dump().items() if v}


def _acervo(book_id: str) -> BookStorage:
    """O acervo onde o livro mora: o próprio (o admin cria no dele) e, senão, o do admin (publicados)."""
    proprio = get_book_storage()
    if proprio.book_exists(book_id):
        return proprio
    do_admin = BookStorage(path_service=get_admin_path_service())
    if do_admin.book_exists(book_id):
        return do_admin
    raise LivroNaoEncontrado(book_id)


def ler_ficha(book: Book) -> dict[str, str]:
    bruto = (book.metadata or {}).get(CHAVE)
    return dict(bruto) if isinstance(bruto, dict) else {}


def gravar_ficha(book_id: str, ficha: Ficha) -> dict[str, str]:
    acervo = _acervo(book_id)
    book = acervo.load_book(book_id)
    if book is None:
        raise LivroNaoEncontrado(book_id)
    if book.status == BookStatus.COMPILING:
        raise LivroGerando(book_id)
    dados = ficha.limpa()
    metadata = dict(book.metadata or {})
    if dados:
        metadata[CHAVE] = dados
    else:
        metadata.pop(CHAVE, None)
    book.metadata = metadata
    acervo.save_book(book)
    return dados


# ─── Título do livro (spec 20261228-0008, a pedido em 28/12) ─────────────────────────────────────────────────────
# O título é o do próprio livro (``book.title``), não da ficha. Mudar o título não mexe no conteúdo nem na revisão.

TITULO_MIN, TITULO_MAX = 3, 200


class TituloInvalido(ValueError):
    pass


def gravar_titulo(book_id: str, titulo: str) -> str:
    limpo = " ".join(str(titulo or "").split())
    if not TITULO_MIN <= len(limpo) <= TITULO_MAX:
        raise TituloInvalido(f"O título precisa ter de {TITULO_MIN} a {TITULO_MAX} letras.")
    acervo = _acervo(book_id)
    book = acervo.load_book(book_id)
    if book is None:
        raise LivroNaoEncontrado(book_id)
    if book.status == BookStatus.COMPILING:
        raise LivroGerando(book_id)
    book.title = limpo
    acervo.save_book(book)
    return limpo

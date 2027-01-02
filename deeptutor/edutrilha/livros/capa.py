"""Capa do livro gerada por IA (specs/20261228-1625-capa-por-ia, D1, D3 e D4).

A imagem fica como ``capa.webp`` na pasta do livro, ao lado do ``manifest.json``, e a descrição dela em
``book.metadata["edutrilha_capa"]``. Gravar a capa não mexe em ``updated_at``, ``revision`` nem no conteúdo.

A geração leva dezenas de segundos (``await``). Por isso o livro é lido **de novo depois** da imagem pronta, e só então
ler, mudar e gravar o manifesto acontecem sem ``await`` no meio, como pede a nota de ``deeptutor/book/storage.py``:
assim uma ficha gravada enquanto a imagem era gerada não se perde.

O pedido à IA leva só tipo, componente, ano e título. Nunca autor, revisor, professor ou aluno (R5.3).
"""

from __future__ import annotations

import io
import os
import re
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from deeptutor.book.models import Book, BookStatus
from deeptutor.edutrilha.livros.ficha import LivroGerando, LivroNaoEncontrado, _acervo, ler_ficha

CHAVE = "edutrilha_capa"
ARQUIVO = "capa.webp"
ESTILO = "plano-v1"
LARGURA, ALTURA = 768, 1024  # 3:4

ESTILO_FIXO = (
    "Flat, soft vector illustration for the cover of a teacher's book. Simple rounded shapes, no heavy outlines, "
    "gentle light-blue gradient background, calm blue palette (#1d4ed8, #3b82f6, #dbeafe) with one small accent "
    "colour. Vertical composition; keep the top third mostly empty and calm."
)
ASSUNTOS = {
    "MT": "a ruler, a compass, a protractor, simple geometric shapes and a small bar chart",
    "LP": "open books, speech bubbles, a quill pen and pages of text with no readable letters",
    "outro": "a stack of books and a small lamp",
}
ASSUNTO_QUESTOES = "a clipboard with check marks, next to "
ASSUNTO_GESTOR = "a public building, a rising bar chart and a stylised map"
PROIBICOES = (
    "Absolutely no text, letters, words or numbers anywhere in the image. No people, faces or hands. "
    "No logos or brand marks."
)


class CapaFalhou(RuntimeError):
    pass


@dataclass(frozen=True)
class Assunto:
    tipo: str
    componente: str
    ano: str


def assunto_do_livro(book: Book) -> Assunto:
    """Tipo, componente e ano: a ficha vence; sem ficha, o título diz (mesma dedução da estante)."""
    ficha = ler_ficha(book)
    titulo = (book.title or "").lower()
    tipo = ficha.get("tipo") or (
        "questoes" if "questões" in titulo or "questoes" in titulo
        else "livreto" if titulo.startswith("livreto")
        else "gestor" if "gestor" in titulo
        else "serie"
    )
    componente = ficha.get("componente") or (
        "MT" if "matemática" in titulo or "matematica" in titulo
        else "LP" if "língua portuguesa" in titulo or "lingua portuguesa" in titulo
        else "outro"
    )
    ano = ficha.get("ano") or ""
    if not ano:
        achado = re.search(r"(\d+)\s*º\s*ano", book.title or "", re.I)
        ano = f"{achado.group(1)}º" if achado else ""
    return Assunto(tipo=tipo, componente=componente, ano=ano)


def pedido_da_capa(book: Book) -> str:
    """O texto enviado ao modelo de imagem. Só o assunto do livro; estilo e proibições fixos."""
    a = assunto_do_livro(book)
    if a.tipo == "gestor":
        objetos = ASSUNTO_GESTOR
    elif a.tipo == "questoes":
        objetos = ASSUNTO_QUESTOES + ASSUNTOS.get(a.componente, ASSUNTOS["outro"])
    else:
        objetos = ASSUNTOS.get(a.componente, ASSUNTOS["outro"])
    publico = f"for teachers of grade {a.ano.rstrip('º')} " if a.ano else "for teachers "
    titulo = " ".join((book.title or "").split())[:160]
    return (
        f"{ESTILO_FIXO} Subject: {objetos}, {publico}(Brazilian public school). "
        f"The book is titled \"{titulo}\" (do not write it). {PROIBICOES}"
    )


def caminho_da_capa(acervo: Any, book_id: str) -> Path:
    return acervo.book_root(book_id) / ARQUIVO


def _para_webp(imagem: bytes) -> bytes:
    """Recorta no centro para 3:4 e reduz para 768×1024 em WebP (perto de 100 KB)."""
    from PIL import Image

    with Image.open(io.BytesIO(imagem)) as bruta:
        img = bruta.convert("RGB")
    largura, altura = img.size
    alvo = LARGURA / ALTURA
    if largura / altura > alvo:
        nova = int(altura * alvo)
        x = (largura - nova) // 2
        img = img.crop((x, 0, x + nova, altura))
    else:
        nova = int(largura / alvo)
        y = (altura - nova) // 2
        img = img.crop((0, y, largura, y + nova))
    img = img.resize((LARGURA, ALTURA), Image.LANCZOS)
    saida = io.BytesIO()
    img.save(saida, format="WEBP", quality=82, method=6)
    return saida.getvalue()


def _grava_atomico(destino: Path, dados: bytes) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=destino.parent, prefix=".capa-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(dados)
        os.replace(tmp, destino)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _livro(book_id: str) -> tuple[Any, Book]:
    acervo = _acervo(book_id)
    book = acervo.load_book(book_id)
    if book is None:
        raise LivroNaoEncontrado(book_id)
    return acervo, book


def ler_capa(book: Book) -> dict[str, Any]:
    bruto = (book.metadata or {}).get(CHAVE)
    return dict(bruto) if isinstance(bruto, dict) else {}


async def gerar_capa(book_id: str) -> dict[str, Any]:
    """Gera, converte e grava a capa; devolve a chave ``edutrilha_capa`` gravada."""
    from deeptutor.services.config.provider_runtime import resolve_imagegen_runtime_config
    from deeptutor.services.imagegen import generate_image

    _, book = _livro(book_id)
    if book.status == BookStatus.COMPILING:
        raise LivroGerando(book_id)
    try:
        modelo = resolve_imagegen_runtime_config().model
        imagens = await generate_image(pedido_da_capa(book), n=1)
        if not imagens:
            raise CapaFalhou("O modelo de imagem não devolveu nenhuma imagem.")
        webp = _para_webp(imagens[0][0])
    except CapaFalhou:
        raise
    except Exception as exc:  # noqa: BLE001 - qualquer falha do provedor vira mensagem para o admin
        raise CapaFalhou(f"Não foi possível gerar a capa: {exc}") from exc

    # Daqui para baixo, sem await: lê de novo, grava o arquivo e o manifesto.
    acervo, book = _livro(book_id)
    if book.status == BookStatus.COMPILING:
        raise LivroGerando(book_id)
    _grava_atomico(caminho_da_capa(acervo, book_id), webp)
    anterior = ler_capa(book)
    capa = {
        "arquivo": ARQUIVO,
        "versao": int(anterior.get("versao") or 0) + 1,
        "gerada_em": time.time(),
        "modelo": modelo,
        "estilo": ESTILO,
    }
    book.metadata = {**(book.metadata or {}), CHAVE: capa}
    acervo.save_book(book)
    acervo.append_log(book_id, f"capa gerada (versão {capa['versao']}, {modelo}, {ESTILO})", op="capa")
    return capa


def apagar_capa(book_id: str) -> None:
    acervo, book = _livro(book_id)
    if book.status == BookStatus.COMPILING:
        raise LivroGerando(book_id)
    caminho_da_capa(acervo, book_id).unlink(missing_ok=True)
    metadata = dict(book.metadata or {})
    if metadata.pop(CHAVE, None) is not None:
        book.metadata = metadata
        acervo.save_book(book)
        acervo.append_log(book_id, "capa apagada", op="capa")

"""Capa do livro gerada por IA (specs/20261228-1625-capa-por-ia, D1, D3 e D4).

A imagem fica como ``capa.webp`` na pasta do livro, ao lado do ``manifest.json``, e a descrição dela em
``book.metadata["edutrilha_capa"]``. Gravar a capa não mexe em ``updated_at``, ``revision`` nem no conteúdo.

A geração leva dezenas de segundos (``await``). Por isso o livro é lido **de novo depois** da imagem pronta, e só então
ler, mudar e gravar o manifesto acontecem sem ``await`` no meio, como pede a nota de ``deeptutor/book/storage.py``:
assim uma ficha gravada enquanto a imagem era gerada não se perde.

Cada ano tem a sua cor e os livros do 1º ao 8º têm uma cena própria (specs/20270102-1141, 16a); os outros usam a cena
geral do componente. As cores são as mesmas de ``web/features/edutrilha/livros/coresDoAno.ts``.

O pedido à IA leva só tipo, componente e ano. Nunca autor, revisor, professor ou aluno (R5.3).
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
ESTILO = "recorte-v2"
LARGURA, ALTURA = 768, 1024  # 3:4

ESTILO_FIXO = (
    "Imaginative layered paper-cut illustration for the cover of a teacher's book: crisp cut-paper shapes, soft "
    "shadows between layers, subtle paper texture, playful and elegant, one clear focal idea. Vertical composition "
    "filling the lower two thirds; keep the top quarter calm and almost empty."
)
# Por ano: nome da cor, cor forte, cor média e fundo claro.
CORES_DO_ANO = {
    "1": ("sunny golden yellow", "#a16207", "#eab308", "#fef3c7"),
    "2": ("warm orange", "#c2410c", "#fb923c", "#ffedd5"),
    "3": ("raspberry pink", "#be185d", "#f472b6", "#fce7f3"),
    "4": ("violet purple", "#7e22ce", "#c084fc", "#f3e8ff"),
    "5": ("leaf green", "#15803d", "#4ade80", "#dcfce7"),
    "6": ("turquoise teal", "#0f766e", "#2dd4bf", "#ccfbf1"),
    "7": ("cherry red", "#b91c1c", "#f87171", "#fee2e2"),
    "8": ("olive and lime", "#4d7c0f", "#a3e635", "#ecfccb"),
    "9": ("calm blue", "#1d4ed8", "#3b82f6", "#dbeafe"),
}
CENAS = {
    ("LP", "1"): "a paper boat folded from a blank page sailing across a puddle, with a crayon as its mast and blank toy "
    "blocks on the shore",
    ("LP", "2"): "a big kite made from a blank notebook page flying over small hills, its tail made of tiny empty speech "
    "bubbles",
    ("LP", "3"): "an open pop-up storybook from which a small forest, a paper fox and a round moon rise",
    ("LP", "4"): "a paper plane leaving a dotted trail over the rooftops of a small town, flying out of an open envelope",
    ("LP", "5"): "a landscape whose rolling hills are the pages of an open book, and a large magnifying glass rising over "
    "them like the sun",
    ("LP", "6"): "a folded newspaper, with only grey lines instead of text, unfolding into the skyline of a city",
    ("LP", "7"): "small woodcut-style prints of a bird, a cactus, a sun and a fish hanging by clothespins on a string, as "
    "in a northeastern Brazilian cordel fair, above an open book",
    ("LP", "8"): "two floating islands shaped like speech bubbles joined by a rope bridge, with a megaphone on one and an "
    "open book on the other",
    ("MT", "1"): "a hill with a giant colourful abacus, ladybirds and bottle caps lined up in small groups",
    ("MT", "2"): "a little market stall with fruit sorted in equal groups, blank coins and a two-pan scale",
    ("MT", "3"): "a garden seen from above with vegetables planted in neat equal rows and columns, and a watering can",
    ("MT", "4"): "a winding river shaped like a blank ruler crossing fields cut into equal fraction pieces, like a quilt",
    ("MT", "5"): "a small town built from geometric solids: cube houses, cone trees, cylinder towers and a pyramid",
    ("MT", "6"): "tangram pieces coming together to form a large bird and a fish",
    ("MT", "7"): "a cutaway of the sea with a hot-air balloon high above the waterline and a small submarine deep below, "
    "the two linked by a vertical line with evenly spaced blank marks",
    ("MT", "8"): "a suspension bridge whose cables draw a smooth curve over a blank square grid, next to a cube-shaped water "
    "tank",
}
CENAS_DE_QUESTOES = {
    ("LP", "5"): "a treasure map on a clipboard with a dotted path, check marks along the way and a magnifying glass over "
    "an open book",
    ("MT", "5"): "a mountain trail climbing over a clipboard, with check-mark flags along the way and geometric puzzle "
    "pieces as rocks",
}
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
    ano = a.ano.rstrip("º")
    cenas = CENAS_DE_QUESTOES if a.tipo == "questoes" else CENAS
    if a.tipo == "gestor":
        objetos = ASSUNTO_GESTOR
    elif (a.componente, ano) in cenas:
        objetos = cenas[(a.componente, ano)]
    elif a.tipo == "questoes":
        objetos = ASSUNTO_QUESTOES + ASSUNTOS.get(a.componente, ASSUNTOS["outro"])
    else:
        objetos = ASSUNTOS.get(a.componente, ASSUNTOS["outro"])
    publico = f"for teachers of grade {ano} " if ano else "for teachers "
    nome, forte, media, claro = CORES_DO_ANO.get(ano, CORES_DO_ANO["9"])
    paleta = (
        f"Dominant colour: {nome}. Background in a soft gradient of {claro}, main shapes in {media} and {forte}, "
        "white paper, and one or two small contrasting accents."
    )
    return f"{ESTILO_FIXO} {paleta} Subject: {objetos}, {publico}(Brazilian public school). {PROIBICOES}"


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

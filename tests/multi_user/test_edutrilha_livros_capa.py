"""Capa do livro gerada por IA (specs/20261228-1625-capa-por-ia, tarefas 6 e 7). O modelo de imagem é sempre simulado."""

from __future__ import annotations

import asyncio
import io
from types import SimpleNamespace

import pytest
from PIL import Image

from deeptutor.book.models import Book, BookStatus
from deeptutor.book.storage import BookStorage
from deeptutor.edutrilha.livros import capa as modulo
from deeptutor.edutrilha.livros import ficha as modulo_ficha
from deeptutor.edutrilha.livros.capa import CapaFalhou, apagar_capa, gerar_capa, pedido_da_capa
from deeptutor.edutrilha.livros.ficha import LivroGerando
from deeptutor.multi_user.paths import get_admin_path_service
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401

BASE = "/api/edutrilha/livros"


def _png(largura: int = 1024, altura: int = 1536) -> bytes:
    saida = io.BytesIO()
    Image.new("RGB", (largura, altura), (37, 99, 235)).save(saida, format="PNG")
    return saida.getvalue()


def _acervo() -> BookStorage:
    return BookStorage(path_service=get_admin_path_service())


def _livro(status: BookStatus = BookStatus.READY, titulo: str = "Matemática no 9º ano em Alagoas", **metadata) -> Book:
    book = Book(title=titulo, status=status, updated_at=111.0, revision=3, metadata=metadata)
    _acervo().save_book(book)
    return book


@pytest.fixture
def pedidos(monkeypatch):
    """Simula o modelo de imagem e guarda os pedidos recebidos."""
    recebidos: list[str] = []

    async def falso(prompt, **_):
        recebidos.append(prompt)
        return [(_png(), "image/png")]

    import deeptutor.services.config.provider_runtime as runtime
    import deeptutor.services.imagegen as imagegen

    monkeypatch.setattr(imagegen, "generate_image", falso)
    monkeypatch.setattr(runtime, "resolve_imagegen_runtime_config", lambda **_: SimpleNamespace(model="gpt-image-2"))
    return recebidos


@pytest.fixture
def acervo_do_admin(mu_isolated_root, monkeypatch):
    monkeypatch.setattr(modulo_ficha, "get_book_storage", lambda: BookStorage(path_service=get_admin_path_service()))
    return _acervo()


def test_gera_grava_e_versao_sobe_sem_mexer_no_resto(acervo_do_admin, pedidos):
    book = _livro(edutrilha_ficha={"autor": "Ana"})
    capa = asyncio.run(gerar_capa(book.id))
    assert capa["versao"] == 1 and capa["modelo"] == "gpt-image-2" and capa["estilo"] == "recorte-v2"
    arquivo = acervo_do_admin.book_root(book.id) / "capa.webp"
    with Image.open(arquivo) as img:
        assert img.format == "WEBP" and img.size == (768, 1024)
    salvo = acervo_do_admin.load_book(book.id)
    assert salvo.metadata["edutrilha_capa"]["versao"] == 1
    assert salvo.metadata["edutrilha_ficha"] == {"autor": "Ana"}
    assert salvo.updated_at == 111.0 and salvo.revision == 3
    assert asyncio.run(gerar_capa(book.id))["versao"] == 2
    assert "**capa**" in acervo_do_admin.path_service.get_book_log_file(book.id).read_text()


def test_apagar_remove_arquivo_e_chave(acervo_do_admin, pedidos):
    book = _livro()
    asyncio.run(gerar_capa(book.id))
    apagar_capa(book.id)
    assert not (acervo_do_admin.book_root(book.id) / "capa.webp").exists()
    assert "edutrilha_capa" not in acervo_do_admin.load_book(book.id).metadata


def test_livro_gerando_e_recusado(acervo_do_admin, pedidos):
    book = _livro(status=BookStatus.COMPILING)
    with pytest.raises(LivroGerando):
        asyncio.run(gerar_capa(book.id))
    assert pedidos == []


def test_pedido_sem_autoria_e_sempre_com_proibicoes():
    book = Book(
        title="Questões e resoluções · Língua Portuguesa 9º ano",
        metadata={"edutrilha_ficha": {"autor": "Ana Lima", "revisor": "Igor Souza"}},
    )
    pedido = pedido_da_capa(book)
    assert "Ana" not in pedido and "Igor" not in pedido and "@" not in pedido
    assert "no text" in pedido.lower() and "no people" in pedido.lower() and "no logos" in pedido.lower()
    assert "clipboard" in pedido and "speech bubbles" in pedido and "grade 9" in pedido


def test_cada_ano_tem_cor_e_cena_proprias():
    def pedido(titulo):
        return pedido_da_capa(Book(title=titulo))

    lp3, mt3, mt8 = (
        pedido(t) for t in ("Livreto de Língua Portuguesa · 3º ano", "Livreto de Matemática · 3º ano", "Livreto de Matemática · 8º ano")
    )
    assert "#be185d" in lp3 and "#be185d" in mt3 and "#4d7c0f" in mt8
    assert "storybook" in lp3 and "garden" in mt3 and "bridge" in mt8
    assert "treasure map" in pedido("Questões e resoluções · Língua Portuguesa 5º ano")
    assert len({c[1] for c in modulo.CORES_DO_ANO.values()}) == 9
    # Sem ano, a cor é a da casa; o título nunca vai no pedido.
    assert "#1d4ed8" in pedido("Um livro qualquer") and "Um livro" not in pedido("Um livro qualquer")


def test_falha_do_modelo_nao_deixa_arquivo(acervo_do_admin, monkeypatch):
    async def quebra(prompt, **_):
        raise RuntimeError("sem saldo")

    import deeptutor.services.config.provider_runtime as runtime
    import deeptutor.services.imagegen as imagegen

    monkeypatch.setattr(imagegen, "generate_image", quebra)
    monkeypatch.setattr(runtime, "resolve_imagegen_runtime_config", lambda **_: SimpleNamespace(model="gpt-image-2"))
    book = _livro()
    with pytest.raises(CapaFalhou, match="sem saldo"):
        asyncio.run(gerar_capa(book.id))
    assert list(acervo_do_admin.book_root(book.id).glob("capa*")) == []
    assert list(acervo_do_admin.book_root(book.id).glob(".capa-*")) == []
    assert "edutrilha_capa" not in acervo_do_admin.load_book(book.id).metadata


def test_rotas_da_capa(tutor, pedidos):  # noqa: F811
    book = _livro()
    professor = _professor(tutor)
    assert professor.post(f"{BASE}/{book.id}/capa").status_code == 403
    assert professor.delete(f"{BASE}/{book.id}/capa").status_code == 403
    admin = _admin()
    assert admin.get(f"{BASE}/{book.id}/capa").status_code == 404  # ainda sem capa
    gerada = admin.post(f"{BASE}/{book.id}/capa")
    assert gerada.status_code == 200, gerada.text
    assert gerada.json()["capa"]["versao"] == 1
    imagem = admin.get(f"{BASE}/{book.id}/capa?v=1")
    assert imagem.status_code == 200 and imagem.headers["content-type"] == "image/webp"
    assert "immutable" in imagem.headers["cache-control"]
    # Professor sem o livro compartilhado não vê a capa.
    assert professor.get(f"{BASE}/{book.id}/capa").status_code == 404
    assert admin.post(f"{BASE}/bk_naoexiste/capa").status_code == 404
    gerando = _livro(status=BookStatus.COMPILING)
    assert admin.post(f"{BASE}/{gerando.id}/capa").status_code == 409
    assert admin.delete(f"{BASE}/{book.id}/capa").json() == {"apagada": True}
    assert admin.get(f"{BASE}/{book.id}/capa").status_code == 404

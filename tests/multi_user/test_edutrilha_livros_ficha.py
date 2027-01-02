"""Ficha do livro (specs/20261228-1540-vitrine-dos-livros, tarefas 1 e 2): regra, rota só do admin e manifesto."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from deeptutor.book.models import Book, BookStatus
from deeptutor.book.storage import BookStorage
from deeptutor.edutrilha.livros import ficha as modulo
from deeptutor.edutrilha.livros.ficha import Ficha, LivroGerando, LivroNaoEncontrado, gravar_ficha
from deeptutor.multi_user.paths import get_admin_path_service
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401

BASE = "/api/edutrilha/livros"


def _acervo() -> BookStorage:
    return BookStorage(path_service=get_admin_path_service())


def _livro(status: BookStatus = BookStatus.READY, **metadata) -> Book:
    book = Book(title="Questões e resoluções · MT 9º ano", status=status, updated_at=111.0, revision=3, metadata=metadata)
    _acervo().save_book(book)
    return book


@pytest.fixture
def acervo_do_admin(mu_isolated_root, monkeypatch):
    # Fora de uma requisição, "o próprio acervo" não é o do admin; a regra cai no acervo do admin.
    monkeypatch.setattr(modulo, "get_book_storage", lambda: BookStorage(path_service=get_admin_path_service()))
    return _acervo()


def test_grava_e_le_de_volta_sem_mexer_no_resto(acervo_do_admin):
    book = _livro(edutrilha_livro_montado="questoes-mt-9ano")
    dados = gravar_ficha(book.id, Ficha(autor="  Ana   Lima ", revisor="Igor Souza, Bia", tipo="questoes", componente="MT", ano="9º"))
    assert dados == {"autor": "Ana Lima", "revisor": "Igor Souza, Bia", "tipo": "questoes", "componente": "MT", "ano": "9º"}
    salvo = acervo_do_admin.load_book(book.id)
    assert salvo.metadata["edutrilha_ficha"] == dados
    assert salvo.metadata["edutrilha_livro_montado"] == "questoes-mt-9ano"
    assert salvo.updated_at == 111.0 and salvo.revision == 3 and salvo.title == book.title


def test_campo_vazio_some_e_ficha_vazia_apaga_a_chave(acervo_do_admin):
    book = _livro(edutrilha_ficha={"autor": "Ana", "revisor": "Igor"})
    assert gravar_ficha(book.id, Ficha(autor="Ana")) == {"autor": "Ana"}
    assert acervo_do_admin.load_book(book.id).metadata["edutrilha_ficha"] == {"autor": "Ana"}
    assert gravar_ficha(book.id, Ficha()) == {}
    assert "edutrilha_ficha" not in acervo_do_admin.load_book(book.id).metadata


@pytest.mark.parametrize(
    "campos",
    [{"lancamento": "02/01/2027"}, {"lancamento": "2027-02-30"}, {"palavras_chave": "a" * 301}, {"tipo": "romance"}, {"componente": "CI"}, {"ano": "x" * 13}, {"autor": "a" * 161}, {"outro": "y"}],
)
def test_valores_invalidos_recusados(campos):
    with pytest.raises(ValidationError):
        Ficha(**campos)


def test_edicao_lancamento_e_palavras_chave(acervo_do_admin):
    book = _livro()
    dados = gravar_ficha(book.id, Ficha(edicao=" 1ª ", lancamento="2027-01-02", palavras_chave="leitura,  sílabas ,, Leitura"))
    assert dados == {"edicao": "1ª", "lancamento": "2027-01-02", "palavras_chave": "leitura, sílabas"}


def test_salvar_a_ficha_logo_depois_de_publicar_nao_apaga_a_data(acervo_do_admin, monkeypatch):
    """A tela aberta antes de publicar ainda tem a data vazia (02/01: 16 livros ficaram sem lançamento)."""
    from deeptutor.edutrilha.livros import publicacao

    book = _livro(edutrilha_ficha={"autor": "Ana"})
    modulo.marcar_lancamento(acervo_do_admin, book.id)
    monkeypatch.setattr(publicacao, "publicados", lambda: {book.id: {}})
    assert len(gravar_ficha(book.id, Ficha(autor="Ana"))["lancamento"]) == 10
    assert gravar_ficha(book.id, Ficha(lancamento="2026-12-28"))["lancamento"] == "2026-12-28"  # trocar continua valendo
    monkeypatch.setattr(publicacao, "publicados", lambda: {})
    assert "lancamento" not in gravar_ficha(book.id, Ficha(autor="Ana"))  # não publicado: pode limpar


def test_publicar_marca_o_lancamento_uma_vez(acervo_do_admin):
    book = _livro(edutrilha_ficha={"autor": "Ana"})
    modulo.marcar_lancamento(acervo_do_admin, book.id)
    ficha = acervo_do_admin.load_book(book.id).metadata["edutrilha_ficha"]
    assert ficha["autor"] == "Ana" and len(ficha["lancamento"]) == 10
    gravar_ficha(book.id, Ficha(lancamento="2026-12-28"))
    modulo.marcar_lancamento(acervo_do_admin, book.id)
    salvo = acervo_do_admin.load_book(book.id)
    assert salvo.metadata["edutrilha_ficha"] == {"lancamento": "2026-12-28"}
    assert salvo.updated_at == 111.0 and salvo.revision == 3


def test_livro_gerando_e_livro_inexistente(acervo_do_admin):
    book = _livro(status=BookStatus.COMPILING)
    with pytest.raises(LivroGerando):
        gravar_ficha(book.id, Ficha(autor="Ana"))
    assert "edutrilha_ficha" not in acervo_do_admin.load_book(book.id).metadata
    with pytest.raises(LivroNaoEncontrado):
        gravar_ficha("bk_naoexiste", Ficha(autor="Ana"))


def test_rota_so_do_admin(tutor):  # noqa: F811
    book = _livro()
    corpo = {"autor": "Ana Lima", "tipo": "serie", "componente": "LP", "ano": "9º"}
    assert _professor(tutor).put(f"{BASE}/{book.id}/ficha", json=corpo).status_code == 403
    admin = _admin()
    resposta = admin.put(f"{BASE}/{book.id}/ficha", json=corpo)
    assert resposta.status_code == 200, resposta.text
    assert resposta.json() == {"ficha": corpo}
    assert admin.put(f"{BASE}/bk_naoexiste/ficha", json=corpo).status_code == 404
    assert admin.put(f"{BASE}/{book.id}/ficha", json={"tipo": "romance"}).status_code == 422
    gerando = _livro(status=BookStatus.COMPILING)
    assert admin.put(f"{BASE}/{gerando.id}/ficha", json=corpo).status_code == 409
    # A lista de livros já devolve a ficha no metadata, sem mudança nas rotas do upstream.
    livros = admin.get("/api/books").json()["books"]
    assert next(b for b in livros if b["id"] == book.id)["metadata"]["edutrilha_ficha"] == corpo


def test_rota_registrada_no_manifesto():
    manifesto = json.loads(Path("deeptutor/modules/manifests/server.json").read_text(encoding="utf-8"))
    rotas = {r["reference"]: r.get("options", {}).get("prefix") for r in manifesto["routes"]}
    assert rotas["deeptutor.edutrilha.livros.api:router"] == BASE


# ─── Título do livro (spec 20261228-0008, a pedido em 28/12) ───


def test_titulo_grava_no_livro_sem_mexer_no_conteudo(acervo_do_admin):
    book = _livro()
    assert modulo.gravar_titulo(book.id, "  Matemática   no 9º ano ") == "Matemática no 9º ano"
    salvo = acervo_do_admin.load_book(book.id)
    assert salvo.title == "Matemática no 9º ano"
    assert salvo.updated_at == 111.0 and salvo.revision == 3
    for ruim in ("ab", "x" * 201, "   "):
        with pytest.raises(modulo.TituloInvalido):
            modulo.gravar_titulo(book.id, ruim)
    gerando = _livro(status=BookStatus.COMPILING)
    with pytest.raises(LivroGerando):
        modulo.gravar_titulo(gerando.id, "Outro título")


def test_rota_do_titulo_so_do_admin(tutor):  # noqa: F811
    book = _livro()
    corpo = {"titulo": "Matemática no 9º ano"}
    assert _professor(tutor).put(f"{BASE}/{book.id}/titulo", json=corpo).status_code == 403
    admin = _admin()
    resposta = admin.put(f"{BASE}/{book.id}/titulo", json=corpo)
    assert resposta.status_code == 200, resposta.text
    assert resposta.json() == corpo
    assert admin.put(f"{BASE}/{book.id}/titulo", json={"titulo": "ab"}).status_code == 422
    assert admin.put(f"{BASE}/bk_naoexiste/titulo", json=corpo).status_code == 404
    livros = admin.get("/api/books").json()["books"]
    assert next(b for b in livros if b["id"] == book.id)["title"] == corpo["titulo"]


def test_livreto_e_um_tipo_da_ficha_e_da_capa():
    """specs/20270102-1141, D4."""
    from deeptutor.edutrilha.livros.capa import assunto_do_livro

    assert Ficha(tipo="livreto").limpa() == {"tipo": "livreto"}
    assert assunto_do_livro(Book(title="Livreto de Matemática · 4º ano")).tipo == "livreto"
    assert assunto_do_livro(Book(title="Matemática 5º ano")).tipo == "serie"

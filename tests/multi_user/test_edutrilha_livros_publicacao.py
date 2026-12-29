"""Livros publicados pela equipe (specs/20261228-0008-livros-publicados, tarefas 1–3). Nenhuma chamada de IA."""

from __future__ import annotations

from pathlib import Path

import pytest

from deeptutor.book.models import Block, BlockStatus, BlockType, Book, BookStatus, Chapter, Page, PageStatus, Spine
from deeptutor.book.storage import BookStorage
from deeptutor.edutrilha.livros import publicacao
from deeptutor.multi_user import identity
from deeptutor.multi_user.book_permission import permission_for_user
from deeptutor.multi_user.models import CurrentUser, UserScope
from deeptutor.multi_user.paths import get_admin_path_service
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import _ok, _sign_in, tutor  # noqa: F401

BASE = "/api/edutrilha/livros"


def _acervo() -> BookStorage:
    return BookStorage(path_service=get_admin_path_service())


def _livro(*, paginas: int = 2, status_pagina: PageStatus = PageStatus.READY, falta: int = 0, bloco_com_erro=False):
    """Um livro do admin com ``paginas`` páginas gravadas e ``falta`` páginas só no sumário."""
    acervo = _acervo()
    book = Book(title="Matemática 9º", status=BookStatus.READY)
    acervo.save_book(book)
    ids = [f"pg_{book.id[-6:]}{i}" for i in range(paginas + falta)]
    acervo.save_spine(Spine(book_id=book.id, chapters=[Chapter(title="Cap. 1", page_ids=ids)]))
    for i, pid in enumerate(ids[:paginas]):
        estado = BlockStatus.ERROR if (bloco_com_erro and i == 0) else BlockStatus.READY
        bloco = Block(type=BlockType.TEXT, status=estado, payload={"body": "texto"})
        acervo.save_page(Page(id=pid, book_id=book.id, chapter_id="ch", title=f"P{i}", status=status_pagina, blocks=[bloco]))
    return book


def _conta(perfil: str | None, uid: str = "u_prof") -> CurrentUser:
    users = identity.load_users()
    registro = {"id": uid, "role": "user", "hash": "x", "disabled": False}
    if perfil:
        registro |= {"edutrilha_id": f"et-{uid}", "edutrilha_role": perfil}
    users[f"{uid}@escola.br"] = registro
    identity._write_users(users)
    return CurrentUser(id=uid, username=f"{uid}@escola.br", role="user", scope=UserScope(kind="user", user_id=uid, root=Path("/tmp") / uid))


# --- livro pronto (R2) ---------------------------------------------------------------------------------------------


def test_motivo_de_nao_pronto(mu_isolated_root):
    assert publicacao.motivo_de_nao_pronto(_livro().id) == ""
    assert publicacao.motivo_de_nao_pronto(_livro(falta=2).id) == "2 páginas por gerar."
    assert publicacao.motivo_de_nao_pronto(_livro(status_pagina=PageStatus.PARTIAL).id) == "2 páginas por gerar."
    assert "1 página com bloco com erro" in publicacao.motivo_de_nao_pronto(_livro(bloco_com_erro=True).id)
    gerando = _livro()
    gerando.status = BookStatus.COMPILING
    _acervo().save_book(gerando)
    assert "não está pronto" in publicacao.motivo_de_nao_pronto(gerando.id)


# --- permissão por perfil (D2) -------------------------------------------------------------------------------------


@pytest.mark.parametrize("perfil", ["DOCENTE", "GESTOR_ESCOLAR", "GESTOR_REDE"])
def test_professor_e_gestores_leem_so_o_publicado_e_pronto(mu_isolated_root, perfil):
    publicado, copiado, nao_pronto = _livro(), _livro(), _livro()
    publicacao.publicar(publicado.id, True)
    publicacao._grava({**publicacao.publicados(), nao_pronto.id: {}})  # publicado e depois saiu de pronto
    nao_pronto.status = BookStatus.COMPILING
    _acervo().save_book(nao_pronto)
    p = permission_for_user(_conta(perfil))
    assert p.create is False and p.default == "none"
    assert p.books_dict() == {publicado.id: "read"}
    assert p.level_for(copiado.id) == "none"


def test_aluno_nao_le_nada_e_conta_sem_perfil_segue_o_cadastro(mu_isolated_root):
    livro = _livro()
    publicacao.publicar(livro.id, True)
    aluno = permission_for_user(_conta("ALUNO", "u_aluno"))
    assert aluno.create is False and aluno.books == () and aluno.default == "none"
    assert publicacao.permissao_do_perfil(_conta(None, "u_solta")) is None


def test_publicar_e_despublicar(mu_isolated_root):
    livro = _livro()
    assert publicacao.publicar(livro.id, True) == {"book_id": livro.id, "publicado": True}
    assert livro.id in publicacao.publicados()
    publicacao.publicar(livro.id, False)
    assert publicacao.publicados() == {}
    with pytest.raises(publicacao.LivroNaoPronto):
        publicacao.publicar(_livro(falta=1).id, True)
    with pytest.raises(LookupError):
        publicacao.publicar("bk_naoexiste", True)


def test_arquivo_estragado_vale_como_nenhum(mu_isolated_root):
    caminho = get_admin_path_service().get_settings_dir() / publicacao.ARQUIVO
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text("{não é json", encoding="utf-8")
    assert publicacao.publicados() == {}


# --- rotas (D3) e o professor pela API -----------------------------------------------------------------------------


def test_rotas_e_professor_pela_api(tutor):  # noqa: F811
    publicado, escondido, incompleto = _livro(), _livro(), _livro(falta=1)
    professor = _professor(tutor)
    admin = _admin()

    assert professor.put(f"{BASE}/{publicado.id}/publicacao", json={"publicado": True}).status_code == 403
    assert professor.get(f"{BASE}/publicados").status_code == 403
    assert admin.put(f"{BASE}/{publicado.id}/publicacao", json={"publicado": True}).status_code == 200
    recusa = admin.put(f"{BASE}/{incompleto.id}/publicacao", json={"publicado": True})
    assert recusa.status_code == 409 and "1 página por gerar" in recusa.json()["detail"]
    assert admin.put(f"{BASE}/bk_naoexiste/publicacao", json={"publicado": True}).status_code == 404
    assert admin.get(f"{BASE}/publicados").json() == {"livros": [publicado.id]}

    lista = professor.get("/api/books")
    assert lista.status_code == 200, lista.text
    assert [b["id"] for b in lista.json()["books"]] == [publicado.id]
    assert lista.json()["can_create"] is False
    assert professor.get(f"/api/books/{publicado.id}").status_code == 200
    assert professor.get(f"/api/books/{escondido.id}").status_code == 404
    criar = professor.post("/api/books", json={"user_intent": "um livro"})
    assert criar.status_code == 403
    pagina = _acervo().list_pages(publicado.id)[0]
    bloco = pagina.blocks[0]
    mexer = professor.post(
        "/api/books/regenerate-block", json={"book_id": publicado.id, "page_id": pagina.id, "block_id": bloco.id}
    )
    assert mexer.status_code in (403, 404)


def test_guarda_de_sync_da_chamada_no_upstream():
    fonte = Path("deeptutor/multi_user/book_permission.py").read_text(encoding="utf-8")
    assert "from deeptutor.edutrilha.livros.publicacao import permissao_do_perfil" in fonte
    assert "if (por_perfil := permissao_do_perfil(user)) is not None:" in fonte


# --- pergunta sobre a página (D5, tarefa 9) ------------------------------------------------------------------------


def test_pergunta_sobre_a_pagina_passa_pela_cota_do_professor(mu_isolated_root, monkeypatch):
    """O chat da página manda ``capability: "chat"`` com ``book_references``: o mesmo turno do chat, com a cota."""
    from deeptutor.edutrilha.cota import verificacao
    from deeptutor.multi_user import learning_access
    from deeptutor.multi_user.context import reset_current_user, set_current_user

    livro = _livro()
    publicacao.publicar(livro.id, True)
    conta = _conta("DOCENTE")
    vistos: list[dict] = []
    monkeypatch.setattr(verificacao, "verificar_turno", lambda policy, payload: vistos.append(payload))
    token = set_current_user(conta)
    try:
        turno = learning_access.apply_learning_policy(
            {"capability": "chat", "content": "O que é isso?", "book_references": [{"book_id": livro.id, "page_ids": []}]}
        )
    finally:
        reset_current_user(token)
    assert turno["capability"] == "chat"
    assert len(vistos) == 1 and vistos[0]["book_references"][0]["book_id"] == livro.id


def test_tutor_ve_a_pagina_do_livro_publicado(mu_isolated_root):
    """O contexto da pergunta sobre a página lê o livro do admin para quem pode ler; quem não pode continua sem nada."""
    from deeptutor.book.context import build_book_context
    from deeptutor.multi_user.context import reset_current_user, set_current_user

    publicado, escondido = _livro(), _livro()
    publicacao.publicar(publicado.id, True)
    pagina = _acervo().list_pages(publicado.id)[0]
    token = set_current_user(_conta("DOCENTE"))
    try:
        visto = build_book_context([{"book_id": publicado.id, "page_ids": [pagina.id]}])
        negado = build_book_context([{"book_id": escondido.id, "page_ids": []}])
    finally:
        reset_current_user(token)
    assert "texto" in visto.text and not visto.warnings
    assert negado.text == "" and negado.warnings == [f"book_not_found:{escondido.id}"]


def test_guarda_de_sync_do_contexto_da_pagina():
    fonte = Path("deeptutor/book/context.py").read_text(encoding="utf-8")
    assert "from deeptutor.edutrilha.livros.publicacao import acervo_compartilhado" in fonte
    assert "if book is None and storage is None:" in fonte


# --- prévia do admin no "ver como" (pedido de 28/12) ----------------------------------------------------------------


@pytest.mark.parametrize("modo", ["rede", "pessoa"])
def test_admin_no_ver_como_le_como_o_perfil_visto(tutor, monkeypatch, modo):  # noqa: F811
    from deeptutor.edutrilha import ver_como

    publicado, escondido = _livro(), _livro()
    publicacao.publicar(publicado.id, True)
    admin = _admin()
    if modo == "rede":
        monkeypatch.setattr(ver_como, "rede_vista", lambda _id: "rede-1")
        monkeypatch.setattr(ver_como, "pessoa_vista", lambda _id: None)
    else:
        _conta("DOCENTE", "u_vista")
        monkeypatch.setattr(ver_como, "pessoa_vista", lambda _id: "u_vista")

    lista = admin.get("/api/books").json()
    assert [b["id"] for b in lista["books"]] == [publicado.id]
    assert lista["can_create"] is False
    livro = admin.get(f"/api/books/{publicado.id}").json()
    assert livro["book"]["can_edit"] is False
    assert admin.get(f"/api/books/{escondido.id}").status_code == 404
    pagina = _acervo().list_pages(publicado.id)[0]
    mexer = admin.post(
        "/api/books/regenerate-block",
        json={"book_id": publicado.id, "page_id": pagina.id, "block_id": pagina.blocks[0].id},
    )
    assert mexer.status_code in (403, 404)


def test_admin_fora_da_previa_continua_com_tudo(tutor):  # noqa: F811
    publicado, escondido = _livro(), _livro()
    publicacao.publicar(publicado.id, True)
    lista = _admin().get("/api/books").json()
    assert {publicado.id, escondido.id} <= {b["id"] for b in lista["books"]}
    assert lista["can_create"] is True


def test_guarda_de_sync_da_previa_no_book_access():
    fonte = Path("deeptutor/multi_user/book_access.py").read_text(encoding="utf-8")
    assert "from deeptutor.edutrilha.livros.publicacao import permissao_da_previa" in fonte
    assert fonte.count("_previa_do_admin(") >= 4

"""Livros publicados pela equipe (specs/20261228-0008-livros-publicados, D2 e D3).

- Quem tem perfil do EduTrilha não segue o cadastro conta por conta: professor e gestores leem só os livros
  **publicados e prontos** do admin e não criam livro; o aluno não lê nenhum (R1, R2, R5).
- A lista dos publicados mora num arquivo à parte (``data/user/settings/edutrilha_livros_publicados.json``), e não no
  ``metadata`` do livro: copiar a pasta de um livro para outro ambiente nunca o publica sozinho.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from deeptutor.book.storage import BookStorage
from deeptutor.multi_user.book_permission import BookPermission
from deeptutor.multi_user.paths import get_admin_path_service

ARQUIVO = "edutrilha_livros_publicados.json"
PERFIS_QUE_LEEM = frozenset({"DOCENTE", "GESTOR_ESCOLAR", "GESTOR_REDE"})
SEM_LIVROS = BookPermission(create=False, default="none")


class LivroNaoPronto(RuntimeError):
    """O livro ainda tem página por gerar ou com erro: não pode ser publicado."""


def _acervo_do_admin() -> BookStorage:
    return BookStorage(path_service=get_admin_path_service())


def _caminho() -> Path:
    return get_admin_path_service().get_settings_dir() / ARQUIVO


def publicados() -> dict[str, dict[str, Any]]:
    """Os livros publicados: ``{id: {"publicado_em": ...}}``. Arquivo ausente ou estragado vale como nenhum."""
    try:
        bruto = json.loads(_caminho().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    livros = bruto.get("livros") if isinstance(bruto, dict) else None
    if not isinstance(livros, dict):
        return {}
    return {str(k): (v if isinstance(v, dict) else {}) for k, v in livros.items() if str(k).strip()}


def _grava(livros: dict[str, dict[str, Any]]) -> None:
    destino = _caminho()
    destino.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".publicados-", suffix=".tmp", dir=destino.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"livros": livros}, f, ensure_ascii=False, indent=2)
        os.replace(tmp, destino)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


# --- livro pronto (R2) ----------------------------------------------------------------------------------------------

_cache_pronto: dict[str, tuple[tuple[int, ...], str]] = {}


def _marca(raiz: Path) -> tuple[int, ...]:
    """Muda quando o livro muda: o manifesto é regravado a cada edição e a pasta das páginas a cada página gravada."""
    marca: list[int] = []
    for alvo in (raiz / "manifest.json", raiz / "spine.json", raiz / "pages"):
        try:
            info = alvo.stat()
            marca += [info.st_mtime_ns, info.st_size, info.st_ino]
        except OSError:
            marca += [-1, -1, -1]
    return tuple(marca)


def motivo_de_nao_pronto(book_id: str, acervo: BookStorage | None = None) -> str:
    """Vazio quando o livro está pronto; senão, o motivo em português ("2 páginas por gerar")."""
    acervo = acervo or _acervo_do_admin()
    raiz = acervo.book_root(book_id)
    marca = _marca(raiz)
    guardado = _cache_pronto.get(book_id)
    if guardado and guardado[0] == marca:
        return guardado[1]
    motivo = _calcula_motivo(acervo, book_id)
    _cache_pronto[book_id] = (marca, motivo)
    return motivo


def _calcula_motivo(acervo: BookStorage, book_id: str) -> str:
    book = acervo.load_book(book_id)
    if book is None:
        return "Livro não encontrado."
    status = getattr(book.status, "value", book.status)
    if status != "ready":
        return f"O livro não está pronto (estado: {status})."
    spine = acervo.load_spine(book_id)
    esperadas = {pid for ch in (spine.chapters if spine else []) for pid in (ch.page_ids or [])}
    paginas = {p.id: p for p in acervo.list_pages(book_id)}
    por_gerar = len(esperadas - set(paginas))
    com_erro = 0
    for pagina in paginas.values():
        if getattr(pagina.status, "value", pagina.status) != "ready":
            por_gerar += 1
            continue
        if any(getattr(b.status, "value", b.status) not in ("ready", None, "") for b in pagina.blocks):
            com_erro += 1
    partes = []
    if por_gerar:
        partes.append(f"{por_gerar} página{'s' if por_gerar > 1 else ''} por gerar")
    if com_erro:
        partes.append(f"{com_erro} página{'s' if com_erro > 1 else ''} com bloco com erro")
    if not paginas and not partes:
        partes.append("nenhuma página")
    return ", ".join(partes).capitalize() + "." if partes else ""


# --- permissão por perfil (D2) --------------------------------------------------------------------------------------


def permissao_do_perfil(user: Any) -> BookPermission | None:
    """A permissão de livro de quem tem perfil do EduTrilha; ``None`` para as outras contas (seguem o upstream)."""
    if getattr(user, "is_admin", False):
        return None
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    perfil = perfil_da_conta(user.id)
    return None if perfil is None else permissao_para(perfil)


def permissao_da_previa(user: Any) -> BookPermission | None:
    """O administrador no "ver como" (pessoa ou rede) vê os livros como o perfil visto: só leitura dos publicados.

    ``None`` fora da prévia (o administrador segue com tudo). Chamada por ``multi_user/book_access.py``.
    """
    if not getattr(user, "is_admin", False):
        return None
    from deeptutor.edutrilha import ver_como
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    try:
        vista = ver_como.pessoa_vista(user.id)
        if vista:
            return permissao_para(perfil_da_conta(vista) or "DOCENTE")
        if ver_como.rede_vista(user.id):
            return permissao_para("GESTOR_REDE")
    except Exception:
        return None
    return None


def permissao_para(perfil: str) -> BookPermission:
    """Professor e gestores: leem os publicados e prontos, sem criar. Aluno (e perfil desconhecido): nada."""
    if perfil not in PERFIS_QUE_LEEM:
        return SEM_LIVROS
    acervo = _acervo_do_admin()
    livros = tuple(
        (book_id, "read")
        for book_id in sorted(publicados())
        if acervo.book_exists(book_id) and not motivo_de_nao_pronto(book_id, acervo)
    )
    return BookPermission(create=False, default="none", books=livros)


# --- publicar e despublicar (D3) ------------------------------------------------------------------------------------


def publicar(book_id: str, publicado: bool) -> dict[str, Any]:
    """Liga ou desliga a publicação. Publicar livro que não está pronto levanta ``LivroNaoPronto``."""
    acervo = _acervo_do_admin()
    if not acervo.book_exists(book_id):
        raise LookupError(book_id)
    livros = publicados()
    if publicado:
        motivo = motivo_de_nao_pronto(book_id, acervo)
        if motivo:
            raise LivroNaoPronto(motivo)
        livros[book_id] = {"publicado_em": livros.get(book_id, {}).get("publicado_em") or time.time()}
    else:
        livros.pop(book_id, None)
    _grava(livros)
    if publicado:
        from deeptutor.edutrilha.livros.ficha import marcar_lancamento

        marcar_lancamento(acervo, book_id)
    return {"book_id": book_id, "publicado": publicado}


# --- contexto da página (D5) ----------------------------------------------------------------------------------------


def acervo_compartilhado(book_id: str) -> BookStorage | None:
    """O acervo do livro do admin que a conta pode ler; ``None`` se ela não pode (a mesma regra do leitor).

    Usado pelo contexto do chat da página (``book/context.py``): sem isto, quem lê um livro publicado perguntava e o
    tutor respondia sem ver a página.
    """
    from deeptutor.multi_user.book_access import resolve_book

    try:
        resolvido = resolve_book(book_id)
    except Exception:
        return None
    if resolvido is None or resolvido.source != "shared":
        return None
    return resolvido.engine.storage

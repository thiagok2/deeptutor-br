"""Título da conversa pelo objetivo da pessoa, refeito no decorrer (spec 20270101-2353).

O upstream dá o título uma vez, depois da primeira resposta. Aqui ele é refeito depois da 3ª, da 6ª e da 10ª pergunta,
e depois a cada 5, para que o título do fim diga o objetivo da conversa inteira e a conversa seja fácil de achar.

Título dado à mão nunca é trocado. O registro por conta (``user/edutrilha/titulos.json``) guarda o último título
automático de cada sessão: se o título atual é outro, a pessoa renomeou, e o dela fica.

    python -m deeptutor.edutrilha.titulos renomear --conta u_...   # plano: quantas e quais, sem IA
    python -m deeptutor.edutrilha.titulos renomear --todas --aplicar
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
from pathlib import Path
import sys
from typing import Any

logger = logging.getLogger(__name__)

MARCADOR = "New conversation"  # título com que toda conversa nasce (upstream)
REGISTRO = "titulos.json"
_PRIMEIRAS = (3, 6, 10)
_DEPOIS_A_CADA = 5

_SISTEMA = (
    "Você dá títulos a conversas de professores e gestores da educação com o Tutor. "
    "Regra principal: o título nunca traz nome de pessoa (aluno, professor ou qualquer outra), nem quando a conversa "
    "é sobre uma pessoa só; diga aluno, aluna, a turma ou o papel. Errado: \"Plano para Yasmin no 5º Ano B\"; "
    "certo: \"Plano para uma aluna do 5º Ano B\". O título diz o objetivo da pessoa "
    "na conversa: o que ela quer fazer, decidir ou entender. Comece pelo assunto concreto (documento, meta, turma, "
    "tema), nunca por verbo genérico (Entender, Analisar, Discutir), e nomeie o documento ou o lugar quando houver; se a pergunta for vaga, use o documento ou o assunto que a "
    "resposta do Tutor nomeia. "
    "Exemplos: \"Metas de alfabetização do PME 2015 de Maceió\", \"Prioridades da educação infantil no novo PME\". "
    "Português do Brasil, 4 a 8 palavras. Responda só o título, sem aspas, sem markdown e sem ponto final."
)


# Linha somada ao prompt do título do primeiro turno (upstream, title_service.py).
LINHA_SEM_NOME = (
    " Never include a person's name (student, teacher or anyone else) in the title;"
    " say aluno, aluna, the class or the role instead."
)


def linha_sem_nome() -> str:
    return LINHA_SEM_NOME


# --- regra -------------------------------------------------------------------------------------------------------


def quando_renomear(perguntas: int) -> bool:
    """Depois da 3ª, da 6ª e da 10ª pergunta, e depois a cada 5 (15, 20…)."""
    if perguntas in _PRIMEIRAS:
        return True
    return perguntas > _PRIMEIRAS[-1] and perguntas % _DEPOIS_A_CADA == 0


def _texto_da_pessoa(conteudo: str) -> str:
    """Pergunta sem o trecho citado (``> …``) que a Escrita com IA e a leitura põem na frente."""
    linhas = [l for l in str(conteudo or "").strip().split("\n") if not l.startswith(">")]
    return "\n".join(linhas).strip()


def _corta(texto: str, limite: int) -> str:
    plano = " ".join(str(texto or "").split())
    return plano if len(plano) <= limite else plano[: limite - 1] + "…"


def pedido(mensagens: list[dict[str, Any]]) -> str:
    """Texto enviado ao modelo: as perguntas da pessoa (as 8 últimas) e a última resposta, cortadas."""
    perguntas = [_texto_da_pessoa(m.get("content")) for m in mensagens if m.get("role") == "user"]
    perguntas = [p for p in perguntas if p][-8:]
    resposta = next((str(m.get("content") or "") for m in reversed(mensagens) if m.get("role") == "assistant"), "")
    linhas = ["Perguntas da pessoa, em ordem:"] + [f"- {_corta(p, 300)}" for p in perguntas]
    linhas += ["", "Última resposta do Tutor (início):", _corta(resposta, 800), "", "Título pelo objetivo:"]
    return "\n".join(linhas)


def perguntas_da_conversa(mensagens: list[dict[str, Any]]) -> int:
    return sum(1 for m in mensagens if m.get("role") == "user" and _texto_da_pessoa(m.get("content")))


async def titulo_pelo_objetivo(mensagens: list[dict[str, Any]]) -> str:
    """Uma chamada curta no modelo de títulos (o mesmo escopo do upstream). Vazio se falhar."""
    from deeptutor.services.llm import stream as llm_stream
    from deeptutor.services.model_selection.tasks import TaskKind, task_llm_scope
    from deeptutor.services.session._turn_runtime_shared import _looks_like_error_payload, _sanitize_session_title

    async def _coletar() -> str:
        partes: list[str] = []
        async for pedaco in llm_stream(prompt=pedido(mensagens), system_prompt=_SISTEMA, temperature=0.3, max_tokens=80):
            partes.append(pedaco)
        return "".join(partes)

    try:
        with task_llm_scope(TaskKind.SESSION_TITLE):
            bruto = await asyncio.wait_for(_coletar(), timeout=20.0)
    except Exception:
        logger.info("títulos: chamada ao modelo falhou", exc_info=True)
        return ""
    if _looks_like_error_payload(bruto):
        return ""
    return _sanitize_session_title(bruto)


# --- registro por conta ------------------------------------------------------------------------------------------


def _caminho() -> Path:
    from deeptutor.services.path_service import get_path_service

    return get_path_service().get_user_root() / "edutrilha" / REGISTRO


def ler_registro() -> dict[str, str]:
    caminho = _caminho()
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() else {}
    except (OSError, ValueError):
        return {}
    return {str(k): str(v) for k, v in dados.items()} if isinstance(dados, dict) else {}


def _guardar(sessao: str, titulo: str) -> None:
    dados = ler_registro()
    dados[sessao] = titulo
    caminho = _caminho()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    tmp = caminho.with_suffix(".tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(caminho)


async def _gravar(loja, sessao: str, titulo: str) -> None:
    """Grava na sessão, na lista da Leitura imersiva e no registro."""
    await loja.update_session_title(sessao, titulo)
    try:
        from deeptutor.reading.catalog_store import ReadingCatalogStore

        await asyncio.to_thread(ReadingCatalogStore().retitle_session, sessao, titulo)
    except Exception:
        logger.debug("títulos: lista da leitura não atualizada", exc_info=True)
    _guardar(sessao, titulo)


# --- no turno ----------------------------------------------------------------------------------------------------


async def decidir(loja, sessao: str) -> tuple[list[dict[str, Any]], bool]:
    """(mensagens, renomear agora). No 1º turno, guarda o título que o upstream acabou de dar como automático."""
    conversa = await loja.get_session(sessao)
    if not conversa:
        return [], False
    atual = str(conversa.get("title") or "").strip()
    mensagens = await loja.get_messages(sessao)
    n = perguntas_da_conversa(mensagens)
    registro = ler_registro()
    if n <= 1:
        if atual and atual != MARCADOR and sessao not in registro:
            _guardar(sessao, atual)
        return mensagens, False
    if not quando_renomear(n):
        return mensagens, False
    # Sem registro (conversa anterior a esta spec) ou título à mão: não mexe.
    return mensagens, bool(atual) and registro.get(sessao) == atual


async def depois_do_turno(runtime: Any, execution: Any, sessao: str) -> None:
    """Chamado pelo executor depois do título do upstream. Falha aberta: nunca derruba o turno."""
    try:
        loja = runtime.store
        mensagens, renomear = await decidir(loja, sessao)
        if not renomear:
            return
        titulo = await titulo_pelo_objetivo(mensagens)
        if not titulo:
            return
        await _gravar(loja, sessao, titulo)
        from deeptutor.core.stream import StreamEvent, StreamEventType

        await runtime._publish_live_event(
            execution,
            StreamEvent(
                type=StreamEventType.SESSION_META,
                source="turn_runtime",
                stage="title",
                content=titulo,
                metadata={"title": titulo, "session_id": sessao},
            ),
        )
    except Exception:
        logger.info("títulos: renomeação no turno falhou", exc_info=True)


# --- conversas anteriores (R4) -----------------------------------------------------------------------------------


def _sessoes_de_exemplo() -> set[str]:
    from deeptutor.edutrilha.exemplos.semear import ler_registro as exemplos

    ids: set[str] = set()
    for registro in exemplos().values():
        if isinstance(registro, dict):
            ids.update(str(v) for v in (registro.get("conversas") or {}).values())
    return ids


async def renomear_conta(conta_id: str, *, aplicar: bool, admin: bool = False) -> list[tuple[str, str, str]]:
    """``[(sessão, título atual, título novo)]``. Sem ``aplicar``, o novo fica vazio e nada chama o modelo."""
    from deeptutor.multi_user.models import CurrentUser
    from deeptutor.multi_user.paths import scope_for_user, user_context
    from deeptutor.services.session import get_session_store

    usuario = CurrentUser(
        id=conta_id, username=conta_id, role="admin" if admin else "user", scope=scope_for_user(conta_id, is_admin=admin)
    )
    saida: list[tuple[str, str, str]] = []
    with user_context(usuario, prepare_paths=True):
        loja = get_session_store()
        exemplos = _sessoes_de_exemplo()
        for resumo in await loja.list_sessions(limit=100_000):
            sessao = str(resumo.get("session_id") or resumo.get("id") or "")
            if not sessao or sessao in exemplos or int(resumo.get("message_count") or 0) < 2:
                continue
            atual = str(resumo.get("title") or "")
            novo = ""
            if aplicar:
                mensagens = await loja.get_messages(sessao)
                if not any(m.get("role") == "assistant" for m in mensagens) or not perguntas_da_conversa(mensagens):
                    continue
                novo = await titulo_pelo_objetivo(mensagens)
                if novo and novo != atual:
                    await _gravar(loja, sessao, novo)
                elif novo:
                    _guardar(sessao, novo)
            saida.append((sessao, atual, novo))
    return saida


def _contas(todas: bool, conta: str) -> list[tuple[str, bool]]:
    if not todas:
        return [(conta, False)]
    from deeptutor.multi_user.identity import load_users

    # Todos os admins dividem a mesma pasta (admin_scope): passa por ela uma vez só.
    contas: list[tuple[str, bool]] = []
    admin_visto = False
    for r in load_users().values():
        if not r.get("id"):
            continue
        admin = str(r.get("role") or "") == "admin"
        if admin and admin_visto:
            continue
        admin_visto = admin_visto or admin
        contas.append((str(r.get("id")), admin))
    return contas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Renomeia as conversas pelo objetivo (spec 20270101-2353).")
    sub = parser.add_subparsers(dest="comando", required=True)
    ren = sub.add_parser("renomear")
    grupo = ren.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--conta")
    grupo.add_argument("--todas", action="store_true")
    ren.add_argument("--aplicar", action="store_true")
    args = parser.parse_args(argv)

    total = 0
    for conta, admin in _contas(args.todas, args.conta or ""):
        linhas = asyncio.run(renomear_conta(conta, aplicar=args.aplicar, admin=admin))
        if not linhas:
            continue
        print(f"{conta}{' (admin)' if admin else ''}: {len(linhas)} conversa(s)")
        for sessao, atual, novo in linhas:
            print(f"  {sessao}  {atual!r}" + (f"  →  {novo!r}" if novo else ""))
        total += len(linhas)
    print(f"{'renomeadas' if args.aplicar else 'a renomear'}: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

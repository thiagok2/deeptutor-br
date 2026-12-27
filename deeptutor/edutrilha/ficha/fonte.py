"""Leitura da Ficha no Postgres do EduTrilha: somente leitura, com prazo curto e sem levantar erro.

A conexão vem de variáveis de ambiente (papel ``tutor_app`` em produção), de preferência por partes,
sem montar URL (a senha nunca precisa de codificação nem aparece em mensagem de erro):

    EDUTRILHA_DB_HOST, EDUTRILHA_DB_PORT, EDUTRILHA_DB_NAME, EDUTRILHA_DB_USER, EDUTRILHA_DB_PASSWORD

``EDUTRILHA_DATABASE_URL`` ainda vale como alternativa. Sem nenhuma, a Ficha fica desligada.
"""

from __future__ import annotations

import logging
import os
import time
from typing import Any

from deeptutor.edutrilha.ficha import consultas
from deeptutor.edutrilha.ficha.modelos import Escola, Faixa, Ficha, Turma

logger = logging.getLogger(__name__)

PRAZO_SEGUNDOS = 4


_PARTES = {
    "host": "EDUTRILHA_DB_HOST",
    "port": "EDUTRILHA_DB_PORT",
    "dbname": "EDUTRILHA_DB_NAME",
    "user": "EDUTRILHA_DB_USER",
    "password": "EDUTRILHA_DB_PASSWORD",
}


def conexao() -> dict[str, str] | str:
    """Argumentos de conexão (por partes) ou o URL; vazio quando a Ficha está desligada."""
    partes = {k: os.environ.get(v, "").strip() for k, v in _PARTES.items()}
    if partes["host"] and partes["user"] and partes["dbname"]:
        return {k: v for k, v in partes.items() if v}
    return os.environ.get("EDUTRILHA_DATABASE_URL", "").strip()


def url_do_banco() -> str:
    """Compatibilidade: verdadeiro (qualquer texto) quando há conexão configurada."""
    c = conexao()
    return "partes" if isinstance(c, dict) else c


def modo() -> str:
    """Sempre ``views``: o Tutor lê as views de contrato ``tutor_leitura.*`` (a exceção é o PEI, que lê a tabela direto)."""
    return "views"


def consultar(sql: str, argumentos: tuple[Any, ...] = ()) -> list[dict[str, Any]] | None:
    """Uma consulta de leitura, com prazo curto; ``None`` sem conexão ou em erro (nunca levanta).

    O erro é logado sem ``exc_info``: o erro de conexão pode repetir o URL (e a senha).
    """
    destino = conexao()
    if not destino:
        return None
    try:
        import psycopg

        partes = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**partes, connect_timeout=PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {PRAZO_SEGUNDOS * 1000}")
                cur.execute(sql, argumentos)
                colunas = [c.name for c in cur.description]
                return [dict(zip(colunas, linha, strict=True)) for linha in cur.fetchall()]
    except Exception as exc:
        logger.warning("banco do EduTrilha: consulta falhou (%s)", type(exc).__name__)
        return None


def _linhas(cur, nome: str, valores: list[str]) -> list[dict[str, Any]]:
    cur.execute(consultas.montar(nome, modo()), (valores,))
    colunas = [c.name for c in cur.description]
    return [dict(zip(colunas, linha, strict=True)) for linha in cur.fetchall()]


def montar_ficha(professor_id: str, escolas: list[dict], turmas: list[dict], faixas: list[dict]) -> Ficha | None:
    if not escolas and not turmas:
        return None
    base = escolas[0] if escolas else {}
    por_turma: dict[str, list[Faixa]] = {}
    for f in faixas:
        por_turma.setdefault(str(f["turma_id"]), []).append(
            Faixa(
                componente=str(f.get("componente") or ""),
                faixa=str(f.get("faixa") or ""),
                nome=str(f.get("nome_da_faixa") or ""),
                nivel_complexidade=f.get("nivel_complexidade"),
                quantidade=int(f.get("quantidade") or 0),
            )
        )
    return Ficha(
        professor_id=professor_id,
        nome_exibicao=str(base.get("nome_exibicao") or ""),
        cargo=str(base.get("cargo") or ""),
        especialidade=str(base.get("especialidade") or ""),
        demonstracao=bool(base.get("demonstracao")),
        escolas=tuple(
            Escola(
                escola_id=str(e["escola_id"]),
                nome=str(e.get("escola_nome") or ""),
                funcao=str(e.get("funcao") or ""),
                rede_id=str(e.get("rede_id") or ""),
                rede_nome=str(e.get("rede_nome") or ""),
            )
            for e in escolas
        ),
        turmas=tuple(
            Turma(
                turma_id=str(t["turma_id"]),
                nome=str(t.get("turma_nome") or ""),
                etapa=str(t.get("etapa") or ""),
                ano_escolar=str(t.get("ano_escolar") or ""),
                escola_id=str(t.get("escola_id") or ""),
                tipo_vinculo=str(t.get("tipo_vinculo") or ""),
                demonstracao=bool(t.get("demonstracao")),
                faixas=tuple(por_turma.get(str(t["turma_id"]), [])),
            )
            for t in turmas
        ),
        buscada_em=time.time(),
    )


def buscar(professor_id: str, *, url: str | None = None, **partes: str) -> Ficha | None:
    """Consulta o banco. ``None`` se a Ficha está desligada, o professor não tem dados ou algo falhou."""
    destino: dict[str, str] | str = partes or url or conexao()
    if not destino:
        return None
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {PRAZO_SEGUNDOS * 1000}")
                escolas = _linhas(cur, "professor_escolas", [professor_id])
                turmas = _linhas(cur, "professor_turmas", [professor_id])
                faixas = _linhas(cur, "turma_faixas", [str(t["turma_id"]) for t in turmas]) if turmas else []
        return montar_ficha(professor_id, escolas, turmas, faixas)
    except Exception as exc:
        # sem ``exc_info``: a mensagem de erro de conexão pode repetir o URL (e a senha)
        logger.warning("ficha: não consegui ler o banco do EduTrilha (%s)", type(exc).__name__)
        return None


def buscar_escolas(professores: list[str]) -> dict[str, tuple[Escola, ...]] | None:
    """Escolas (e rede) de vários professores numa consulta só; ``None`` se não foi possível ler."""
    destino = conexao()
    if not destino or not professores:
        return None
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {PRAZO_SEGUNDOS * 1000}")
                linhas = _linhas(cur, "professor_escolas", professores)
        por_professor: dict[str, list[Escola]] = {}
        for e in linhas:
            por_professor.setdefault(str(e["professor_id"]), []).append(
                Escola(
                    escola_id=str(e["escola_id"]),
                    nome=str(e.get("escola_nome") or ""),
                    funcao=str(e.get("funcao") or ""),
                    rede_id=str(e.get("rede_id") or ""),
                    rede_nome=str(e.get("rede_nome") or ""),
                )
            )
        return {k: tuple(v) for k, v in por_professor.items()}
    except Exception as exc:
        logger.warning("ficha: não consegui ler as escolas (%s)", type(exc).__name__)
        return None

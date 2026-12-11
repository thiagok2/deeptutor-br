"""Leitura da avaliação de uma estação (R6.1, R6.4). Só roda com estação selecionada e turma do professor.

Falha, banco desligado ou estação desconhecida: ``None``, nunca erro (P4). Cache curto em memória.
"""

from __future__ import annotations

import logging
import time
from typing import Any

from deeptutor.edutrilha.contexto import consultas
from deeptutor.edutrilha.contexto.bloco import estacoes_da_turma
from deeptutor.edutrilha.contexto.modelos import AlunoNaEstacao, DadosDaEstacao, Descritor
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha import fonte
from deeptutor.edutrilha.ficha.modelos import Ficha

logger = logging.getLogger(__name__)

VALIDADE_SEGUNDOS = 600.0
_cache: dict[tuple[str, str, str], tuple[float, DadosDaEstacao]] = {}


def _tabela_por_descritor(bruto: Any) -> dict[str, tuple[int, int]]:
    if not isinstance(bruto, dict):
        return {}
    saida: dict[str, tuple[int, int]] = {}
    for codigo, v in bruto.items():
        try:
            saida[str(codigo)] = (int(v["acertos"]), int(v["itens"]))
        except (KeyError, TypeError, ValueError):
            continue
    return saida


def _numero(valor: Any, tipo):
    try:
        return None if valor is None else tipo(valor)
    except (TypeError, ValueError):
        return None


def montar_dados(selecao: Selecao, linhas: list[dict], descritores: list[dict]) -> DadosDaEstacao | None:
    """Das linhas das views para ``DadosDaEstacao``. Sem linhas = sem estação (``None``)."""
    if not linhas:
        return None
    alunos = tuple(
        AlunoNaEstacao(
            estudante_id=str(r["estudante_id"]),
            proficiencia=_numero(r.get("proficiencia"), float),
            nivel=_numero(r.get("nivel"), int),
            acertos=_numero(r.get("acertos"), int),
            itens_validos=_numero(r.get("itens_validos"), int),
            descritores=_tabela_por_descritor(r.get("acertos_por_descritor")),
        )
        for r in linhas
    )
    return DadosDaEstacao(
        turma_id=selecao.turma_id or "",
        componente=selecao.componente or "",
        faixa=selecao.faixa or "",
        alunos=alunos,
        descritores={
            str(d["codigo"]): Descritor(str(d["codigo"]), str(d.get("tema") or ""), str(d.get("descricao") or ""))
            for d in descritores
        },
        demonstracao=any(bool(r.get("demonstracao")) for r in linhas),
    )


def _consultar(selecao: Selecao) -> DadosDaEstacao | None:
    destino = fonte.conexao()
    if not destino:
        return None
    import psycopg

    argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
    with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
            cur.execute(
                consultas.montar("estacao_resultados", fonte.modo()),
                (selecao.turma_id, selecao.componente, selecao.faixa),
            )
            colunas = [c.name for c in cur.description]
            linhas = [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
            descritores: list[dict] = []
            if linhas:
                cur.execute(
                    consultas.montar("descritores", fonte.modo()),
                    (selecao.componente, str(linhas[0].get("ano_avaliado") or "")),
                )
                colunas = [c.name for c in cur.description]
                descritores = [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
    return montar_dados(selecao, linhas, descritores)


def ler_estacao(ficha: Ficha | None, selecao: Selecao, *, agora: float | None = None) -> DadosDaEstacao | None:
    """Avaliação da estação selecionada, ou ``None``.

    Só consulta se a turma é do professor (``ficha``) e a estação existe nela; o resto é ignorado
    sem tocar no banco (P2c).
    """
    if ficha is None or not selecao.tem_estacao:
        return None
    turma = next((t for t in ficha.turmas if t.turma_id == selecao.turma_id), None)
    if turma is None:
        return None
    if not any(f.componente.upper() == selecao.componente and f.faixa == selecao.faixa for f in estacoes_da_turma(turma)):
        return None
    agora = time.time() if agora is None else agora
    chave = (selecao.turma_id, selecao.componente, selecao.faixa)
    guardado = _cache.get(chave)
    if guardado and agora - guardado[0] < VALIDADE_SEGUNDOS:
        return guardado[1]
    try:
        dados = _consultar(selecao)
    except Exception as exc:  # sem ``exc_info``: a mensagem de conexão pode repetir a senha
        logger.warning("contexto: não consegui ler a avaliação (%s)", type(exc).__name__)
        return None
    if dados is not None:
        _cache[chave] = (agora, dados)
    return dados

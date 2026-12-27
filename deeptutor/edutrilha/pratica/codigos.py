"""Código da turma para a entrada do aluno (spec 20261227-0037, D4). Tabela ``tutor.pratica_codigos``."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import re
import secrets

from deeptutor.edutrilha.pratica import banco, sessoes

# Sem 0/O, 1/I/L: o aluno digita sem confundir.
ALFABETO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
TAMANHO = 6
VALIDADE_DIAS = 30
_FORMATO = re.compile(rf"^[{ALFABETO}]{{{TAMANHO}}}$")


@dataclass(frozen=True)
class Codigo:
    id: str
    turma_id: str
    codigo: str
    vence_em: datetime


def novo_texto() -> str:
    return "".join(secrets.choice(ALFABETO) for _ in range(TAMANHO))


def normalizar(texto: str) -> str | None:
    """O que o aluno digitou, em maiúsculas e sem espaços/hífen; ``None`` se não tem cara de código."""
    limpo = re.sub(r"[\s\-]", "", str(texto or "")).upper()
    return limpo if _FORMATO.match(limpo) else None


def _de(linha: dict) -> Codigo:
    return Codigo(str(linha["id"]), str(linha["turma_id"]), linha["codigo"], linha["vence_em"])


def gerar(turma_id: str, criado_por: str, *, dias: int = VALIDADE_DIAS) -> Codigo:
    """Desativa o código ativo da turma e cria outro (tenta de novo se o texto já estiver em uso)."""
    vence = datetime.now(timezone.utc) + timedelta(days=dias)
    for _ in range(5):
        try:
            with banco.transacao() as cur:
                cur.execute(
                    "update tutor.pratica_codigos set desativado_em = now() where turma_id = %s and desativado_em is null "
                    "returning id",
                    (turma_id,),
                )
                antigos = [str(r[0]) for r in cur.fetchall()]
                encerradas = sessoes.encerrar_da_turma(turma_id, cur)
                cur.execute(
                    "insert into tutor.pratica_codigos (turma_id, codigo, criado_por, vence_em) values (%s, %s, %s, %s) "
                    "returning id, turma_id, codigo, vence_em",
                    (turma_id, novo_texto(), criado_por, vence),
                )
                novo = _de(banco.linhas(cur)[0])
            _esquecer(antigos, encerradas)
            return novo
        except Exception as exc:  # colisão no índice único: outro texto
            if "pratica_codigos_ativo_uq" not in str(exc):
                raise
    raise RuntimeError("não consegui gerar um código livre")


def da_turma(turma_id: str) -> Codigo | None:
    """O código ativo e não vencido da turma."""
    with banco.cursor() as cur:
        cur.execute(
            "select id, turma_id, codigo, vence_em from tutor.pratica_codigos "
            "where turma_id = %s and desativado_em is null and vence_em > now() order by criado_em desc limit 1",
            (turma_id,),
        )
        achados = banco.linhas(cur)
    return _de(achados[0]) if achados else None


def pelo_texto(texto: str) -> Codigo | None:
    codigo = normalizar(texto)
    if codigo is None:
        return None
    with banco.cursor() as cur:
        cur.execute(
            "select id, turma_id, codigo, vence_em from tutor.pratica_codigos "
            "where codigo = %s and desativado_em is null and vence_em > now()",
            (codigo,),
        )
        achados = banco.linhas(cur)
    return _de(achados[0]) if achados else None


def ativo(codigo_id: str) -> bool:
    with banco.cursor() as cur:
        cur.execute(
            "select 1 from tutor.pratica_codigos where id = %s and desativado_em is null and vence_em > now()",
            (codigo_id,),
        )
        return cur.fetchone() is not None


def _esquecer(codigos_ids: list[str], sessoes_ids: list[str]) -> None:
    from deeptutor.edutrilha.pratica import sessao

    for codigo_id in codigos_ids:
        sessao.esquecer_codigo(codigo_id)
    for sessao_id in sessoes_ids:
        sessao.esquecer_sessao(sessao_id)


def desativar(turma_id: str) -> int:
    """Desativa o código e encerra as sessões ativas da turma (motivo ``codigo``)."""
    with banco.transacao() as cur:
        cur.execute(
            "update tutor.pratica_codigos set desativado_em = now() where turma_id = %s and desativado_em is null "
            "returning id",
            (turma_id,),
        )
        ids = [str(r[0]) for r in cur.fetchall()]
        encerradas = sessoes.encerrar_da_turma(turma_id, cur)
    _esquecer(ids, encerradas)
    return len(ids)

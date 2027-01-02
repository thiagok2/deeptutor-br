"""``tutor.mensagens``: uma linha por mensagem, com a resposta junto (``mensagens_ddl.sql``).

A situação não é gravada: arquivada se houver ``arquivada_em``; respondida se houver ``resposta``; senão, nova.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from deeptutor.edutrilha.pratica import banco

TIPOS = ("ERRO", "SUGESTAO", "ELOGIO", "OUTRO")
SITUACOES = {
    "NOVA": "arquivada_em is null and resposta is null",
    "RESPONDIDA": "arquivada_em is null and resposta is not null",
    "ARQUIVADA": "arquivada_em is not null",
}
ABERTAS = "arquivada_em is null"  # a lista sem filtro: tudo menos as arquivadas
LIMITE_POR_DIA = 10
TAMANHO_MAXIMO = 2000
POR_PAGINA = 30
FUSO = "America/Maceio"

_SITUACAO = (
    "case when arquivada_em is not null then 'ARQUIVADA' when resposta is not null then 'RESPONDIDA' "
    "else 'NOVA' end as situacao"
)
_DO_ADMIN = (
    f"id, nome, perfil, rede_nome, escola_nome, tipo, texto, tela, versao, criada_em, resposta, respondida_em, {_SITUACAO}"
)
_NAO_LIDA = "resposta is not null and resposta_lida_em is null"


def enviar(*, conta: str, nome: str, perfil: str, rede_id: str, rede_nome: str, escola_nome: str, tipo: str,
           texto: str, tela: str, versao: str) -> int | None:
    """Grava a mensagem e devolve o id; ``None`` se a conta já chegou ao limite do dia."""
    with banco.transacao() as cur:
        # Uma conta por vez: dois envios juntos não passam do limite.
        cur.execute("select pg_advisory_xact_lock(hashtext(%s))", (f"mensagens:{conta}",))
        cur.execute(
            "select count(*) from tutor.mensagens where conta = %s "
            "and criada_em >= date_trunc('day', now() at time zone %s) at time zone %s",
            (conta, FUSO, FUSO),
        )
        if cur.fetchone()[0] >= LIMITE_POR_DIA:
            return None
        cur.execute(
            "insert into tutor.mensagens (conta, nome, perfil, rede_id, rede_nome, escola_nome, tipo, texto, tela, versao) "
            "values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) returning id",
            (conta, nome, perfil, rede_id, rede_nome, escola_nome, tipo, texto, tela, versao),
        )
        return int(cur.fetchone()[0])


def minhas(conta: str) -> list[dict[str, Any]]:
    """As mensagens da pessoa. Arquivar é assunto do administrador e não aparece aqui."""
    with banco.cursor() as cur:
        cur.execute(
            f"select id, tipo, texto, criada_em, resposta, respondida_em, ({_NAO_LIDA}) as nao_lida "
            "from tutor.mensagens where conta = %s order by id desc limit 200",
            (conta,),
        )
        return banco.linhas(cur)


def nao_lidas(conta: str) -> int:
    with banco.cursor() as cur:
        cur.execute(f"select count(*) from tutor.mensagens where conta = %s and {_NAO_LIDA}", (conta,))
        return int(cur.fetchone()[0])


def marcar_lidas(conta: str, ate: datetime) -> None:
    """Só as respostas que a pessoa viu: uma que chegue depois de ``ate`` continua avisando."""
    with banco.cursor() as cur:
        cur.execute(
            f"update tutor.mensagens set resposta_lida_em = now() where conta = %s and {_NAO_LIDA} and respondida_em <= %s",
            (conta, ate),
        )


def listar(situacao: str | None, tipo: str | None, antes_de: int | None) -> list[dict[str, Any]]:
    """Da mais nova para a mais antiga; até ``POR_PAGINA`` + 1 linhas (a última diz que há mais)."""
    onde, args = [SITUACOES[situacao] if situacao else ABERTAS], []
    if tipo:
        onde.append("tipo = %s")
        args.append(tipo)
    if antes_de:
        onde.append("id < %s")
        args.append(antes_de)
    with banco.cursor() as cur:
        cur.execute(
            f"select {_DO_ADMIN} from tutor.mensagens where {' and '.join(onde)} order by id desc limit {POR_PAGINA + 1}",
            args,
        )
        return banco.linhas(cur)


def contar() -> dict[str, int]:
    with banco.cursor() as cur:
        cur.execute(
            f"select count(*) filter (where {SITUACOES['NOVA']}) as novas, count(*) as total from tutor.mensagens"
        )
        linha = banco.linhas(cur)[0]
    return {"novas": int(linha["novas"]), "total": int(linha["total"])}


def _uma(cur) -> dict[str, Any] | None:
    achadas = banco.linhas(cur)
    return achadas[0] if achadas else None


def responder(mensagem_id: int, resposta: str, por: str) -> dict[str, Any] | None:
    """Responde ou corrige. Salvar o mesmo texto de novo não avisa a pessoa outra vez."""
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.mensagens set "
            "respondida_em = case when resposta is distinct from %(r)s then now() else respondida_em end, "
            "respondida_por = case when resposta is distinct from %(r)s then %(por)s else respondida_por end, "
            "resposta_lida_em = case when resposta is distinct from %(r)s then null else resposta_lida_em end, "
            f"resposta = %(r)s where id = %(id)s returning {_DO_ADMIN}",
            {"r": resposta, "por": por, "id": mensagem_id},
        )
        return _uma(cur)


def arquivar(mensagem_id: int, arquivada: bool) -> dict[str, Any] | None:
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.mensagens set arquivada_em = case when %s then coalesce(arquivada_em, now()) end "
            f"where id = %s returning {_DO_ADMIN}",
            (arquivada, mensagem_id),
        )
        return _uma(cur)

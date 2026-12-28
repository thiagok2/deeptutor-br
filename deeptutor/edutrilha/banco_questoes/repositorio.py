"""Leitura e gravação em ``tutor.questoes``. Falhas de banco levantam; quem chama decide."""

from __future__ import annotations

import json
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.ficha import fonte

_COLUNAS = (
    "id origem semente_id item_edutrilha_id componente ano_avaliado descritor_codigo nivel bloom texto_base "
    "enunciado alternativas gabarito nota_pedagogica figura_svg figura_descricao situacao_revisao portao"
).split()


@contextmanager
def _cursor() -> Iterator[Any]:
    import psycopg

    destino = fonte.conexao()
    if not destino:
        raise RuntimeError("Banco do EduTrilha não configurado")
    args = destino if isinstance(destino, dict) else {"conninfo": destino}
    with psycopg.connect(**args, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
        with conn.cursor() as cur:
            yield cur


def _para_questao(linha: tuple) -> Questao:
    d = dict(zip(_COLUNAS, linha, strict=True))
    d["item_edutrilha_id"] = str(d["item_edutrilha_id"]) if d["item_edutrilha_id"] else None
    return Questao(**d)


def _valores(q: Questao) -> list:
    return [
        q.id, q.origem, q.semente_id, q.item_edutrilha_id, q.componente, q.ano_avaliado, q.descritor_codigo,
        q.nivel, q.bloom, q.texto_base, q.enunciado, json.dumps(q.alternativas, ensure_ascii=False), q.gabarito,
        q.nota_pedagogica, q.figura_svg, q.figura_descricao, q.situacao_revisao,
        json.dumps(q.portao, ensure_ascii=False) if q.portao is not None else None,
    ]


_INSERT = f"insert into tutor.questoes ({', '.join(_COLUNAS)}) values ({', '.join(['%s'] * len(_COLUNAS))}) on conflict do nothing"


def gravar(q: Questao) -> bool:
    """Insere; ``False`` se o id já existia (não sobrescreve)."""
    with _cursor() as cur:
        cur.execute(_INSERT, _valores(q))
        return cur.rowcount == 1


def gravar_varias(questoes: list[Questao]) -> int:
    """Insere em uma conexão só; devolve quantas eram novas."""
    novas = 0
    with _cursor() as cur:
        for q in questoes:
            cur.execute(_INSERT, _valores(q))
            novas += cur.rowcount
    return novas


def ver(id_: str) -> Questao | None:
    with _cursor() as cur:
        cur.execute(f"select {', '.join(_COLUNAS)} from tutor.questoes where id = %s and removido_em is null", (id_,))
        linha = cur.fetchone()
    return _para_questao(linha) if linha else None


def por_ids(ids: list[str]) -> list[Questao]:
    """Questões pelos ids, na ordem pedida; ids que não existem ficam de fora."""
    if not ids:
        return []
    with _cursor() as cur:
        cur.execute(
            f"select {', '.join(_COLUNAS)} from tutor.questoes where id = any(%s) and removido_em is null", (list(ids),)
        )
        achadas = {q.id: q for q in (_para_questao(r) for r in cur.fetchall())}
    return [achadas[i] for i in ids if i in achadas]


def buscar(
    *, componente: str, ano_avaliado: str, descritor_codigo: str | None = None, nivel: int | None = None,
    bloom: str | None = None, excluir_ids: list[str] | None = None, limite: int = 20,
) -> list[Questao]:
    cond = ["componente = %s", "ano_avaliado = %s", "removido_em is null", "situacao_revisao <> 'APOSENTADO'"]
    args: list[Any] = [componente, ano_avaliado]
    for coluna, valor in (("descritor_codigo", descritor_codigo), ("nivel", nivel), ("bloom", bloom)):
        if valor is not None:
            cond.append(f"{coluna} = %s")
            args.append(valor)
    if excluir_ids:
        cond.append("not (id = any(%s))")
        args.append(excluir_ids)
    args.append(max(1, min(limite, 100)))
    with _cursor() as cur:
        cur.execute(
            f"select {', '.join(_COLUNAS)} from tutor.questoes where {' and '.join(cond)} order by usos, random() limit %s",
            args,
        )
        return [_para_questao(r) for r in cur.fetchall()]


def candidatas(
    *, componente: str, ano_avaliado: str, descritores: list[str] | None = None, nivel_min: int | None = None, nivel_max: int | None = None,
    excluir_ids: list[str] | None = None, limite: int = 300, so_figura: bool = False,
) -> list[Questao]:
    """Questões para montar um caderno: de qualquer um dos descritores, até um nível, as menos usadas primeiro."""
    cond = ["componente = %s", "ano_avaliado = %s", "removido_em is null", "situacao_revisao <> 'APOSENTADO'"]
    args: list[Any] = [componente, ano_avaliado]
    if descritores:
        cond.append("descritor_codigo = any(%s)")
        args.append(list(descritores))
    if nivel_min is not None:
        cond.append("nivel >= %s")
        args.append(nivel_min)
    if nivel_max is not None:
        cond.append("nivel <= %s")
        args.append(nivel_max)
    if excluir_ids:
        cond.append("not (id = any(%s))")
        args.append(list(excluir_ids))
    if so_figura:
        cond.append("figura_svg is not null")
    args.append(max(1, min(limite, 500)))
    with _cursor() as cur:
        cur.execute(
            f"select {', '.join(_COLUNAS)} from tutor.questoes where {' and '.join(cond)} order by usos, random() limit %s",
            args,
        )
        return [_para_questao(r) for r in cur.fetchall()]


def do_descritor(componente: str, ano_avaliado: str, descritor_codigo: str) -> list[Questao]:
    """Todas as questões ativas de um descritor (spec 20261228-1400, D4): a questão nova é comparada com elas."""
    with _cursor() as cur:
        cur.execute(
            f"""select {', '.join(_COLUNAS)} from tutor.questoes
                where componente = %s and ano_avaliado = %s and descritor_codigo = %s and removido_em is null order by id""",
            (componente, ano_avaliado, descritor_codigo),
        )
        return [_para_questao(r) for r in cur.fetchall()]


def ativas(componente: str, ano_avaliado: str) -> list[Questao]:
    """Questões em uso de um ano e componente (as mesmas que a Prática e o quiz podem sortear)."""
    with _cursor() as cur:
        cur.execute(
            f"""select {', '.join(_COLUNAS)} from tutor.questoes where componente = %s and ano_avaliado = %s
                and removido_em is null and situacao_revisao <> 'APOSENTADO' order by id""",
            (componente, ano_avaliado),
        )
        return [_para_questao(r) for r in cur.fetchall()]


HOSTS_LOCAIS = {"", "localhost", "127.0.0.1", "::1"}


def host_do_banco() -> str:
    """O host do banco configurado (vazio = socket local)."""
    destino = fonte.conexao()
    if isinstance(destino, dict):
        return destino.get("host", "")
    from psycopg.conninfo import conninfo_to_dict

    return str(conninfo_to_dict(destino).get("host") or "") if destino else ""


def exigir_banco_local() -> None:
    """Recusa banco que não seja local (spec 20261228-1400, P4). Mais hosts locais em ``EDUTRILHA_HOSTS_LOCAIS``."""
    import os

    extras = {h.strip() for h in os.environ.get("EDUTRILHA_HOSTS_LOCAIS", "").split(",") if h.strip()}
    host = host_do_banco()
    if not fonte.conexao():
        raise RuntimeError("Banco do EduTrilha não configurado")
    if host not in HOSTS_LOCAIS | extras:
        raise RuntimeError(f"Banco não local ({host}): este script só roda no banco local")


def variantes_de(semente_id: str) -> list[Questao]:
    with _cursor() as cur:
        cur.execute(
            f"select {', '.join(_COLUNAS)} from tutor.questoes where semente_id = %s and removido_em is null order by id",
            (semente_id,),
        )
        return [_para_questao(r) for r in cur.fetchall()]


def sementes_sem_variantes(componente: str, ano_avaliado: str, alvo: int, limite: int, figuras: str = "todas") -> list[Questao]:
    """Sementes (origem EDUTRILHA) com menos de ``alvo`` variantes, as mais carentes primeiro."""
    filtro_figura = {"sem": "and s.figura_svg is null", "so": "and s.figura_svg is not null"}.get(figuras, "")
    with _cursor() as cur:
        cur.execute(
            f"""select {', '.join('s.' + c for c in _COLUNAS)} from tutor.questoes s
                left join tutor.questoes v on v.semente_id = s.id and v.removido_em is null
                where s.origem = 'EDUTRILHA' and s.removido_em is null {filtro_figura} and s.componente = %s and s.ano_avaliado = %s
                group by s.id having count(v.id) < %s order by count(v.id), s.id limit %s""",
            (componente, ano_avaliado, alvo, limite),
        )
        return [_para_questao(r) for r in cur.fetchall()]


def figura_de(questao_id: str) -> str | None:
    with _cursor() as cur:
        cur.execute("select figura_svg from tutor.questoes where id = %s and removido_em is null", (questao_id,))
        linha = cur.fetchone()
    return linha[0] if linha and linha[0] else None

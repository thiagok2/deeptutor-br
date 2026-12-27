"""Leitura do uso do professor por ano, para os painéis do admin e do gestor (spec 20261227-1700, D7)."""

from __future__ import annotations

from typing import Any

from deeptutor.edutrilha.uso.registrar import ACOES

DIAS = 30
_ORDEM_DO_TIPO = {"prova": 0, "leve": 1, "conteudo": 2}


def montar(linhas: list[dict[str, Any]]) -> dict[str, Any]:
    """Linhas (ano, tipo, acao, professores, vezes) → uma linha por ano, com as ações em colunas. Função pura."""
    por_ano: dict[str, dict[str, Any]] = {}
    for l in linhas:
        ano = str(l.get("ano_escolar") or "") or "sem turma"
        item = por_ano.setdefault(ano, {"ano": ano, "tipo": l.get("tipo_ano"), "professores": 0,
                                         **{a: 0 for a in ACOES}})
        if l.get("acao") in ACOES:
            item[l["acao"]] += int(l.get("vezes") or 0)
        item["professores"] = max(item["professores"], int(l.get("professores_do_ano") or 0))
    anos = sorted(por_ano.values(), key=lambda i: (_ORDEM_DO_TIPO.get(i["tipo"] or "", 9), i["ano"]))
    total = int(linhas[0].get("professores_total") or 0) if linhas else 0
    return {"dias": DIAS, "professores": total, "anos": anos}


def ler(contas: list[str] | None = None) -> dict[str, Any] | None:
    """Uso dos últimos 30 dias; ``contas`` restringe ao alcance do gestor. ``None`` sem banco."""
    from deeptutor.edutrilha.ficha import fonte

    if contas is not None and not contas:
        return montar([])
    filtro = " and conta = any(%s)" if contas is not None else ""
    args: tuple[Any, ...] = (DIAS,) + ((list(contas),) if contas is not None else ())
    base = "from tutor.uso_professor where dia >= current_date - %s::int" + filtro
    acoes = fonte.consultar(f"select ano_escolar, tipo_ano, acao, count(*) as vezes {base} group by 1, 2, 3", args)
    profs = fonte.consultar(f"select ano_escolar, count(distinct conta) as n {base} group by 1", args)
    total = fonte.consultar(f"select count(distinct conta) as n {base}", args)
    if acoes is None or profs is None or total is None:
        return None
    por_ano = {r["ano_escolar"]: int(r["n"]) for r in profs}
    n_total = int(total[0]["n"]) if total else 0
    return montar([{**r, "professores_do_ano": por_ano.get(r["ano_escolar"], 0), "professores_total": n_total}
                   for r in acoes])

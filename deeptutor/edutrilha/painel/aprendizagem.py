"""Como estão os alunos da rede ou da escola: diagnósticos e meta do Ideb (Painel do gestor, pedido de 02/01).

Só totais por escola: a consulta nunca traz estudante nem turma. O SQL das duas views fica em
``specs/20270102-1500-indicadores-do-gestor/views_gestor.sql`` (um teste confere a sincronia). Em produção o Tutor só
lê as views; no banco de desenvolvimento, sem elas, lê o mesmo SQL direto. Sem dado, ``None`` e o bloco não aparece.
"""

from __future__ import annotations

from typing import Any

from deeptutor.edutrilha.ficha import fonte

CORPOS: dict[str, str] = {
    "rede_aprendizagem": """
SELECT r.escola_id, a.componente, a.ano_avaliado, a.ano_letivo, a.rodada, a.nome_da_rodada, a.demonstracao,
       f.ordem AS faixa, f.nome AS nome_da_faixa, count(*) AS alunos
FROM trilhas.resultados r
JOIN trilhas.avaliacoes_diagnosticas a ON a.id = r.avaliacao_id AND a.deleted_at IS NULL
JOIN trilhas.faixas_de_estacao f
  ON f.referencia_id = a.faixas_id AND f.componente = a.componente AND f.ano_avaliado = a.ano_avaliado
 AND r.nivel BETWEEN f.nivel_de AND COALESCE(f.nivel_ate, 99) AND f.deleted_at IS NULL
WHERE r.deleted_at IS NULL AND a.publicada_em IS NOT NULL
GROUP BY r.escola_id, a.componente, a.ano_avaliado, a.ano_letivo, a.rodada, a.nome_da_rodada, a.demonstracao,
         f.ordem, f.nome""",
    "escola_metas": """
SELECT o.escola_id, e.nome AS escola_nome, o.etapa, o.edicao, o.ideb, m.edicao AS meta_edicao, m.meta_ideb,
       e.codigo_inep::text AS codigo_inep
FROM (SELECT DISTINCT ON (x.escola_id, x.etapa) x.escola_id, x.etapa, x.edicao, x.ideb
      FROM trilhas.resultados_oficiais x
      WHERE x.deleted_at IS NULL AND x.ideb IS NOT NULL
      ORDER BY x.escola_id, x.etapa, x.edicao DESC) o
JOIN identidade.escolas e ON e.id = o.escola_id AND e.deleted_at IS NULL
JOIN LATERAL (SELECT y.edicao, y.meta_ideb
              FROM trilhas.metas_da_escola y
              WHERE y.escola_id = o.escola_id AND y.etapa = o.etapa AND y.edicao > o.edicao
                AND y.meta_ideb IS NOT NULL AND y.deleted_at IS NULL
              ORDER BY y.edicao LIMIT 1) m ON true""",
}

ADEQUADO = {"Proficiente", "Avançado"}
INSUFICIENTE = "Insuficiente"
PERTO = 0.3  # "a até 0,3 ponto da meta"
MAIS_DISTANTES = 3


def _ler(nome: str, escolas: list[str]) -> list[dict[str, Any]] | None:
    filtro = "WHERE escola_id = ANY(%s::uuid[])"
    linhas = fonte.consultar(f"SELECT * FROM tutor_leitura.{nome} {filtro}", (escolas,))
    if linhas is None:
        linhas = fonte.consultar(f"WITH v AS ({CORPOS[nome]}) SELECT * FROM v {filtro}", (escolas,))
    return linhas


def escolas_do_alcance(tipo: str, ids: set[str]) -> list[str] | None:
    """As escolas do gestor: as do vínculo, ou todas as da rede."""
    if tipo == "escola":
        return sorted(ids)
    from deeptutor.edutrilha.contexto.consultas import ESCOLAS_DAS_REDES

    linhas = fonte.consultar(ESCOLAS_DAS_REDES, (sorted(ids),))
    return None if linhas is None else [str(linha["escola_id"]) for linha in linhas]


def _pct(linhas: list[dict[str, Any]]) -> tuple[int, int, int]:
    """(alunos, % em Proficiente ou Avançado, alunos em Insuficiente)."""
    total = sum(int(x["alunos"]) for x in linhas)
    bons = sum(int(x["alunos"]) for x in linhas if x["nome_da_faixa"] in ADEQUADO)
    fracos = sum(int(x["alunos"]) for x in linhas if x["nome_da_faixa"] == INSUFICIENTE)
    return total, round(100 * bons / total) if total else 0, fracos


def resumir_diagnostico(linhas: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Por ano e componente, a última rodada do último ano letivo, comparada com a primeira."""
    if not linhas:
        return None
    letivo = max(int(x["ano_letivo"]) for x in linhas)
    linhas = [x for x in linhas if int(x["ano_letivo"]) == letivo]
    grupos: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for x in linhas:
        grupos.setdefault((str(x["ano_avaliado"]), str(x["componente"])), []).append(x)
    itens = []
    for (ano, componente), g in sorted(grupos.items()):
        primeira, ultima = min(int(x["rodada"]) for x in g), max(int(x["rodada"]) for x in g)
        agora = [x for x in g if int(x["rodada"]) == ultima]
        alunos, adequado, insuficiente = _pct(agora)
        antes = [x for x in g if int(x["rodada"]) == primeira] if primeira != ultima else []
        itens.append({
            "ano": ano,
            "componente": componente,
            "rodada": str(agora[0]["nome_da_rodada"] or ""),
            "alunos": alunos,
            "adequado_pct": adequado,
            "insuficiente": insuficiente,
            "adequado_pct_inicial": _pct(antes)[1] if antes else None,
        })
    return {"ano_letivo": letivo, "demonstracao": any(x["demonstracao"] for x in linhas), "itens": itens}


def link_da_escola(inep: Any) -> str | None:
    """A página da escola no Observatório; sem o código do Inep, sem link."""
    from deeptutor.edutrilha.gestor.acesso import OBSERVATORIO_URL

    codigo = str(inep or "").strip()
    return f"{OBSERVATORIO_URL}/escola/{codigo}" if codigo.isdigit() else None


def resumir_metas(linhas: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Por etapa: quantas escolas já alcançam a próxima meta do Ideb, quantas estão perto e as mais distantes."""
    etapas: dict[str, list[dict[str, Any]]] = {}
    for x in linhas:
        etapas.setdefault(str(x["etapa"]), []).append(x)
    saida = []
    for etapa, todas in sorted(etapas.items(), reverse=True):  # INICIAIS antes de FINAIS
        # Escolas com edições diferentes não se comparam: vale a edição mais recente.
        edicao = max(int(x["edicao"]) for x in todas)
        escolas = [
            {
                "escola": str(x["escola_nome"]),
                "ideb": float(x["ideb"]),
                "meta": float(x["meta_ideb"]),
                "link": link_da_escola(x.get("codigo_inep")),
                "falta": round(float(x["meta_ideb"]) - float(x["ideb"]), 1),
            }
            for x in todas
            if int(x["edicao"]) == edicao
        ]
        faltam = sorted((e for e in escolas if e["falta"] > 0), key=lambda e: (-e["falta"], e["escola"]))
        saida.append({
            "etapa": etapa,
            "edicao": edicao,
            "meta_edicao": max(int(x["meta_edicao"]) for x in todas if int(x["edicao"]) == edicao),
            "escolas": len(escolas),
            "na_meta": len(escolas) - len(faltam),
            "perto": sum(1 for e in faltam if e["falta"] <= PERTO),
            "distantes": faltam[:MAIS_DISTANTES],
            "unica": escolas[0] if len(escolas) == 1 else None,
        })
    return saida


def ler(tipo: str, ids: set[str]) -> dict[str, Any] | None:
    escolas = escolas_do_alcance(tipo, ids)
    if not escolas:
        return None
    diagnostico = resumir_diagnostico(_ler("rede_aprendizagem", escolas) or [])
    metas = resumir_metas(_ler("escola_metas", escolas) or [])
    return {"diagnostico": diagnostico, "metas": metas} if diagnostico or metas else None

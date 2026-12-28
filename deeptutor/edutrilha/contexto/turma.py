"""Página da turma (R8, design §10): detalhes, período letivo, estações com seus objetivos e alunos pelo nome.

Os nomes vão **só para a tela**: este módulo não é usado pelo ``bloco.py`` e a resposta não leva
``estudante_id``, CPF, matrícula, nascimento, laudo nem tags. Falha ou parte faltando: ``None``/omitida.
"""

from __future__ import annotations

from datetime import date
import logging
import unicodedata
from typing import Any

from deeptutor.edutrilha.contexto import consultas, pei
from deeptutor.edutrilha.contexto.codigos import codigo_do_aluno
from deeptutor.edutrilha.contexto.bloco import estacoes_da_turma, proxima_estacao, rotulo_ano, rotulo_componente
from deeptutor.edutrilha.ficha import fonte
from deeptutor.edutrilha.ficha.modelos import Ficha
from deeptutor.edutrilha.pratica.anos import ano_tem_pratica, tipo_do_ano

logger = logging.getLogger(__name__)

NOME_SEM_SOCIAL = "Estudante"


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if not unicodedata.combining(c)).casefold()


def _num(valor: Any, tipo):
    try:
        return None if valor is None else tipo(valor)
    except (TypeError, ValueError):
        return None


def _data(valor: Any) -> str | None:
    return valor.isoformat() if hasattr(valor, "isoformat") else (str(valor) if valor else None)


def _periodos(linhas: list[dict], hoje: date) -> dict | None:
    if not linhas:
        return None
    ordenadas = sorted(linhas, key=lambda r: _num(r.get("numero"), int) or 0)
    periodos = []
    for r in ordenadas:
        ini, fim = _data(r.get("inicio")), _data(r.get("fim"))
        periodos.append({
            "numero": _num(r.get("numero"), int),
            "rotulo": str(r.get("rotulo") or ""),
            "inicio": ini,
            "fim": fim,
            "atual": bool(ini and fim and ini <= hoje.isoformat() <= fim),
        })
    return {"ano": _num(ordenadas[0].get("ano"), int), "escopo": str(ordenadas[0].get("escopo") or ""), "periodos": periodos}


def montar_pagina(
    ficha: Ficha,
    turma_id: str,
    detalhes: list[dict],
    estudantes: list[dict],
    resultados: list[dict],
    objetivos: list[dict],
    periodos: list[dict],
    hoje: date | None = None,
    com_pei: set[str] | None = None,
) -> dict | None:
    """Função pura. ``None`` se a turma não é da Ficha (P10)."""
    turma = next((t for t in ficha.turmas if t.turma_id == turma_id), None)
    if turma is None:
        return None
    hoje = hoje or date.today()
    det = detalhes[0] if detalhes else {}
    escola = next((e for e in ficha.escolas if e.escola_id == turma.escola_id), None) or ficha.escola_principal
    nomes = {str(e["estudante_id"]): (str(e.get("nome") or "").strip() or NOME_SEM_SOCIAL) for e in estudantes}

    por_aluno: dict[str, list[dict]] = {}
    por_estacao: dict[tuple[str, str], list[dict]] = {}
    for r in resultados:
        eid, comp, faixa = str(r["estudante_id"]), str(r.get("componente") or ""), str(r.get("faixa") or "")
        prof, nivel = _num(r.get("proficiencia"), float), _num(r.get("nivel"), int)
        por_aluno.setdefault(eid, []).append(
            {"componente": comp, "faixa": faixa, "estacao": str(r.get("nome_da_faixa") or ""), "proficiencia": prof, "nivel": nivel}
        )
        if faixa:
            por_estacao.setdefault((comp, faixa), []).append({"estudante_id": eid, "proficiencia": prof, "nivel": nivel})

    texto: dict[tuple[str, str], list[dict]] = {}
    for o in sorted(objetivos, key=lambda x: _num(x.get("nivel"), int) or 0):
        texto.setdefault((str(o.get("componente") or ""), str(o.get("faixa") or "")), []).append(
            {"nivel": _num(o.get("nivel"), int), "descricao": str(o.get("descricao") or "").strip()}
        )

    estacoes = []
    for e in estacoes_da_turma(turma):
        prox = proxima_estacao(turma, e.componente, e.faixa)
        alunos = sorted(
            ({"nome": nomes.get(a["estudante_id"], NOME_SEM_SOCIAL), "proficiencia": a["proficiencia"], "nivel": a["nivel"]}
             for a in por_estacao.get((e.componente, e.faixa), [])),
            key=lambda a: _sem_acento(a["nome"]),
        )
        estacoes.append({
            "componente": e.componente,
            "componente_nome": rotulo_componente(e.componente),
            "faixa": e.faixa,
            "nome": e.nome,
            "quantidade": e.quantidade,
            "proxima": prox.nome if prox else None,
            "objetivos": [o for o in texto.get((e.componente, e.faixa), []) if o["descricao"]],
            "alunos": alunos,
        })

    alunos_turma = sorted(
        ({
            "codigo": codigo_do_aluno(eid),
            "nome": nome,
            "tem_pei": eid in (com_pei or set()),
            "estacoes": sorted(
                por_aluno.get(eid, []),
                key=lambda x: (x["componente"], x["faixa"]),
            ),
        } for eid, nome in nomes.items()),
        key=lambda a: _sem_acento(a["nome"]),
    )
    return {
        "disponivel": True,
        "turma": {
            "id": turma.turma_id,
            "nome": turma.nome,
            "etapa": str(det.get("etapa") or turma.etapa or ""),
            "ano": rotulo_ano(str(det.get("ano_escolar") or turma.ano_escolar or "")),
            # spec 20261227-1608 (D1): a tela não testa o ano; a lista dos anos com prática fica em pratica/anos.py.
            "pratica": ano_tem_pratica(str(det.get("ano_escolar") or turma.ano_escolar or "")),
            "tipo": tipo_do_ano(str(det.get("ano_escolar") or turma.ano_escolar or "")),  # spec 20261227-1700 D1
            "turno": str(det.get("turno") or ""),
            "demonstracao": bool(det.get("demonstracao") or turma.demonstracao),
            "escola": str(det.get("escola_nome") or (escola.nome if escola else "")),
            "rede": str(det.get("rede_nome") or (escola.rede_nome if escola else "")),
        },
        "periodo_letivo": _periodos(periodos, hoje),
        "total_alunos": len(alunos_turma),
        "estacoes": estacoes,
        "alunos": alunos_turma,
    }


def _linhas(cur, nome: str, valor: str, *, por_turma: bool = False) -> list[dict]:
    cur.execute(consultas.montar(nome, fonte.modo(), por_turma=por_turma), (valor,))
    colunas = [c.name for c in cur.description]
    return [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]


def ler_turma(ficha: Ficha | None, turma_id: str) -> dict | None:
    """A página da turma ou ``None`` (sem Ficha, turma alheia, banco fora). Só consulta turma da Ficha (P10)."""
    if ficha is None or not any(t.turma_id == turma_id for t in ficha.turmas):
        return None
    destino = fonte.conexao()
    if not destino:
        return None
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
                detalhes = _linhas(cur, "turma_detalhes", turma_id)
                estudantes = _linhas(cur, "turma_estudantes", turma_id)
                resultados = _linhas(cur, "estacao_resultados", turma_id, por_turma=True)
                objetivos = _linhas(cur, "estacao_objetivos", turma_id)
                periodos = _linhas(cur, "turma_periodos", turma_id)
                com_pei = pei.estudantes_com_pei(cur, turma_id)
        return montar_pagina(ficha, turma_id, detalhes, estudantes, resultados, objetivos, periodos, com_pei=com_pei)
    except Exception as exc:  # sem ``exc_info``: a mensagem de conexão pode repetir a senha
        logger.warning("contexto: não consegui montar a página da turma (%s)", type(exc).__name__)
        return None


def nomes_dos_codigos(ficha: Ficha | None, codigos: list[str]) -> dict[str, str] | None:
    """``{ALUNO_...: nome}`` dos identificadores pedidos, só entre os alunos das turmas da Ficha (R8.10).

    Identificador que não é de aluno das turmas do professor, ou que serve a mais de um aluno, fica de fora
    (a tela mantém o código e nunca mostra o nome de outra pessoa).
    """
    if ficha is None or not ficha.turmas or not codigos:
        return None
    destino = fonte.conexao()
    if not destino:
        return None
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
                cur.execute(
                    consultas.montar("turma_estudantes", fonte.modo(), por_turmas=True),
                    ([t.turma_id for t in ficha.turmas],),
                )
                colunas = [c.name for c in cur.description]
                linhas = [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
        return resolver_codigos(linhas, codigos)
    except Exception as exc:
        logger.warning("contexto: não consegui ler os nomes (%s)", type(exc).__name__)
        return None


def resolver_codigos(linhas: list[dict], codigos: list[str]) -> dict[str, str]:
    """Função pura: casa cada identificador com o aluno; ambíguo ou desconhecido não entra."""
    por_codigo: dict[str, set[str]] = {}
    nomes: dict[str, str] = {}
    for r in linhas:
        eid = str(r["estudante_id"])
        por_codigo.setdefault(codigo_do_aluno(eid), set()).add(eid)
        nomes[eid] = str(r.get("nome") or "").strip() or NOME_SEM_SOCIAL
    saida = {}
    for c in codigos:
        ids = por_codigo.get(c)
        if ids and len(ids) == 1:
            saida[c] = nomes[next(iter(ids))]
    return saida


def inicio_do_ano_letivo(turma_id: str) -> date | None:
    """Primeiro dia do ano letivo da turma (o menor início dos períodos), para a quinzena (spec 20261227-1700, D6).

    Quem chama já conferiu o alcance. Sem dado ou banco fora: ``None`` (a quinzena usa 1º de fevereiro).
    """
    destino = fonte.conexao()
    if not destino:
        return None
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
                periodos = _linhas(cur, "turma_periodos", turma_id)
        inicios = [d for d in (_data(r.get("inicio")) for r in periodos) if d]
        return date.fromisoformat(min(i[:10] for i in inicios)) if inicios else None
    except Exception as exc:
        logger.warning("contexto: não consegui ler o ano letivo (%s)", type(exc).__name__)
        return None

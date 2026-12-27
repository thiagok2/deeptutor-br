"""Banco de questões à vista para o professor (spec 20261227-0954, D2, R7). Só leitura, sem IA.

Filtra o banco em memória da Prática (``questoes.BANCO``, relido a cada 10 min): nenhuma ida ao banco para listar.
O aluno nunca chega aqui: as rotas são só do professor (``api_professor``).
"""

from __future__ import annotations

from dataclasses import dataclass
import unicodedata
from typing import Any

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.pratica.questoes import BANCO, LETRAS, resolucao

POR_PAGINA = 30
ORIGENS = {"EDUTRILHA": "Semente do EduTrilha", "TUTOR_VARIANTE": "Variante do Tutor", "TUTOR_NOVO": "Nova do Tutor"}


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto or "") if unicodedata.category(c) != "Mn").lower()


@dataclass(frozen=True)
class Filtro:
    componente: str | None = None
    ano: str | None = None
    descritor: str | None = None
    nivel: int | None = None
    origem: str | None = None
    busca: str | None = None
    pagina: int = 1


def _passa(q: Questao, f: Filtro, termos: list[str]) -> bool:
    if f.componente and q.componente != f.componente:
        return False
    if f.ano and q.ano_avaliado != f.ano:
        return False
    if f.descritor and q.descritor_codigo != f.descritor:
        return False
    if f.nivel is not None and q.nivel != f.nivel:
        return False
    if f.origem and q.origem != f.origem:
        return False
    if termos:
        texto = _sem_acento(" ".join([q.id, q.enunciado or "", q.texto_base or "", *q.alternativas]))
        return all(t in texto for t in termos)
    return True


def _ordem(q: Questao) -> tuple:
    d = q.descritor_codigo or ""
    return (q.componente, q.ano_avaliado, len(d), d, q.nivel or 0, q.id)


def resumo(q: Questao) -> dict[str, Any]:
    return {
        "id": q.id,
        "componente": q.componente,
        "ano": q.ano_avaliado,
        "descritor": q.descritor_codigo,
        "nivel": q.nivel,
        "origem": q.origem,
        "enunciado": (q.enunciado or "")[:180],
        "tem_figura": bool(q.figura_svg),
    }


def listar(f: Filtro) -> dict[str, Any]:
    """A página pedida, o total e as contagens por descritor (do filtro sem o descritor, para o professor escolher)."""
    termos = [t for t in _sem_acento(f.busca or "").split() if t][:8]
    todas = [i.questao for i in BANCO.todos()]
    sem_descritor = Filtro(f.componente, f.ano, None, f.nivel, f.origem, f.busca)
    base = [q for q in todas if _passa(q, sem_descritor, termos)]
    por_descritor: dict[str, int] = {}
    for q in base:
        por_descritor[q.descritor_codigo] = por_descritor.get(q.descritor_codigo, 0) + 1
    achadas = sorted((q for q in base if not f.descritor or q.descritor_codigo == f.descritor), key=_ordem)
    pagina = max(1, f.pagina)
    inicio = (pagina - 1) * POR_PAGINA
    return {
        "total": len(achadas),
        "pagina": pagina,
        "por_pagina": POR_PAGINA,
        "questoes": [resumo(q) for q in achadas[inicio : inicio + POR_PAGINA]],
        "por_descritor": [
            {"descritor": d, "questoes": n} for d, n in sorted(por_descritor.items(), key=lambda kv: (len(kv[0]), kv[0]))
        ],
        "anos": sorted({q.ano_avaliado for q in todas if not f.componente or q.componente == f.componente}),
    }


def questao(questao_id: str) -> dict[str, Any] | None:
    """A questão inteira, para o professor: com gabarito e resolução."""
    item = BANCO.pelo_id(questao_id)
    if item is None:
        return None
    q = item.questao
    return {
        **resumo(q),
        "enunciado": q.enunciado,
        "texto_base": q.texto_base or "",
        "alternativas": [{"letra": LETRAS[i], "texto": t} for i, t in enumerate(q.alternativas[: len(LETRAS)])],
        "gabarito": q.gabarito,
        "resolucao": resolucao(q.nota_pedagogica),
        "figura": f"/api/edutrilha/pratica/questoes/{q.id}/figura.svg" if q.figura_svg else None,
        "figura_descricao": q.figura_descricao or "",
    }

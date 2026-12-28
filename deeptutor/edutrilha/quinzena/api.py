"""Rotas da sugestão da quinzena: ``/api/edutrilha/quinzena`` (spec 20261227-1700, D6 e D7). Sem IA.

* ``GET ""?turma_id=&componente=``  a quinzena atual da turma, para o cartão da Home (só ano leve ou de conteúdo);
* ``POST /conteudo``  o professor abriu as atividades: registra o uso "conteudo";
* ``POST /caderno``   cria o caderno com as questões da quinzena e devolve as duas folhas para imprimir.

A turma é conferida contra o alcance da tela (``papel.turmas_da_tela``): conta de aluno, ou turma de outro professor,
recebe 403 (P7). Quiz e Prática usam as rotas que já existem em ``/api/edutrilha/pratica``.
"""

from __future__ import annotations

import asyncio
from datetime import date
import logging
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from deeptutor.edutrilha.pratica.anos import ano_tem_pratica, numero_do_ano, tipo_do_ano
from deeptutor.edutrilha.quinzena import modelo
from deeptutor.edutrilha.uso.registrar import registrar as registrar_uso

logger = logging.getLogger(__name__)
router = APIRouter()
COMPONENTES = ("MT", "LP")


def _turma(turma_id: str) -> dict[str, Any]:
    from deeptutor.edutrilha.pratica.api_professor import _turma_do_alcance

    return _turma_do_alcance(turma_id)


def _conta() -> str:
    from deeptutor.multi_user.context import get_current_user

    return get_current_user().id


def _da_vez(turma_id: str, componente: str, hoje: date | None = None) -> tuple[dict[str, Any], dict[str, Any] | None, int]:
    """(turma, quinzena ou None, índice). Ano de prova não tem quinzena: o 5º e o 9º trabalham por estação."""
    if componente not in COMPONENTES:
        raise HTTPException(status_code=400, detail="Componente desconhecido.")
    dados = _turma(turma_id)
    ano = str(dados.get("ano_escolar") or "")
    if tipo_do_ano(ano) not in ("leve", "conteudo"):
        return dados, None, 0
    nome = modelo.nome_do_arquivo(componente, ano)
    quinzenas = modelo.carregar(nome) if nome else None
    if not quinzenas:
        return dados, None, 0
    from deeptutor.edutrilha.contexto.turma import inicio_do_ano_letivo

    hoje = hoje or date.today()
    indice = modelo.indice_da_quinzena(hoje, inicio_do_ano_letivo(turma_id))
    return dados, modelo.da_vez(quinzenas, indice), indice


def _questoes_no_banco(ids: list[str], ano: str, componente: str) -> tuple[list[str], list[str]]:
    """Ids da quinzena que estão no banco da Prática, do ano e componente da turma, e os descritores deles."""
    from deeptutor.edutrilha.pratica.questoes import BANCO

    validas: list[str] = []
    descritores: list[str] = []
    for qid in ids:
        item = BANCO.pelo_id(qid)
        if item is None or item.questao.componente != componente:
            continue
        if numero_do_ano(item.questao.ano_avaliado) != numero_do_ano(ano):
            continue
        if qid not in validas:
            validas.append(qid)
        if item.questao.descritor_codigo and item.questao.descritor_codigo not in descritores:
            descritores.append(item.questao.descritor_codigo)
    return validas, descritores


def montar_resposta(dados: dict[str, Any], quinzena: dict[str, Any] | None, indice: int, componente: str) -> dict:
    ano = str(dados.get("ano_escolar") or "")
    tipo = tipo_do_ano(ano)
    if quinzena is None:
        return {"disponivel": False, "tipo": tipo}
    conteudo = tipo == "conteudo"
    questoes, descritores = ([], []) if conteudo else _questoes_no_banco(quinzena.get("questoes") or [], ano, componente)
    return {
        "disponivel": True,
        "tipo": tipo,
        "componente": componente,
        "numero": quinzena["numero"],
        "da_vez": indice + 1,
        "total": modelo.TOTAL,
        "titulo": quinzena["titulo"],
        "habilidade": quinzena.get("habilidade") or "",
        "atividades": [
            {"nivel": k, "nome": modelo.NOMES_DOS_NIVEIS[k], "texto": v}
            for k, v in quinzena["atividade_por_nivel"].items()
        ],
        "questoes": questoes,
        "descritores": descritores,
        # Quiz e Prática só quando o ano já foi aberto na Prática (P4: nunca no 1º e 2º).
        "tem_pratica": (not conteudo) and ano_tem_pratica(ano) and len(questoes) > 0,
    }


@router.get("")
async def quinzena(
    turma_id: str = Query(..., max_length=64),
    componente: str = Query(..., max_length=2),
):
    def ler():
        dados, q, indice = _da_vez(turma_id, componente)
        return montar_resposta(dados, q, indice, componente)

    try:
        return await asyncio.to_thread(ler)
    except HTTPException:
        raise
    except Exception as exc:
        logger.warning("quinzena: erro %s", type(exc).__name__)
        return {"disponivel": False}


class PedidoDaQuinzena(BaseModel):
    turma_id: str = Field(..., max_length=64)
    componente: str = Field(..., max_length=2)


@router.post("/conteudo")
async def abriu_o_conteudo(pedido: PedidoDaQuinzena):
    def marcar():
        dados, q, _ = _da_vez(pedido.turma_id, pedido.componente)
        if q is None:
            raise HTTPException(status_code=404, detail="Não há sugestão para esta turma.")
        registrar_uso("conteudo", conta=_conta(), turma_id=pedido.turma_id,
                      ano_escolar=str(dados.get("ano_escolar") or ""))
        return {"ok": True}

    return await asyncio.to_thread(marcar)


def _corte(md: str) -> str:
    """O miolo da folha (a impressão escreve título e linha de nome)."""
    linhas = md.strip().splitlines()[1:]
    return "\n".join(l for l in linhas if not l.startswith(("**Quinzena", "*Nome", "*Caderno"))).strip()


@router.post("/caderno")
async def caderno_da_quinzena(pedido: PedidoDaQuinzena):
    def criar():
        from deeptutor.edutrilha.banco_questoes import cadernos
        from deeptutor.edutrilha.banco_questoes.ferramenta import _professor_id

        dados, q, indice = _da_vez(pedido.turma_id, pedido.componente)
        resposta = montar_resposta(dados, q, indice, pedido.componente)
        if not resposta.get("disponivel") or not resposta.get("questoes"):
            raise HTTPException(status_code=400, detail="Esta quinzena não tem questões para imprimir.")
        pid = _professor_id()
        if not pid:
            raise HTTPException(status_code=400, detail="As folhas são para professores com conta do EduTrilha.")
        titulo = f"Quinzena {resposta['numero']}: {resposta['titulo']}"
        cid, qs, _ = cadernos.criar(pid, titulo, resposta["questoes"], pedido.turma_id)
        texto = cadernos.folhas(titulo, cid, qs)
        aluno, _, prof = texto.partition("## Folha do professor")
        return {
            "caderno_id": cid,
            "titulo": titulo,
            "ids": [x.id for x in qs],
            "aluno": _corte(aluno),
            "professor": _corte("## Folha do professor" + prof),
        }

    try:
        return await asyncio.to_thread(criar)
    except HTTPException:
        raise
    except Exception as exc:
        logger.warning("quinzena: caderno falhou (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail="Não consegui montar as folhas agora.") from None

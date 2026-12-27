"""Rotas do contexto: ``/api/edutrilha/contexto``. Registradas em ``modules/manifests/server.json``.

* ``GET /turmas``   escolas e turmas que a conta alcança (gestor no modo professor, spec 20261226-1810);
* ``GET /estacao``  resumo do grupo da estação (sem alunos), para o widget;
* ``GET /parceiro``  quem responde o próximo turno (a mesma decisão do turno), para a tela mostrar;
* ``GET /nomes``    nomes dos identificadores ``ALUNO_...`` que a tela encontrou numa resposta (só para a tela);
* ``GET /figura/{questao_id}.svg``  figura (SVG validado) de uma questão do banco, para a impressão;
* ``GET /folhas-do-banco``  folhas aluno/professor refeitas do banco pelos [ID], para a impressão;
* ``GET /turma/{id}/pei/{codigo}``  PEI inteiro, só para o professor da turma, só para a tela (nunca vai ao modelo);
* ``GET /turma/{id}``  página da turma: detalhes, período letivo, estações e alunos pelo nome.

Só leitura; a turma é conferida contra o alcance do papel da tela (``papel.turmas_da_tela``: a Ficha do professor,
ou as turmas da escola/rede do gestor, spec 20261226-1810). Falha vira resposta vazia.
"""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, HTTPException, Query, Response

from deeptutor.edutrilha.contexto import codigos as cod
from deeptutor.edutrilha.contexto.avaliacao import ler_estacao
from deeptutor.edutrilha.contexto.bloco import (
    descritores_frageis_do_grupo,
    estacoes_da_turma,
    proxima_estacao,
)
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.contexto.turma import ler_turma, nomes_dos_codigos
from deeptutor.edutrilha.papel import turmas_da_tela

logger = logging.getLogger(__name__)
router = APIRouter()
MAX_CODIGOS = 60


def _dados(turma_id: str, componente: str, faixa: str):
    ficha = turmas_da_tela()
    if ficha is None:
        return None, None, Selecao()
    selecao = Selecao.de_dict({"turma_id": turma_id, "componente": componente, "faixa": faixa})
    return ficha, (ler_estacao(ficha, selecao) if selecao.tem_estacao else None), selecao


@router.get("/turmas")
async def turmas_do_alcance():
    """Escolas e turmas do alcance, no formato da Ficha da tela. Só para quem vê turmas; senão vazio."""
    import asyncio

    from deeptutor.edutrilha.ficha.api import _ficha_dict

    try:
        ficha = await asyncio.to_thread(turmas_da_tela)
        return {"ficha": _ficha_dict(ficha) if ficha is not None else None}
    except Exception:
        logger.warning("contexto: erro nas turmas do alcance", exc_info=True)
        return {"ficha": None}


@router.get("/estacao")
async def estacao(turma_id: str = Query(...), componente: str = Query(...), faixa: str = Query(...)):
    try:
        ficha, dados, selecao = _dados(turma_id, componente, faixa)
        if dados is None or ficha is None:
            return {"disponivel": False}
        turma = next(t for t in ficha.turmas if t.turma_id == selecao.turma_id)
        proxima = proxima_estacao(turma, selecao.componente, selecao.faixa)
        atual = next(
            (f for f in estacoes_da_turma(turma) if f.componente.upper() == selecao.componente and f.faixa == selecao.faixa),
            None,
        )
        com_resultado = tuple(a for a in dados.alunos if a.tem_resultado)
        return {
            "disponivel": True,
            "nome": atual.nome if atual else "",
            "alunos": len(dados.alunos),
            "sem_resultado": len(dados.alunos) - len(com_resultado),
            "proxima": proxima.nome if proxima else None,
            "demonstracao": dados.demonstracao,
            "descritores": [
                {
                    "codigo": c,
                    "descricao": dados.descritores[c].descricao if c in dados.descritores else "",
                    "acerto_pct": round(taxa * 100),
                }
                for c, taxa in descritores_frageis_do_grupo(com_resultado)
            ],
        }
    except Exception:
        logger.warning("contexto: erro no resumo da estação", exc_info=True)
        return {"disponivel": False}


@router.get("/parceiro")
async def parceiro_da_tela(
    turma_id: str = Query("", max_length=40),
    componente: str = Query("", max_length=8),
    faixa: str = Query("", max_length=8),
    modo: str = Query("", max_length=16),
):
    """Quem vai responder o próximo turno, para a tela mostrar abaixo da caixa de texto (spec 20261226-1810).

    Passa pela mesma decisão do turno (``ligacao.destino``), com a seleção e o modo da tela. ``{"parceiro": null}``
    quando o turno não vai a um parceiro.
    """
    import asyncio

    from deeptutor.edutrilha.contexto.ligacao import destino
    from deeptutor.edutrilha.papel import MODO_CHAVE, papel_da_tela
    from deeptutor.multi_user.partner_access import visible_partner_cards

    def ler() -> dict | None:
        selecao = {k: v for k, v in (("turma_id", turma_id), ("componente", componente), ("faixa", faixa)) if v}
        config = {"edutrilha_contexto": selecao, **({MODO_CHAVE: modo} if modo else {})}
        pid, _ = destino(papel_da_tela(), {"config": config})
        if not pid:
            return None
        cartao = next((p for p in visible_partner_cards() if p.get("partner_id") == pid), None)
        return {"id": pid, "nome": str((cartao or {}).get("name") or pid)}

    try:
        return {"parceiro": await asyncio.to_thread(ler)}
    except Exception:
        logger.warning("contexto: erro ao saber o parceiro da tela", exc_info=True)
        return {"parceiro": None}


@router.get("/nomes")
async def nomes(codigos: str = Query("", max_length=1500)):
    """Nome de cada identificador pedido, só dos alunos das turmas da própria Ficha. O modelo nunca recebe isto."""
    try:
        pedidos = [c for c in dict.fromkeys(codigos.split(",")) if cod.PADRAO.fullmatch(c)][:MAX_CODIGOS]
        ficha = turmas_da_tela() if pedidos else None
        if ficha is None:
            return {"nomes": {}}
        return {"nomes": nomes_dos_codigos(ficha, pedidos) or {}}
    except Exception:
        logger.warning("contexto: erro nos nomes dos alunos", exc_info=True)
        return {"nomes": {}}


@router.get("/turma/{turma_id}")
async def turma(turma_id: str):
    """Página da turma. Só para turma da Ficha da própria conta; senão ``{"disponivel": false}``."""
    try:
        selecao = Selecao.de_dict({"turma_id": turma_id})
        ficha = turmas_da_tela() if selecao.tem_turma else None
        if ficha is None:
            return {"disponivel": False}
        pagina = ler_turma(ficha, selecao.turma_id)
        return pagina or {"disponivel": False}
    except Exception:
        logger.warning("contexto: erro na página da turma", exc_info=True)
        return {"disponivel": False}


@router.get("/figura/{questao_id}.svg")
async def figura(questao_id: str):
    """SVG de uma questão do banco. Questões são compartilhadas; basta estar logado. Servido como imagem isolada."""
    import asyncio

    from deeptutor.edutrilha.banco_questoes import multiplicador, repositorio

    try:
        svg = await asyncio.to_thread(repositorio.figura_de, questao_id)
    except Exception:
        logger.warning("figura: banco indisponível", exc_info=False)
        svg = None
    if not svg or multiplicador.svg_invalido(svg):
        raise HTTPException(status_code=404, detail="Figura não encontrada")
    return Response(
        content=svg,
        media_type="image/svg+xml",
        headers={
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, max-age=3600",
        },
    )


@router.get("/folhas-do-banco")
async def folhas_do_banco(ids: str = Query(..., max_length=2000), titulo: str = Query("Questões", max_length=80)):
    """Folha do aluno e do professor refeitas do banco a partir dos ``[ID]`` da resposta.

    Garante na impressão o que o modelo às vezes encurta: ``[ID]``, descritor, nível, Bloom, gabarito e nota.
    Questões são compartilhadas; basta estar logado. Se algo falhar, a tela imprime o texto da resposta.
    """
    import asyncio
    import re

    from deeptutor.edutrilha.banco_questoes import cadernos, repositorio

    pedidos = []
    for i in ids.split(","):
        i = i.strip()
        if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{2,60}", i) and i not in pedidos:
            pedidos.append(i)
    pedidos = pedidos[:40]
    try:
        achadas = await asyncio.to_thread(repositorio.por_ids, pedidos)
    except Exception:
        logger.warning("folhas-do-banco: banco indisponível", exc_info=False)
        return {"disponivel": False}
    if not achadas:
        return {"disponivel": False}
    texto = cadernos.folhas(titulo.strip() or "Questões", "", achadas)
    aluno, _, prof = texto.partition("## Folha do professor")
    def corte(md: str) -> str:  # a tela já escreve título e linha de nome; aqui só o miolo
        linhas = [l for l in md.strip().splitlines()[1:] if not l.startswith(("**" + titulo.strip(), "*Nome", "*Caderno"))]
        return "\n".join(linhas).strip()

    return {
        "disponivel": True,
        "pedidos": len(pedidos),
        "encontrados": len(achadas),
        "aluno": corte(aluno),
        "professor": corte("## Folha do professor" + prof),
    }


@router.get("/turma/{turma_id}/pei/{codigo}")
async def pei_do_aluno(turma_id: str, codigo: str):
    """O PEI completo, como o professor vê no EduTrilha. Só da turma dele; nada é guardado nem logado."""
    import asyncio

    from deeptutor.edutrilha.contexto.pei import ler_pei_completo

    ficha = turmas_da_tela()
    if ficha is None:
        raise HTTPException(status_code=403, detail="Só para professores")
    try:
        dados = await asyncio.to_thread(ler_pei_completo, ficha, turma_id, codigo)
    except Exception:
        dados = None
    if dados is None:
        raise HTTPException(status_code=404, detail="PEI indisponível")
    return Response(
        content=json.dumps(dados, ensure_ascii=False),
        media_type="application/json",
        headers={"Cache-Control": "no-store"},
    )

"""Rotas do contexto: ``/api/edutrilha/contexto``. Registradas em ``modules/manifests/server.json``.

* ``GET /estacao``  resumo do grupo da estação (sem alunos), para o widget;
* ``GET /nomes``    nomes dos identificadores ``ALUNO_...`` que a tela encontrou numa resposta (só para a tela);
* ``GET /figura/{questao_id}.svg``  figura (SVG validado) de uma questão do banco, para a impressão;
* ``GET /folhas-do-banco``  folhas aluno/professor refeitas do banco pelos [ID], para a impressão;
* ``GET /turma/{id}/pei/{codigo}``  PEI inteiro, só para o professor da turma, só para a tela (nunca vai ao modelo);
* ``GET /turma/{id}``  página da turma: detalhes, período letivo, estações e alunos pelo nome.

Só leitura; a turma é conferida contra a Ficha do próprio professor. Falha vira resposta vazia.
"""

from __future__ import annotations

import json
import logging

from fastapi import APIRouter, HTTPException, Query, Response

from deeptutor.edutrilha.contexto import codigos as cod
from deeptutor.edutrilha.contexto.avaliacao import ler_estacao
from deeptutor.edutrilha.contexto.bloco import descritores_frageis_do_grupo, estacoes_da_turma, proxima_estacao
from deeptutor.edutrilha.contexto.ligacao import e_docente, ficha_da_conta
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.contexto.turma import ler_turma, nomes_dos_codigos
from deeptutor.multi_user.context import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()
MAX_CODIGOS = 60


def _dados(turma_id: str, componente: str, faixa: str):
    user = get_current_user()
    if not e_docente():
        return None, None, Selecao()
    selecao = Selecao.de_dict({"turma_id": turma_id, "componente": componente, "faixa": faixa})
    ficha = ficha_da_conta(user.id)
    return ficha, (ler_estacao(ficha, selecao) if selecao.tem_estacao else None), selecao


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


@router.get("/nomes")
async def nomes(codigos: str = Query("", max_length=1500)):
    """Nome de cada identificador pedido, só dos alunos das turmas da própria Ficha. O modelo nunca recebe isto."""
    try:
        user = get_current_user()
        pedidos = [c for c in dict.fromkeys(codigos.split(",")) if cod.PADRAO.fullmatch(c)][:MAX_CODIGOS]
        if user.is_admin or not pedidos:
            return {"nomes": {}}
        return {"nomes": nomes_dos_codigos(ficha_da_conta(user.id), pedidos) or {}}
    except Exception:
        logger.warning("contexto: erro nos nomes dos alunos", exc_info=True)
        return {"nomes": {}}


@router.get("/turma/{turma_id}")
async def turma(turma_id: str):
    """Página da turma. Só para turma da Ficha da própria conta; senão ``{"disponivel": false}``."""
    try:
        user = get_current_user()
        selecao = Selecao.de_dict({"turma_id": turma_id})
        if user.is_admin or not selecao.tem_turma:
            return {"disponivel": False}
        pagina = ler_turma(ficha_da_conta(user.id), selecao.turma_id)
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

    if not e_docente():
        raise HTTPException(status_code=403, detail="Só para professores")
    ficha = ficha_da_conta(get_current_user().id)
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

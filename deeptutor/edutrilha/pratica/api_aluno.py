"""Rotas do aluno: ``/api/edutrilha/aluno`` (spec 20261227-0037, D2, D4, D6). Registradas em ``server.json`` como
``public``: o aluno não tem token do DeepTutor. Toda rota, menos a entrada, exige a sessão ``et_aluno``
(``sessao.aluno_da_sessao``); turma e aluno vêm SÓ da sessão, nunca do navegador.

Nenhuma rota chama modelo de IA.
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import logging
import threading
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

from deeptutor.edutrilha.login import client_origin
from deeptutor.edutrilha.pratica.anos import ano_avaliado, tipo_do_ano
from deeptutor.edutrilha.pratica import codigos, jogo, nivel_leve, ordem, quizzes, ranking, repositorio, sessao, sessoes
from deeptutor.edutrilha.pratica.banco import BancoIndisponivel, cursor, linhas
from deeptutor.edutrilha.pratica.questoes import BANCO, LETRAS, descricao_do_descritor, publica, resolucao
from deeptutor.edutrilha.pratica.sessao import Aluno, aluno_da_sessao
from deeptutor.edutrilha.throttle import Throttle

logger = logging.getLogger(__name__)
router = APIRouter()

entrada_throttle = Throttle()
RECUSA = "Código não encontrado ou vencido. Confira com o professor."
COMPONENTES = {"LP": "Língua Portuguesa", "MT": "Matemática"}


def _indisponivel() -> HTTPException:
    return HTTPException(status_code=503, detail="Prática indisponível no momento. Tente de novo em instantes.")


async def _rodar(funcao, *args):
    """Roda fora do laço; recusa (HTTPException) passa, qualquer outro erro vira 503 sem detalhe."""
    try:
        return await asyncio.to_thread(funcao, *args)
    except HTTPException:
        raise
    except BancoIndisponivel:
        raise _indisponivel() from None
    except Exception as exc:
        logger.warning("pratica: erro %s", type(exc).__name__)
        raise _indisponivel() from None


def _chave_do_aluno(codigo_id: str, estudante_id: str) -> str:
    return hmac.new(sessao.chave(), f"aluno:{codigo_id}:{estudante_id}".encode(), hashlib.sha256).hexdigest()[:24]


def _origem(request: Request) -> str:
    return f"aluno:{client_origin(request) or 'desconhecida'}"


# --- entrada --------------------------------------------------------------------------------------------------


class PedidoEntrar(BaseModel):
    codigo: str = Field(..., max_length=20)


class PedidoEscolher(BaseModel):
    codigo: str = Field(..., max_length=20)
    chave: str = Field(..., max_length=64)


def _codigo_ou_recusa(texto: str, request: Request) -> codigos.Codigo:
    origem = _origem(request)
    if entrada_throttle.blocked(origem):
        raise HTTPException(status_code=429, detail="Muitas tentativas. Espere alguns minutos.")
    codigo = codigos.pelo_texto(texto)
    turma = repositorio.turma(codigo.turma_id) if codigo else None
    if codigo is None or not repositorio.tem_pratica(turma):
        entrada_throttle.failure(origem)
        raise HTTPException(status_code=400, detail=RECUSA)
    return codigo


@router.post("/entrar")
async def entrar(pedido: PedidoEntrar, request: Request):
    """Código da turma → a turma e os nomes dos alunos para escolher."""
    codigo = await _rodar(_codigo_ou_recusa, pedido.codigo, request)
    turma = await _rodar(repositorio.turma, codigo.turma_id)
    alunos = await _rodar(repositorio.alunos_da_turma, codigo.turma_id)
    return {
        "turma": {"nome": turma["nome"], "escola": turma["escola"]},
        "alunos": [{"chave": _chave_do_aluno(codigo.id, a.estudante_id), "nome": a.nome} for a in alunos],
    }


@router.post("/entrar/escolher")
async def escolher(pedido: PedidoEscolher, request: Request, response: Response):
    """O aluno escolheu o nome: grava a sessão (cookie ``et_aluno``)."""
    codigo = await _rodar(_codigo_ou_recusa, pedido.codigo, request)
    alunos = await _rodar(repositorio.alunos_da_turma, codigo.turma_id)
    escolhido = next(
        (a for a in alunos if hmac.compare_digest(_chave_do_aluno(codigo.id, a.estudante_id), pedido.chave)), None
    )
    if escolhido is None:
        entrada_throttle.failure(_origem(request))
        raise HTTPException(status_code=400, detail="Escolha o seu nome na lista.")
    # Sessão única (D15): o cookie que este navegador já tinha é "o mesmo aparelho", não conta como duplicada.
    no_navegador = sessao.ler(request.cookies.get(sessao.COOKIE))
    anterior = no_navegador.sessao_id if no_navegador and no_navegador.estudante_id == escolhido.estudante_id else None
    aberta = await _rodar(lambda: sessoes.abrir(escolhido.estudante_id, codigo.turma_id, anterior=anterior))
    if anterior:
        sessao.esquecer_sessao(anterior)
    sessao.gravar_cookie(response, sessao.emitir(escolhido.estudante_id, codigo.turma_id, codigo.id, aberta.id))
    return {"ok": True, "nome": escolhido.nome}


@router.post("/sair")
async def sair(request: Request, response: Response):
    aluno = sessao.ler(request.cookies.get(sessao.COOKIE))
    if aluno is not None:
        try:
            await asyncio.to_thread(sessoes.encerrar, aluno.sessao_id, "sair")
            sessao.esquecer_sessao(aluno.sessao_id)
        except Exception:
            logger.warning("pratica: não encerrou a sessão ao sair")
    sessao.apagar_cookie(response)
    return {"ok": True}


# --- prática --------------------------------------------------------------------------------------------------

def _nomes_dos_descritores(componente: str, ano: str = "9º ano") -> dict[str, str]:
    """Código → descrição (a leitura com cache mora em ``repositorio.descritores``, spec 20261227-1532)."""
    return repositorio.descritores(componente, ano)


def _ano_da_turma(turma_id: str) -> str:
    """O ano da turma do aluno; sem ele, nenhuma questão (P2: turma do ano X só vê questão do ano X)."""
    return str((repositorio.turma(turma_id) or {}).get("ano_escolar") or "")


def _candidatas(aluno: Aluno, componente: str | None, descritor: str | None):
    lib = repositorio.liberacoes(aluno.turma_id)
    return [
        item
        for item in BANCO.todos(_ano_da_turma(aluno.turma_id))
        if repositorio.liberada(lib, item.questao.componente, item.questao.descritor_codigo)
        and (componente is None or item.questao.componente == componente)
        and (descritor is None or item.questao.descritor_codigo == descritor)
    ]


def _inicio(aluno: Aluno) -> dict[str, Any]:
    eu = repositorio.aluno_ativo(aluno.turma_id, aluno.estudante_id)
    if eu is None:
        raise HTTPException(status_code=401, detail="Você não está mais nesta turma. Fale com o professor.")
    turma = repositorio.turma(aluno.turma_id) or {}
    lib = repositorio.liberacoes(aluno.turma_id)
    resumo = repositorio.resumo_do_aluno(aluno.estudante_id)
    componentes = []
    for sigla, nome in COMPONENTES.items():
        liberadas = sum(
            1 for item in BANCO.todos(turma.get("ano_escolar") or "")
            if item.questao.componente == sigla
            and repositorio.liberada(lib, sigla, item.questao.descritor_codigo)
        )
        r = resumo.get(sigla, {"feitas": 0, "certas": 0, "descritores": []})
        componentes.append({"componente": sigla, "nome": nome, "liberadas": liberadas, **r})
    return {
        "nome": eu.nome,
        "turma": {"nome": turma.get("nome", ""), "escola": turma.get("escola", "")},
        "componentes": componentes,
        "sessao_vence": int(aluno.vence),
    }


@router.get("/inicio")
async def inicio(aluno: Aluno = Depends(aluno_da_sessao)):
    return await _rodar(_inicio, aluno)


def _componente(valor: str | None) -> str | None:
    if valor is None or valor == "":
        return None
    if valor not in COMPONENTES:
        raise HTTPException(status_code=400, detail="Componente desconhecido.")
    return valor


@router.get("/descritores")
async def descritores(componente: str = Query(...), aluno: Aluno = Depends(aluno_da_sessao)):
    comp = _componente(componente)

    def montar():
        codigos_liberados = sorted(
            {item.questao.descritor_codigo for item in _candidatas(aluno, comp, None)},
            key=lambda c: (len(c), c),
        )
        nomes = _nomes_dos_descritores(comp, ano_avaliado(_ano_da_turma(aluno.turma_id)))
        return {"descritores": [{"codigo": c, "descricao": nomes.get(c, "")} for c in codigos_liberados]}

    return await _rodar(montar)


def _niveis_do_ano_leve(aluno: Aluno, componente: str | None) -> frozenset[int]:
    """No ano leve, o nível do aluno (últimas respostas) sobe as questões desse nível (spec 20261227-1700, D5)."""
    if not componente or tipo_do_ano(_ano_da_turma(aluno.turma_id)) != "leve":
        return frozenset()
    acertos = repositorio.ultimas_respostas(aluno.estudante_id, componente, nivel_leve.JANELA)
    return nivel_leve.niveis_da_questao(nivel_leve.nivel_do_aluno(acertos))


@router.get("/proxima")
async def proxima(
    componente: str | None = Query(None),
    descritor: str | None = Query(None, max_length=10),
    pular: str | None = Query(None, max_length=64),
    aluno: Aluno = Depends(aluno_da_sessao),
):
    """A próxima questão pela ordem do aluno; ``pular`` = a chave da questão que acabou de ver (não repetir já)."""
    comp = _componente(componente)

    def escolher_questao():
        candidatas = _candidatas(aluno, comp, descritor or None)
        if not candidatas:
            return {"questao": None, "motivo": "sem_liberacao"}
        hist = repositorio.historico(aluno.estudante_id)
        por_id = {item.questao.id: item for item in candidatas}
        ids = ordem.ordenar(
            aluno.estudante_id,
            ((i.questao.id, i.questao.nivel, i.questao.descritor_codigo) for i in candidatas),
            hist,
            niveis_da_estacao=_niveis_do_ano_leve(aluno, comp),
        )
        for qid in ids:
            if por_id[qid].chave != pular:
                return {"questao": publica(por_id[qid]), "ja_feita": qid in hist}
        return {"questao": publica(por_id[ids[0]]), "ja_feita": ids[0] in hist}

    return await _rodar(escolher_questao)


class PedidoResponder(BaseModel):
    questao: str = Field(..., max_length=64)
    alternativa: str = Field(..., max_length=1)


@router.post("/responder")
async def responder(pedido: PedidoResponder, aluno: Aluno = Depends(aluno_da_sessao)):
    """Confere com o gabarito (sem IA), grava a tentativa e devolve o gabarito e a resolução."""
    alternativa = pedido.alternativa.upper()

    def conferir():
        item = BANCO.pela_chave(pedido.questao)
        lib = repositorio.liberacoes(aluno.turma_id)
        if item is None or not repositorio.liberada(lib, item.questao.componente, item.questao.descritor_codigo):
            raise HTTPException(status_code=404, detail="Questão não encontrada.")
        q = item.questao
        if alternativa not in LETRAS[: len(q.alternativas)]:
            raise HTTPException(status_code=400, detail="Escolha uma das alternativas.")
        acertou = alternativa == q.gabarito
        primeira = repositorio.gravar_tentativa(
            aluno.estudante_id, aluno.turma_id, q.id, q.componente, q.descritor_codigo, alternativa, acertou
        )
        return {
            "acertou": acertou,
            "gabarito": q.gabarito,
            "resolucao": resolucao(q.nota_pedagogica),
            "primeira": primeira,
        }

    return await _rodar(conferir)


@router.get("/figura/{chave}.svg")
async def figura(chave: str, aluno: Aluno = Depends(aluno_da_sessao)):
    """Figura da questão como imagem isolada (mesmas proteções da impressão)."""
    from deeptutor.edutrilha.banco_questoes import multiplicador

    item = await _rodar(BANCO.pela_chave, chave)
    svg = item.questao.figura_svg if item else None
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


# --- quiz do aluno (spec 20261227-0954, D4 e D6) ------------------------------------------------------------------


def _quiz_da_sessao(aluno: Aluno, quiz_id: str) -> quizzes.Quiz:
    """O quiz, só se for da turma da sessão e já tiver aberto; senão 404 (não diz que existe)."""
    quiz = quizzes.ler(quiz_id)
    if quiz is None or quiz.turma_id != aluno.turma_id or quiz.estado() == "agendado":
        raise HTTPException(status_code=404, detail="Quiz não encontrado.")
    return quiz


def _ordem(quiz: quizzes.Quiz, aluno: Aluno) -> list[str]:
    return quizzes.ordem_do_aluno(quiz.id, aluno.estudante_id, quizzes.questoes_do_quiz(quiz.id), sessao.chave())


@router.get("/quizzes")
async def meus_quizzes(aluno: Aluno = Depends(aluno_da_sessao)):
    return await _rodar(lambda: {"quizzes": quizzes.para_o_aluno(aluno.turma_id, aluno.estudante_id)})


@router.get("/quizzes/{quiz_id}/proxima")
async def proxima_do_quiz(quiz_id: str, aluno: Aluno = Depends(aluno_da_sessao)):
    """A próxima questão do quiz ainda não respondida, no formato público (sem id nem gabarito)."""

    def escolher_questao():
        quiz = _quiz_da_sessao(aluno, quiz_id)
        ids = _ordem(quiz, aluno)
        feitas = quizzes.respostas_do_aluno(quiz.id, aluno.estudante_id)
        progresso = {"respondidas": len(feitas), "total": len(ids)}
        if quiz.estado() == "encerrado":
            return {"questao": None, "encerrado": True, "quiz": quiz.para_tela(), **progresso}
        for qid in ids:
            if qid not in feitas:
                item = BANCO.pelo_id(qid)
                if item is not None:
                    return {"questao": publica(item), "numero": len(feitas) + 1, "quiz": quiz.para_tela(), **progresso}
        return {"questao": None, "terminou": True, "quiz": quiz.para_tela(), **progresso}

    return await _rodar(escolher_questao)


@router.post("/quizzes/{quiz_id}/responder")
async def responder_no_quiz(quiz_id: str, pedido: PedidoResponder, aluno: Aluno = Depends(aluno_da_sessao)):
    """Uma resposta por questão no quiz; devolve o gabarito e a resolução (decisão de 27/12)."""
    alternativa = pedido.alternativa.upper()

    def conferir():
        quiz = _quiz_da_sessao(aluno, quiz_id)
        if quiz.estado() != "aberto":
            raise HTTPException(status_code=409, detail="Este quiz já foi encerrado.")
        item = BANCO.pela_chave(pedido.questao)
        if item is None or item.questao.id not in quizzes.questoes_do_quiz(quiz.id):
            raise HTTPException(status_code=404, detail="Questão não encontrada.")
        q = item.questao
        if alternativa not in LETRAS[: len(q.alternativas)]:
            raise HTTPException(status_code=400, detail="Escolha uma das alternativas.")
        acertou = alternativa == q.gabarito
        try:
            lance = repositorio.gravar_tentativa(
                aluno.estudante_id, aluno.turma_id, q.id, q.componente, q.descritor_codigo, alternativa, acertou,
                quiz_id=quiz.id, **({"jogo": True} if quiz.modo_jogo else {}),
            )
        except repositorio.JaRespondida:
            raise HTTPException(status_code=409, detail="Você já respondeu esta questão no quiz.") from None
        saida = {"acertou": acertou, "gabarito": q.gabarito, "resolucao": resolucao(q.nota_pedagogica), "primeira": True}
        if quiz.modo_jogo and isinstance(lance, jogo.Lance):
            saida["jogo"] = {"ganhou": lance.pontos, "total": lance.total, "sequencia": lance.sequencia,
                             "dificil": lance.dificil}
        return saida

    return await _rodar(conferir)


@router.get("/quizzes/{quiz_id}/resultado")
async def resultado_do_quiz(quiz_id: str, aluno: Aluno = Depends(aluno_da_sessao)):
    """Acertos e, por questão já respondida, a marcada, a certa e a resolução (as não respondidas, sem gabarito)."""

    def montar():
        quiz = _quiz_da_sessao(aluno, quiz_id)
        ids = _ordem(quiz, aluno)
        feitas = quizzes.respostas_do_aluno(quiz.id, aluno.estudante_id)
        itens = []
        for numero, qid in enumerate(ids, start=1):
            item = BANCO.pelo_id(qid)
            if item is None:
                continue
            r = feitas.get(qid)
            itens.append({
                "numero": numero,
                "descritor": item.questao.descritor_codigo,
                "descricao_do_descritor": descricao_do_descritor(item.questao.componente, item.questao.descritor_codigo),
                "enunciado": item.questao.enunciado,
                "respondida": r is not None,
                "alternativa": r["alternativa"] if r else None,
                "acertou": bool(r["acertou"]) if r else None,
                "gabarito": item.questao.gabarito if r else None,
                "resolucao": resolucao(item.questao.nota_pedagogica) if r else None,
            })
        saida = {
            "quiz": quiz.para_tela(),
            "total": len(ids),
            "respondidas": len(feitas),
            "certas": sum(1 for r in feitas.values() if r["acertou"]),
            "questoes": itens,
        }
        if quiz.modo_jogo:
            saida["jogo"] = quizzes.jogo_do_aluno(quiz.id, aluno.estudante_id, len(ids))
        if ranking.mostra_ao_aluno(quiz):  # spec 20261227-1532 (D10): top 5 com nome curto, sem id nem código
            saida["ranking"] = ranking.para_o_aluno(ranking.do_quiz(quiz, cache=True), aluno.estudante_id)
        return saida

    return await _rodar(montar)


@router.get("/quizzes/{quiz_id}/posicao")
async def posicao_no_quiz(quiz_id: str, aluno: Aluno = Depends(aluno_da_sessao)):
    """Como o aluno está diante da turma no quiz (spec 20261227-1343, D3): só números, nenhum colega identificável."""

    def montar():
        quiz = _quiz_da_sessao(aluno, quiz_id)
        if not quiz.modo_jogo:
            raise HTTPException(status_code=404, detail="Este quiz não tem modo jogo.")
        return quizzes.posicao(quiz.id, aluno.estudante_id)

    return await _rodar(montar)

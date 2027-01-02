"""Rotas do professor: ``/api/edutrilha/pratica`` (spec 20261227-0037, D4 e D7). Registradas em ``server.json`` como
``authenticated`` (conta do DeepTutor). A turma é sempre conferida contra o alcance do papel da tela
(``papel.turmas_da_tela``: as turmas do professor, ou as da escola/rede do gestor no modo professor).
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
import logging
import re
from typing import Any
from urllib.parse import urlencode

from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field

from deeptutor.edutrilha.pratica import (
    banco_de_questoes,
    calendario_do_professor as calendario,
    codigos,
    jogo,
    painel,
    quizzes,
    ranking,
    repositorio,
    sessoes,
)
from deeptutor.edutrilha.pratica.api_aluno import COMPONENTES
from deeptutor.edutrilha.pratica.banco import BancoIndisponivel
from deeptutor.edutrilha.pratica.anos import ano_avaliado
from deeptutor.edutrilha.uso.registrar import registrar as registrar_uso
from deeptutor.edutrilha.pratica.questoes import BANCO

logger = logging.getLogger(__name__)
router = APIRouter()

# Quem diz quais anos têm prática é pratica/anos.py (spec 20261227-1700, D1); a frase não cita ano.
SEM_PRATICA = "Por enquanto a Prática ainda não tem questões para o ano desta turma."


def _conta() -> str:
    from deeptutor.multi_user.context import get_current_user

    return get_current_user().id


def _turma_do_alcance(turma_id: str) -> dict[str, Any]:
    from deeptutor.edutrilha.papel import turmas_da_tela

    ficha = turmas_da_tela()
    if ficha is None or not any(t.turma_id == turma_id for t in ficha.turmas):
        raise HTTPException(status_code=403, detail="Turma fora do seu alcance.")
    turma = repositorio.turma(turma_id)
    if turma is None:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    return turma


async def _rodar(funcao, *args):
    try:
        return await asyncio.to_thread(funcao, *args)
    except HTTPException:
        raise
    except quizzes.Recusa as recusa:
        raise HTTPException(status_code=recusa.status, detail=recusa.mensagem) from None
    except Exception as exc:
        nome = "banco" if isinstance(exc, BancoIndisponivel) else type(exc).__name__
        logger.warning("pratica (professor): erro %s", nome)
        raise HTTPException(status_code=503, detail="Prática indisponível no momento.") from None


def _codigo_dict(c: codigos.Codigo | None) -> dict[str, Any] | None:
    return {"codigo": c.codigo, "vence_em": c.vence_em.isoformat()} if c else None


def _duplicadas(turma_id: str) -> list[dict[str, Any]]:
    """Alunos que entraram em outro aparelho nos últimos 7 dias (D15). Nome só para a tela do professor."""
    vezes = sessoes.duplicadas(turma_id)
    if not vezes:
        return []
    nomes = {a.estudante_id: a.nome for a in repositorio.alunos_da_turma(turma_id)}
    return sorted(
        ({"nome": nomes[e], "vezes": n} for e, n in vezes.items() if e in nomes),
        key=lambda d: (-d["vezes"], d["nome"]),
    )


@router.get("/turmas/{turma_id}")
async def turma(turma_id: str):
    """O que a página da turma mostra: se a turma pode usar a Prática, o código ativo e as liberações."""

    def montar():
        dados = _turma_do_alcance(turma_id)
        pode = repositorio.tem_pratica(dados)
        return {
            "turma": dados,
            "pode": pode,
            "motivo": None if pode else SEM_PRATICA,
            "codigo": _codigo_dict(codigos.da_turma(turma_id)) if pode else None,
            "liberacoes": repositorio.liberacoes(turma_id, cache=False) if pode else [],
            "duplicadas": _duplicadas(turma_id) if pode else [],
            "niveis": _niveis_da_turma(turma_id, dados) if pode else None,
        }

    return await _rodar(montar)


def _niveis_da_turma(turma_id: str, dados: dict[str, Any]) -> dict[str, dict[str, int]] | None:
    """Ano leve: quantos alunos em cada nível, por componente (spec 20261227-1700, D5). Sem nomes, sem ranking."""
    from deeptutor.edutrilha.pratica import nivel_leve
    from deeptutor.edutrilha.pratica.anos import tipo_do_ano

    if tipo_do_ano(str(dados.get("ano_escolar") or "")) != "leve":
        return None
    ativos = {a.estudante_id for a in repositorio.alunos_da_turma(turma_id)}
    saida = {}
    for componente in COMPONENTES:
        por_aluno = {k: v for k, v in repositorio.ultimas_respostas_da_turma(turma_id, componente).items() if k in ativos}
        conta = nivel_leve.contagem(por_aluno.values())
        conta["sem_nivel"] += len(ativos) - len(por_aluno)
        saida[componente] = conta
    return saida


@router.get("/turmas/{turma_id}/resumo-da-pratica")
async def resumo_da_pratica(turma_id: str):
    """A linha do grupo "Prática no Tutor" fechado (spec 20261227-1532, D2): status, quizzes abertos e respostas."""

    def montar():
        dados = _turma_do_alcance(turma_id)
        nono = repositorio.tem_pratica(dados)
        if not nono:
            return {"tem_pratica": False, "nono_ano": False, "pronta": False, "quizzes_abertos": 0,
                    "quizzes_total": 0, "respostas_7d": 0}
        pronta = codigos.da_turma(turma_id) is not None and bool(repositorio.liberacoes(turma_id, cache=False))
        abertos, total, respostas = painel.contagens_da_pratica(turma_id)
        # ``nono_ano`` fica por compatibilidade; o que a tela lê é ``tem_pratica`` (spec 20261227-1608, D1).
        return {"tem_pratica": True, "nono_ano": True, "pronta": pronta, "quizzes_abertos": abertos,
                "quizzes_total": total, "respostas_7d": respostas}

    return await _rodar(montar)


@router.post("/turmas/{turma_id}/codigo")
async def gerar_codigo(turma_id: str):
    def gerar():
        if not repositorio.tem_pratica(_turma_do_alcance(turma_id)):
            raise HTTPException(status_code=400, detail=SEM_PRATICA)
        return {"codigo": _codigo_dict(codigos.gerar(turma_id, _conta()))}

    return await _rodar(gerar)


@router.delete("/turmas/{turma_id}/codigo")
async def desativar_codigo(turma_id: str):
    def desativar():
        _turma_do_alcance(turma_id)
        return {"desativados": codigos.desativar(turma_id)}

    return await _rodar(desativar)


class PedidoLiberar(BaseModel):
    componente: str = Field(..., max_length=2)
    descritor: str | None = Field(None, max_length=10)
    # Vários assuntos de uma vez (spec 20261227-1532, R5); ``descritor`` único continua valendo.
    descritores: list[str] | None = Field(None, max_length=60)


@router.post("/turmas/{turma_id}/liberacoes")
async def liberar(turma_id: str, pedido: PedidoLiberar):
    if pedido.componente not in COMPONENTES:
        raise HTTPException(status_code=400, detail="Componente desconhecido.")
    descritor = (pedido.descritor or "").strip().upper() or None
    varios = sorted({d.strip().upper() for d in (pedido.descritores or []) if d and d.strip()}, key=lambda d: (len(d), d))

    def criar():
        dados = _turma_do_alcance(turma_id)
        if not repositorio.tem_pratica(dados):
            raise HTTPException(status_code=400, detail=SEM_PRATICA)
        nome_da_turma = str(dados.get("nome") or "")
        no_banco = {i.questao.descritor_codigo for i in BANCO.todos(str(dados.get("ano_escolar") or ""))
                    if i.questao.componente == pedido.componente}
        if varios:
            fora = [d for d in varios if d not in no_banco]
            if fora:
                raise HTTPException(status_code=400, detail=f"Não há questões no banco para: {', '.join(fora)}.")
            ja = {
                lib["descritor"] for lib in repositorio.liberacoes(turma_id, cache=False)
                if lib["componente"] == pedido.componente and not lib["por_estacao"]
            }
            novos = [d for d in varios if d not in ja]
            ids = [repositorio.liberar(turma_id, pedido.componente, d, _conta()) for d in novos]
            if novos:  # spec 20261227-1608 (R3.4): a prática liberada vai ao calendário do professor
                calendario.liberado(_conta(), turma_id, nome_da_turma,
                                    calendario.texto_da_liberacao(pedido.componente, novos))
                registrar_uso("pratica", conta=_conta(), turma_id=turma_id,
                              ano_escolar=str(dados.get("ano_escolar") or ""))
            return {"ids": ids, "liberados": novos, "ja_estavam": [d for d in varios if d in ja]}
        if descritor and descritor not in no_banco:
            raise HTTPException(status_code=400, detail="Não há questões desse descritor no banco.")
        novo_id = repositorio.liberar(turma_id, pedido.componente, descritor, _conta())
        registrar_uso("pratica", conta=_conta(), turma_id=turma_id, ano_escolar=str(dados.get("ano_escolar") or ""))
        calendario.liberado(_conta(), turma_id, nome_da_turma,
                            calendario.texto_da_liberacao(pedido.componente, [descritor] if descritor else None))
        return {"id": novo_id}

    return await _rodar(criar)


@router.delete("/turmas/{turma_id}/liberacoes/{liberacao_id}")
async def retirar(turma_id: str, liberacao_id: str):
    def tirar():
        _turma_do_alcance(turma_id)
        if not repositorio.retirar(turma_id, liberacao_id):
            raise HTTPException(status_code=404, detail="Liberação não encontrada.")
        return {"ok": True}

    return await _rodar(tirar)


@router.get("/descritores")
async def descritores(
    componente: str = Query(...),
    ano: str = Query("9º ano", max_length=20),
    todos: bool = False,
    turma_id: str | None = Query(None, max_length=64),
):
    """Descritores do componente com a descrição e as questões no banco.

    Sem ``todos``: só os que têm questão (para liberar e montar quiz). Com ``todos``: também os que só existem no
    EduTrilha, para o detalhe do descritor (spec 20261227-1532, D3)."""
    if componente not in COMPONENTES:
        raise HTTPException(status_code=400, detail="Componente desconhecido.")

    def montar():
        _alcance()
        # Com a turma, vale o ano dela (spec 20261227-1700, D2); o ``ano`` solto fica para quem não tem turma.
        rotulo = ano_avaliado(_turma_do_alcance(turma_id).get("ano_escolar")) if turma_id else ano_avaliado(ano)
        contagem: dict[str, int] = {}
        for item in BANCO.todos(rotulo):
            if item.questao.componente == componente:
                contagem[item.questao.descritor_codigo] = contagem.get(item.questao.descritor_codigo, 0) + 1
        nomes = repositorio.descritores(componente, rotulo)
        codigos_ = set(contagem) | (set(nomes) if todos else set())
        return {
            "descritores": [
                {"codigo": c, "descricao": nomes.get(c, ""), "questoes": contagem.get(c, 0)}
                for c in sorted(codigos_, key=lambda c: (len(c), c))
            ]
        }

    return await _rodar(montar)


# --- banco de questões à vista (spec 20261227-0954, D2) -----------------------------------------------------------


def _alcance() -> list[dict[str, str]]:
    """As turmas do alcance (id e nome); sem nenhuma, 403: o banco de questões é só de quem tem turma."""
    from deeptutor.edutrilha.papel import turmas_da_tela

    ficha = turmas_da_tela()
    turmas = [{"id": t.turma_id, "nome": t.nome} for t in (ficha.turmas if ficha else ())]
    if not turmas:
        raise HTTPException(status_code=403, detail="O banco de questões é para quem tem turma.")
    return turmas


@router.get("/questoes")
async def banco(
    componente: str | None = Query(None, max_length=2),
    ano: str | None = Query(None, max_length=20),
    descritor: str | None = Query(None, max_length=10),
    nivel: int | None = Query(None, ge=0, le=12),
    origem: str | None = Query(None, max_length=20),
    busca: str | None = Query(None, max_length=120),
    pagina: int = Query(1, ge=1, le=1000),
):
    """Lista do banco de questões, com filtros e as contagens por descritor (R7.1, R7.3)."""
    filtro = banco_de_questoes.Filtro(
        componente or None, ano or None, (descritor or "").upper() or None, nivel, origem or None, busca, pagina
    )

    def montar():
        turmas = _alcance()
        return {**banco_de_questoes.listar(filtro), "origens": banco_de_questoes.ORIGENS, "turmas": turmas}

    return await _rodar(montar)


@router.get("/questoes/{questao_id}")
async def uma_questao(questao_id: str):
    """A questão inteira (com gabarito e resolução) e o uso dela nas turmas do alcance (R7.2, R7.4)."""

    def montar():
        turmas = _alcance()
        q = banco_de_questoes.questao(questao_id)
        if q is None:
            raise HTTPException(status_code=404, detail="Questão não encontrada.")
        uso = painel.questoes([t["id"] for t in turmas], None, questao_id=questao_id)
        return {"questao": q, "uso": uso[0] if uso else None}

    return await _rodar(montar)


@router.get("/questoes/{questao_id}/figura.svg")
async def figura_da_questao(questao_id: str):
    from deeptutor.edutrilha.banco_questoes import multiplicador

    def ler():
        _alcance()
        item = BANCO.pelo_id(questao_id)
        return item.questao.figura_svg if item else None

    svg = await _rodar(ler)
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


# --- acompanhamento (spec 20261227-0954, D3 e D5) ------------------------------------------------------------------


def _nomes_e_codigos(turma_id: str) -> tuple[dict[str, str], dict[str, str]]:
    """estudante → nome (só para a tela) e estudante → código ``ALUNO_…`` (o que vai no endereço)."""
    from deeptutor.edutrilha.contexto.codigos import codigo_do_aluno

    nomes = {a.estudante_id: a.nome for a in repositorio.alunos_da_turma(turma_id)}
    return nomes, {e: codigo_do_aluno(e) for e in nomes}


@router.get("/turmas/{turma_id}/acompanhamento")
async def acompanhamento(turma_id: str, periodo: str = Query("30", max_length=5)):
    """Visão geral da turma (R5): resumo, por descritor, por semana e a lista de alunos (com quem não praticou)."""
    dias = painel.dias_do_periodo(periodo)

    def montar():
        _turma_do_alcance(turma_id)
        nomes, codigos_ = _nomes_e_codigos(turma_id)
        por_aluno = painel.alunos(turma_id, dias)
        lista = []
        for e, nome in nomes.items():
            a = por_aluno.get(e)
            lista.append({"codigo": codigos_[e], "nome": nome, "praticou": a is not None, **(a or {
                "ultima": None, "respostas": 0, "feitas": 0, "certas": 0, "acerto": None, "componentes": {}})})
        return {
            "periodo": periodo,
            "resumo": painel.resumo_da_turma(turma_id, dias),
            "por_descritor": painel.por_descritor([turma_id], dias),
            "por_semana": painel.por_semana([turma_id], dias),
            "alunos": lista,
            "praticaram": sum(1 for a in lista if a["praticou"]),
            "total_alunos": len(lista),
        }

    return await _rodar(montar)


def _visao_das_questoes(turma_ids, periodo, componente, descritor, origem, ordem):
    dias = painel.dias_do_periodo(periodo)
    lista = painel.questoes(turma_ids, dias, componente=componente or None,
                            descritor=(descritor or "").upper() or None, origem=origem or None)
    return {"periodo": periodo, "questoes": painel.ordenar_questoes(lista, ordem)[:200], "total": len(lista)}


@router.get("/turmas/{turma_id}/questoes")
async def questoes_da_turma(
    turma_id: str,
    periodo: str = Query("30", max_length=5),
    componente: str | None = Query(None, max_length=2),
    descritor: str | None = Query(None, max_length=10),
    origem: str | None = Query(None, max_length=40),
    ordem: str = Query("mais_erradas", max_length=20),
):
    """Visão das questões da turma (R4)."""

    def montar():
        _turma_do_alcance(turma_id)
        return _visao_das_questoes([turma_id], periodo, componente, descritor, origem, ordem)

    return await _rodar(montar)


@router.get("/alcance/questoes")
async def questoes_do_alcance(
    periodo: str = Query("30", max_length=5),
    componente: str | None = Query(None, max_length=2),
    descritor: str | None = Query(None, max_length=10),
    ordem: str = Query("mais_erradas", max_length=20),
):
    """Visão das questões em todas as turmas do alcance (R4.1)."""

    def montar():
        turmas = _alcance()
        return _visao_das_questoes([t["id"] for t in turmas], periodo, componente, descritor, None, ordem)

    return await _rodar(montar)


def _edutrilha_do_aluno(estudante_id: str) -> dict[str, Any] | None:
    """O bloco do EduTrilha na página do aluno (spec 20261227-1532, D1); se a leitura falhar, ``None`` sem derrubar
    a página."""
    try:
        return repositorio.edutrilha_do_aluno(repositorio.resultados_do_aluno(estudante_id))
    except Exception as exc:
        logger.warning("pratica (professor): EduTrilha do aluno indisponível (%s)", type(exc).__name__)
        return None


@router.get("/turmas/{turma_id}/alunos/{codigo}")
async def pagina_do_aluno(
    turma_id: str, codigo: str, periodo: str = Query("tudo", max_length=5), pagina: int = Query(1, ge=1, le=500)
):
    """Página do aluno (R6): números, por componente e descritor, semanas, quizzes e tudo o que respondeu."""
    dias = painel.dias_do_periodo(periodo)

    def montar():
        dados = _turma_do_alcance(turma_id)
        nomes, codigos_ = _nomes_e_codigos(turma_id)
        estudante = next((e for e, c in codigos_.items() if c == codigo), None)
        if estudante is None:
            raise HTTPException(status_code=404, detail="Aluno não encontrado nesta turma.")
        return {
            "aluno": {"codigo": codigo, "nome": nomes[estudante]},
            "turma": {"id": turma_id, "nome": dados.get("nome", "")},
            "periodo": periodo,
            "resumo": painel.resumo_do_aluno(turma_id, estudante, dias),
            "por_descritor": painel.por_descritor([turma_id], dias, estudante_id=estudante),
            "por_semana": painel.por_semana([turma_id], dias, estudante_id=estudante),
            "quizzes": painel.quizzes_do_aluno(turma_id, estudante),
            "respostas": painel.tentativas_do_aluno(turma_id, estudante, pagina=pagina),
            "edutrilha": _edutrilha_do_aluno(estudante),
        }

    return await _rodar(montar)


# --- quiz do professor (spec 20261227-0954, D4 e R3) --------------------------------------------------------------


class PedidoQuiz(BaseModel):
    nome: str = Field(..., max_length=80)
    componente: str = Field(..., max_length=2)
    descritores: list[str] = Field(default_factory=list, max_length=40)
    quantidade: int = Field(10, ge=1, le=30)
    abre_em: datetime | None = None
    fecha_em: datetime
    questoes: list[str] | None = Field(None, max_length=30)
    modo_jogo: bool = True  # spec 20261227-1343
    ranking_para_alunos: bool = False  # spec 20261227-1532 (D10)


def _quiz_do_alcance(quiz_id: str) -> quizzes.Quiz:
    quiz = quizzes.ler(quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail="Quiz não encontrado.")
    _turma_do_alcance(quiz.turma_id)
    return quiz


@router.get("/turmas/{turma_id}/quizzes")
async def quizzes_da_turma(turma_id: str):
    def montar():
        _turma_do_alcance(turma_id)
        lista = painel.quizzes_da_turma(turma_id)
        agora = datetime.now(timezone.utc)
        for q in lista:
            fecha = datetime.fromisoformat(q["fecha_em"])
            abre = datetime.fromisoformat(q["abre_em"])
            q["estado"] = "encerrado" if q["encerrado_em"] or agora >= fecha else ("agendado" if agora < abre else "aberto")
        return {"quizzes": lista, "total_alunos": len(repositorio.alunos_da_turma(turma_id))}

    return await _rodar(montar)


@router.post("/turmas/{turma_id}/quizzes")
async def criar_quiz(turma_id: str, pedido: PedidoQuiz):
    def criar():
        dados = _turma_do_alcance(turma_id)
        if not repositorio.tem_pratica(dados):
            raise HTTPException(status_code=400, detail=SEM_PRATICA)
        abre = pedido.abre_em or datetime.now(timezone.utc)
        quiz = quizzes.criar(turma_id, pedido.nome, pedido.componente, pedido.descritores, pedido.quantidade, abre,
                             pedido.fecha_em, _conta(), pedido.questoes, modo_jogo=pedido.modo_jogo,
                             ranking_para_alunos=pedido.ranking_para_alunos)
        n = len(pedido.questoes) if pedido.questoes else pedido.quantidade
        calendario.quiz_criado(_conta(), quiz, str(dados.get("nome") or ""), n)  # spec 20261227-1608 (R3.2)
        registrar_uso("quiz", conta=_conta(), turma_id=turma_id, ano_escolar=str(dados.get("ano_escolar") or ""))
        return {"quiz": quiz.para_tela()}

    return await _rodar(criar)


def _faixa_da_nota(nota: int) -> str:
    for limite, rotulo in ((25, "0–25%"), (50, "26–50%"), (75, "51–75%")):
        if nota <= limite:
            return rotulo
    return "76–100%"


def _visao_do_quiz(quiz: quizzes.Quiz) -> dict[str, Any]:
    """Participação, notas, por questão (com alternativas), por descritor e os alunos com as respostas (R3)."""
    ids = quizzes.questoes_do_quiz(quiz.id)
    n = len(ids)
    respostas = painel.respostas_do_quiz(quiz.id)
    nomes, codigos_ = _nomes_e_codigos(quiz.turma_id)
    por_aluno: dict[str, dict[str, dict[str, Any]]] = {}
    em_ordem: dict[str, list[dict[str, Any]]] = {}
    for r in respostas:
        por_aluno.setdefault(r["estudante_id"], {})[r["questao_id"]] = r
        em_ordem.setdefault(r["estudante_id"], []).append(r)
    alunos = []
    for e, nome in nomes.items():
        dele = por_aluno.get(e, {})
        certas = sum(1 for r in dele.values() if r["acertou"])
        situacao = "terminou" if len(dele) >= n else ("em_andamento" if dele else "nao_comecou")
        alunos.append({
            "codigo": codigos_[e], "nome": nome, "situacao": situacao, "respondidas": len(dele), "certas": certas,
            "nota": round(100 * certas / n) if n and situacao == "terminou" else None,
            "respostas": {qid: {"alternativa": r["alternativa"], "acertou": r["acertou"]} for qid, r in dele.items()},
        })
        if quiz.modo_jogo:
            ordem_ = em_ordem.get(e, [])
            alunos[-1].update({
                "pontos": jogo.total(ordem_),
                "maior_sequencia": jogo.maior_sequencia([bool(r["acertou"]) for r in ordem_]),
                "conquistas": jogo.conquistas(ordem_, n),
            })
    terminaram = [a for a in alunos if a["situacao"] == "terminou"]
    distribuicao = {r: 0 for r in ("0–25%", "26–50%", "51–75%", "76–100%")}
    for a in terminaram:
        distribuicao[_faixa_da_nota(a["nota"])] += 1
    questoes_ = []
    por_descritor: dict[str, dict[str, int]] = {}
    for posicao, qid in enumerate(ids, start=1):
        item = BANCO.pelo_id(qid)
        dela = [r for r in respostas if r["questao_id"] == qid]
        alternativas: dict[str, int] = {}
        for r in dela:
            alternativas[r["alternativa"]] = alternativas.get(r["alternativa"], 0) + 1
        gabarito = item.questao.gabarito if item else None
        erradas = {k: v for k, v in alternativas.items() if k != gabarito}
        certas = sum(1 for r in dela if r["acertou"])
        descritor = item.questao.descritor_codigo if item else "?"
        d = por_descritor.setdefault(descritor, {"feitas": 0, "certas": 0})
        d["feitas"] += len(dela)
        d["certas"] += certas
        questoes_.append({
            "posicao": posicao, "id": qid, "componente": quiz.componente, "descritor": descritor,
            "nivel": item.questao.nivel if item else None,
            "enunciado": (item.questao.enunciado or "")[:160] if item else "", "gabarito": gabarito,
            "vezes": len(dela), "alunos": len(dela), "feitas": len(dela), "certas": certas,
            "acerto": round(100 * certas / len(dela)) if dela else None, "alternativas": alternativas,
            "distrator": max(erradas, key=erradas.get) if erradas else None, "poucas": len(dela) < painel.POUCAS,
        })
    return {
        "quiz": {**quiz.para_tela(), "questoes": n},
        "turma": {"id": quiz.turma_id},
        "pode_mudar": not respostas,
        "numeros": {
            "alunos": len(alunos), "terminaram": len(terminaram),
            "em_andamento": sum(1 for a in alunos if a["situacao"] == "em_andamento"),
            "nao_comecaram": sum(1 for a in alunos if a["situacao"] == "nao_comecou"),
            "media": round(sum(a["nota"] for a in terminaram) / len(terminaram)) if terminaram else None,
        },
        "distribuicao": [{"faixa": k, "alunos": v} for k, v in distribuicao.items()],
        "questoes": questoes_,
        "por_descritor": [
            {"descritor": k, "feitas": v["feitas"], "certas": v["certas"],
             "acerto": round(100 * v["certas"] / v["feitas"]) if v["feitas"] else None}
            for k, v in sorted(por_descritor.items(), key=lambda kv: (len(kv[0]), kv[0]))
        ],
        "alunos": sorted(
            alunos,
            key=(lambda a: (-a["pontos"], -a["certas"], a["nome"].casefold())) if quiz.modo_jogo
            else (lambda a: a["nome"]),
        ),
    }


@router.get("/quizzes/{quiz_id}")
async def visao_do_quiz(quiz_id: str):
    def montar():
        quiz = _quiz_do_alcance(quiz_id)
        visao = _visao_do_quiz(quiz)
        visao["turma"]["nome"] = (repositorio.turma(quiz.turma_id) or {}).get("nome", "")
        return visao

    return await _rodar(montar)


class PedidoTrocar(BaseModel):
    posicao: int = Field(..., ge=1, le=30)


@router.post("/quizzes/{quiz_id}/trocar")
async def trocar_questao(quiz_id: str, pedido: PedidoTrocar):
    return await _rodar(lambda: {"questao": quizzes.trocar(_quiz_do_alcance(quiz_id), pedido.posicao)})


@router.post("/quizzes/{quiz_id}/sortear")
async def sortear_de_novo(quiz_id: str):
    return await _rodar(lambda: {"questoes": quizzes.sortear_de_novo(_quiz_do_alcance(quiz_id))})


@router.post("/quizzes/{quiz_id}/encerrar")
async def encerrar_quiz(quiz_id: str):
    def fazer():
        quiz = _quiz_do_alcance(quiz_id)
        quizzes.encerrar(quiz)
        calendario.quiz_mudou(_conta(), quizzes.ler(quiz.id) or quiz)  # spec 20261227-1608 (R3.3)
        return {"ok": True}

    return await _rodar(fazer)


class PedidoReabrir(BaseModel):
    fecha_em: datetime | None = None


@router.post("/quizzes/{quiz_id}/reabrir")
async def reabrir_quiz(quiz_id: str, pedido: PedidoReabrir):
    def fazer():
        quiz = _quiz_do_alcance(quiz_id)
        quizzes.reabrir(quiz, pedido.fecha_em)
        calendario.quiz_mudou(_conta(), quizzes.ler(quiz.id) or quiz)  # spec 20261227-1608 (R3.3)
        return {"ok": True}

    return await _rodar(fazer)


@router.delete("/quizzes/{quiz_id}")
async def apagar_quiz(quiz_id: str):
    def fazer():
        quiz = _quiz_do_alcance(quiz_id)
        quizzes.apagar(quiz)
        calendario.quiz_apagado(_conta(), quiz.id)  # spec 20261227-1608 (R3.3)
        return {"ok": True}

    return await _rodar(fazer)


@router.get("/quizzes/{quiz_id}/podio")
async def podio_do_quiz(quiz_id: str):
    """O ranking completo do quiz, com nome, para o professor projetar se quiser (spec 20261227-1532, D10).
    O pódio são os 3 primeiros. Empate de pontos: mais acertos, depois o nome."""

    def montar():
        quiz = _quiz_do_alcance(quiz_id)
        if not quiz.modo_jogo:
            raise HTTPException(status_code=404, detail="Este quiz não tem modo jogo.")
        n = len(quizzes.questoes_do_quiz(quiz.id))
        todos = ranking.do_quiz(quiz)
        lista = [
            {"lugar": a["lugar"], "nome": a["nome"], "pontos": a["pontos"], "certas": a["certas"],
             "maior_sequencia": a["maior_sequencia"]}
            for a in todos
        ]
        return {
            "quiz": {"id": quiz.id, "nome": quiz.nome, "estado": quiz.estado(),
                     "ranking_para_alunos": quiz.ranking_para_alunos},
            "turma": {"id": quiz.turma_id, "nome": (repositorio.turma(quiz.turma_id) or {}).get("nome", "")},
            "jogaram": len(lista),
            "terminaram": sum(1 for a in todos if n and a["respondidas"] >= n),
            "podio": lista[:3],
            "ranking": lista,
        }

    return await _rodar(montar)


class PedidoRanking(BaseModel):
    para_alunos: bool


@router.post("/quizzes/{quiz_id}/ranking")
async def ranking_para_alunos(quiz_id: str, pedido: PedidoRanking):
    """Liga ou desliga o ranking (top 5) para os alunos, que o veem quando o quiz fechar (spec 20261227-1532, D10)."""

    def mudar():
        quiz = _quiz_do_alcance(quiz_id)
        if not quiz.modo_jogo:
            raise HTTPException(status_code=400, detail="O ranking só existe no quiz com modo jogo.")
        quizzes.mostrar_ranking(quiz, pedido.para_alunos)
        return {"ranking_para_alunos": pedido.para_alunos}

    return await _rodar(mudar)


_ORIGEM = re.compile(r"^https?://[A-Za-z0-9.-]+(:\d{1,5})?$")


def link_do_quiz(origem: str, codigo: str, quiz_id: str) -> str:
    return f"{origem}/aluno?{urlencode({'codigo': codigo, 'quiz': quiz_id})}"


def _svg_do_qr(texto: str) -> bytes:
    """O QR em SVG puro (sem PIL). Levanta ImportError sem o pacote `qrcode`, que é opcional no upstream."""
    import qrcode
    import qrcode.image.svg

    imagem = qrcode.make(texto, image_factory=qrcode.image.svg.SvgPathImage, border=2)
    return imagem.to_string()


@router.get("/quizzes/{quiz_id}/qr.svg")
async def qr_do_quiz(quiz_id: str, origem: str = Query(..., max_length=200)):
    """O QR Code com o link de entrada no quiz, montado com o código ativo da turma (spec 20261227-1532, D9)."""
    origem = origem.rstrip("/")
    if not _ORIGEM.match(origem):
        raise HTTPException(status_code=400, detail="Endereço de origem inválido.")

    def montar():
        quiz = _quiz_do_alcance(quiz_id)
        codigo = codigos.da_turma(quiz.turma_id)
        if codigo is None:
            raise HTTPException(
                status_code=409, detail="A turma não tem código ativo. Gere um código na prática da turma."
            )
        try:
            return _svg_do_qr(link_do_quiz(origem, codigo.codigo, quiz.id))
        except ImportError:
            raise HTTPException(status_code=501, detail="QR Code indisponível neste servidor.") from None

    svg = await _rodar(montar)
    return Response(content=svg, media_type="image/svg+xml", headers={"Cache-Control": "no-store"})

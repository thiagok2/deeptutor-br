"""Pedido de questões: o servidor monta o caderno do banco ANTES do modelo responder.

Por que existe: confiar só na alma não bastou (modelos menores escreviam as questões por conta própria,
sem ``[ID]``, descritor nem Bloom). Aqui o caderno já chega pronto ao contexto e a resposta do modelo
é entregá-lo. Falha aberta: qualquer erro devolve ``""`` e o turno segue como antes.
"""

from __future__ import annotations

import logging
import re
import time
from typing import Any

logger = logging.getLogger(__name__)

PEDIDO = re.compile(
    r"(produz|cri[aeo]|mont[aeo]|faz\b|fa[çc]a|fazer|ger[ae]|prepar|elabor|d[êe]-me|me d[aáeê]|quero|preciso|sugir|traga|manda|pode (fazer|criar|montar|gerar))",
    re.I,
)
OBJETO = re.compile(
    r"(exerc[ií]cio|quest[ãa]o|quest[õo]es|simulado|\bprova|avalia[çc][ãa]o|\bteste|\btreino|lista de|atividade avaliativa|folha)",
    re.I,
)
QUANTIDADE = re.compile(r"\b(\d{1,2})\s*(quest|exerc|itens?\b)", re.I)
PADRAO = 10
MAXIMO = 30
# Faixa de níveis de cada estação (escala do Saeb, 9º ano), numeradas de 1 (a mais baixa) a 4.
# Estrito: as questões saem só do nível da estação da turma, sem subir.
BANDA = {
    "MT": {1: (0, 1), 2: (2, 4), 3: (5, 6), 4: (7, 9)},
    "LP": {1: (0, 0), 2: (1, 3), 3: (4, 5), 4: (6, 8)},
}

_recentes: dict[tuple[str, str], tuple[float, str]] = {}
_PRAZO = 600.0


def e_pedido_de_questoes(mensagem: str) -> bool:
    return bool(mensagem and PEDIDO.search(mensagem) and OBJETO.search(mensagem))


def quantidade_pedida(mensagem: str) -> int:
    achou = QUANTIDADE.search(mensagem or "")
    n = int(achou.group(1)) if achou else PADRAO
    return max(3, min(n, MAXIMO))


def _distribuir(candidatas: list[Any], descritores: list[str], quantidade: int) -> list[Any]:
    """Revezamento entre os descritores, uma questão por semente (sem duas variantes da mesma)."""
    grupos: dict[str, list[Any]] = {d: [] for d in descritores}
    outros: list[Any] = []
    for q in candidatas:
        (grupos[q.descritor_codigo] if q.descritor_codigo in grupos else outros).append(q)
    escolhidas: list[Any] = []
    vistas: set[str] = set()
    vistos: set[str] = set()

    def pegar(lista: list[Any]) -> bool:
        while lista:
            q = lista.pop(0)
            chave = q.semente_id or q.id
            texto = re.sub(r"\W+", " ", (q.enunciado or "").lower()).strip()[:90]  # variantes quase iguais
            if chave not in vistas and texto not in vistos:
                vistas.add(chave)
                vistos.add(texto)
                escolhidas.append(q)
                return True
        return False

    while len(escolhidas) < quantidade:
        avancou = False
        for d in descritores:
            if len(escolhidas) < quantidade and pegar(grupos[d]):
                avancou = True
        if not avancou:
            break
    while len(escolhidas) < quantidade and pegar(outros):
        pass
    return escolhidas


def montar(
    *, professor_id: str | None, turma_id: str, componente: str, faixa: str, frageis: list[str],
    mensagem: str, ano: str = "9º ano",
) -> str:
    from deeptutor.edutrilha.banco_questoes import cadernos, repositorio

    componente = componente.upper()
    if componente not in BANDA or not faixa.isdigit() or int(faixa) not in BANDA[componente]:
        return ""  # sem estação reconhecida não há como respeitar o nível: o modelo segue como antes
    nivel_min, nivel_max = BANDA[componente][int(faixa)]
    quantidade = quantidade_pedida(mensagem)
    descritores = [d.upper() for d in frageis][:5]
    candidatas = repositorio.candidatas(
        componente=componente, ano_avaliado=ano, descritores=descritores or None, nivel_min=nivel_min, nivel_max=nivel_max
    )
    escolhidas = _distribuir(candidatas, descritores, quantidade)
    if len(escolhidas) < quantidade:  # completa com outros descritores do mesmo nível
        mais = repositorio.candidatas(
            componente=componente, ano_avaliado=ano, nivel_min=nivel_min, nivel_max=nivel_max, excluir_ids=[q.id for q in escolhidas]
        )
        escolhidas += _distribuir(mais, [], quantidade - len(escolhidas))
    if not escolhidas:
        return ""
    titulo = f"Exercícios de {'Matemática' if componente == 'MT' else 'Língua Portuguesa'}"
    try:
        if professor_id:
            cid, qs, _ = cadernos.criar(professor_id, titulo, [q.id for q in escolhidas], turma_id or None)
        else:
            cid, qs = "sem registro", escolhidas
    except Exception:
        logger.warning("banco_questoes: não consegui registrar o caderno; entrego sem registro", exc_info=True)
        cid, qs = "sem registro", escolhidas
    folhas = cadernos.folhas(titulo, cid, qs)
    cobertos = sorted({q.descritor_codigo for q in qs})
    falta = quantidade - len(qs)
    return (
        "[CADERNO PRONTO DO BANCO DE QUESTÕES]\n"
        f"O professor pediu questões. O servidor já montou, do banco compartilhado, o caderno {cid} com {len(qs)} questão(ões) "
        f"({', '.join(cobertos)}), todas do nível da estação da turma (níveis {nivel_min} a {nivel_max}). Sua resposta é entregar ESTE caderno:\n"
        "0. NÃO faça perguntas de volta (estação, foco, quantidade): turma, estação e quantidade já estão definidos pelo servidor. Entregue agora.\n"
        "1. Abra com UMA frase (estação, descritores cobertos, 'revisadas pela IA: vale uma olhada antes de aplicar').\n"
        "2. Cole as duas folhas abaixo EXATAMENTE como estão, com os títulos `## Folha do aluno` e `## Folha do professor`. "
        "Não reescreva, não troque questões, não crie outras, não apague [ID] nem as linhas [[figura:...]]: cada linha [[figura:ID]] é obrigatória, sozinha numa linha, logo antes da questão dela (sem ela a figura some na impressão).\n"
        + (f"3. O banco trouxe {len(qs)} de {quantidade} pedidas; diga isso, explique que não subiu de nível para completar e ofereça gerar mais depois.\n" if falta > 0 else "")
        + "Se a mensagem do professor, lida com atenção, NÃO pedir questões prontas (dúvida conceitual, planejamento sem questões), ignore este bloco.\n"
        "Não ofereça arquivo, PDF ou link: a impressão sai pelos botões abaixo da resposta.\n\n"
        + folhas
    )


def bloco_do_pedido(*, user_id: str, mensagem: str, selecao: Any, dados: Any, ficha: Any) -> str:
    """Caderno pronto para o contexto, ou ``""``. Só quando o pedido é de questões e há estação escolhida."""
    try:
        if not e_pedido_de_questoes(mensagem) or not getattr(selecao, "tem_estacao", False) or dados is None:
            return ""
        chave = (user_id, f"{selecao.turma_id}|{selecao.componente}|{selecao.faixa}|{mensagem.strip()}")
        agora = time.time()
        guardado = _recentes.get(chave)
        if guardado and agora - guardado[0] < _PRAZO:
            return guardado[1]
        from deeptutor.edutrilha.contexto.bloco import descritores_frageis_do_grupo
        from deeptutor.multi_user.identity import get_user_by_id

        com = tuple(a for a in dados.alunos if a.tem_resultado)
        frageis = [c for c, _ in descritores_frageis_do_grupo(com)]
        achou = get_user_by_id(user_id)
        professor_id = (achou[1].get("edutrilha_id") if achou else None) or None
        texto = montar(
            professor_id=professor_id, turma_id=selecao.turma_id, componente=selecao.componente,
            faixa=selecao.faixa, frageis=frageis, mensagem=mensagem,
        )
        _recentes[chave] = (agora, texto)
        return texto
    except Exception:
        logger.warning("banco_questoes: erro ao montar o caderno do pedido; turno segue sem ele", exc_info=True)
        return ""

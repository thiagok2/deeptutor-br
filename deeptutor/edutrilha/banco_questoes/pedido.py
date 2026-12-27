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

# Reconhecer o pedido por INTENÇÃO, não por frase: o professor pode pedir de muitos jeitos
# ("material de aula pronto para imprimir", "uma atividade para a turma", "tem folha para eles treinarem?",
# "preciso de algo para reforçar D9", "monta o mini-simulado"). Basta citar o OBJETO (algo para os alunos
# fazerem ou imprimir), a menos que a mensagem seja claramente outra coisa (explicação, registro, boas-vindas).
OBJETO = re.compile(
    r"(exerc[ií]cio|quest[ãa]o|quest[õo]es|simulado|\bprova|avalia[çc][ãa]o|\bteste|\btreino|treinar|\blista\b|"
    r"atividades?\b|\btarefa|folha|\bmaterial|imprim|impress[ãa]o|caderno|apostila|\bfixa[çc][ãa]o|"
    r"revis[ãa]o|refor[çc]|recupera[çc][ãa]o|lição|\bpraticar|dever de casa|"
    r"plano de aula|\baula\b|oficina|sequ[êe]ncia did[aá]tica|"
    r"exercitar|\bfixar|fixa[çc][ãa]o|resolver|\bproblemas?\b|\bitens\b|\bitem\b|mini[- ]?simulado|diagn[óo]stic|sondagem|"
    r"desafio|\bpara (casa|amanh[ãa]|segunda|a turma|a sala|eles|elas|os alunos|as crian[çc]as)|tema de casa|"
    r"folhinha|\bxerox|fotoc[óo]pia|\bpdf\b|\bword\b|\bdocx?\b|arquivo|baixar|"
    r"roteiro de (aula|estudo|atividade)|\bestudo dirigido|trilha|descritor|\bD\d{1,2}\b)",
    re.I,
)
OBJETO_FORTE = re.compile(r"(exerc[ií]cio|quest[ãa]o|quest[õo]es|simulado|\bprova|\bteste|folha|imprim|impress[ãa]o|caderno|atividades?\b|\bmaterial)", re.I)
# Mensagens que NÃO pedem material: o modelo responde sozinho, sem caderno injetado.
OUTRA_COISA = re.compile(
    r"(boas-vindas|\bexplique\b|\bexplica\b|o que [ée]\b|\bpor que\b|\bregistr|pode gravar|"
    r"como (funciona|imprimir|baixar)|\bsignifica)",
    re.I,
)
QUANTIDADE = re.compile(r"\b(\d{1,2})\s*(quest|exerc|itens?\b)", re.I)
PADRAO = 10
MAXIMO = 30
# Faixa de níveis de cada estação (escala do Saeb), por ano, numeradas de 1 (a mais baixa) a 4.
# Estrito: as questões saem só do nível da estação da turma, sem subir.
# 5º ano (spec 20261227-1700, D2): lidas de tutor_leitura.estacao_resultados em 27/12/2026 (dados de demonstração).
BANDAS = {
    "9º ano": {
        "MT": {1: (0, 1), 2: (2, 4), 3: (5, 6), 4: (7, 9)},
        "LP": {1: (0, 0), 2: (1, 3), 3: (4, 5), 4: (6, 8)},
    },
    "5º ano": {
        "MT": {1: (1, 2), 2: (3, 4), 3: (5, 6), 4: (7, 9)},
        "LP": {1: (1, 1), 2: (2, 3), 3: (4, 5), 4: (6, 9)},
    },
}
BANDA = BANDAS["9º ano"]  # compatibilidade

_recentes: dict[tuple[str, str], tuple[float, str]] = {}
_PRAZO = 600.0


def e_pedido_de_questoes(mensagem: str) -> bool:
    return bool(mensagem and OBJETO.search(mensagem) and not OUTRA_COISA.search(mensagem))


# ── Roteador de intenção ─────────────────────────────────────────────────────────────────────────────
# REGRA DE OURO: o roteador só LÊ a mensagem. Ele nunca a reescreve, resume nem troca: a pergunta do professor
# segue intacta para a base de conhecimento (RAG) e para o modelo. O que sai daqui é um rótulo fechado e,
# no máximo, uma dica curta anexada ao contexto. Qualquer falha: sem rótulo, tudo como antes.
MATERIAL, BASE, PLANO, ADAPTACAO, REGISTRO, OUTRO = "MATERIAL", "BASE", "PLANO", "ADAPTACAO", "REGISTRO", "OUTRO"
ROTULOS = (MATERIAL, BASE, PLANO, ADAPTACAO, REGISTRO, OUTRO)

REGISTRO_RE = re.compile(r"(\bregistr|pode gravar|grave (isso|o registro)|anota(r)? (isso|na mem))", re.I)
CONCEITUAL_RE = re.compile(r"(\bexplique\b|\bexplica\b|o que [ée]\b|\bpor que\b|\bsignifica|qual (a|é a) diferen[çc]a|\bhabilidade\b|\bBNCC\b|\bReCAL\b|\bSaeb\b|\bIdeb\b|matriz de refer)", re.I)
SO_IMPRESSAO_RE = re.compile(r"(como (funciona|imprimir|baixar))", re.I)

_SISTEMA_ROTEADOR = (
    "Você só rotula a intenção de uma mensagem de um professor do 9º ano (Matemática ou Língua Portuguesa) "
    "a um assistente de ensino. Responda com UMA palavra, exatamente uma destas:\n"
    "MATERIAL = quer receber algo para os alunos usarem ou imprimirem (atividade, exercícios, questões, folha, treino, revisão, simulado), mesmo pedido de forma indireta ou vaga.\n"
    "BASE = pergunta sobre currículo, habilidades, descritores, escala do Saeb, níveis, Ideb, estações ou conceitos do componente.\n"
    "PLANO = quer planejar uma aula, oficina ou sequência.\n"
    "ADAPTACAO = fala de um aluno específico ou de adaptar uma tarefa.\n"
    "REGISTRO = quer registrar ou lembrar o que foi feito na oficina.\n"
    "OUTRO = cumprimento, agradecimento, conversa ou qualquer coisa que não se encaixe.\n"
    "Se não tiver certeza, responda OUTRO. Não explique, não reescreva a mensagem, não responda a ela."
)

_DICAS = {
    BASE: (
        "[ROTA DA PERGUNTA: BASE] Pergunta sobre currículo, Saeb, descritores, níveis ou conceitos. Consulte a base de "
        "conhecimento ANTES de responder e responda a partir dela; cite habilidade, descritor ou nível. Se não achar, diga "
        "\"não encontrei isso na base\". Mantenha a pergunta do professor como ela foi escrita."
    ),
    PLANO: (
        "[ROTA DA PERGUNTA: PLANO] Planejamento de aula ou oficina. Parta do histórico e das fragilidades da estação, "
        "use a base para habilidades e descritores, e termine com a ## Folha do aluno e a ## Folha do professor, com questões do banco."
    ),
    ADAPTACAO: (
        "[ROTA DA PERGUNTA: ADAPTAÇÃO] Adaptação para um aluno. Aplique o PEI do contexto, se houver (só a parte pedagógica); "
        "entregue a atividade individual nas duas folhas, sem nome e sem marca de adaptação."
    ),
    REGISTRO: (
        "[ROTA DA PERGUNTA: REGISTRO] Registro da oficina. Mostre o rascunho no formato fixo e só grave na memória depois do \"pode gravar\"."
    ),
}

_rotas: dict[str, tuple[float, str]] = {}


def _pergunta_ao_modelo(mensagem: str) -> str:
    """Rótulo fechado de um modelo, só quando as palavras não decidiram. Qualquer falha ou resposta fora da lista: OUTRO."""
    import asyncio

    async def _chamar() -> str:
        from deeptutor.services.llm import complete

        return await asyncio.wait_for(
            complete(
                prompt=f"Mensagem do professor:\n\"\"\"{mensagem.strip()[:600]}\"\"\"\nRótulo:",
                system_prompt=_SISTEMA_ROTEADOR,
                temperature=0,
                max_tokens=6,
                max_retries=0,
            ),
            timeout=8,
        )

    try:
        resposta = asyncio.run(_chamar())  # roda numa thread de trabalho (juntar), sem loop próprio
    except Exception:
        logger.debug("banco_questoes: roteador indisponível; vale só a regra de palavras", exc_info=True)
        return OUTRO
    palavra = re.sub(r"[^A-Za-zÀ-ú]", "", (resposta.strip().split() or [""])[0]).upper().replace("Ã", "A").replace("Ç", "C")
    return palavra if palavra in ROTULOS else OUTRO


def rotear(mensagem: str) -> str:
    """Rótulo de intenção da mensagem. Palavras primeiro (barato e previsível); o modelo só decide o que sobrou."""
    texto = (mensagem or "").strip()
    if not texto or "boas-vindas" in texto.lower():
        return OUTRO
    if REGISTRO_RE.search(texto):
        return REGISTRO
    if SO_IMPRESSAO_RE.search(texto):
        return OUTRO
    if CONCEITUAL_RE.search(texto) and not OBJETO_FORTE.search(texto):
        return BASE
    if OBJETO.search(texto):
        return MATERIAL
    if len(texto) < 10 or len(texto) > 600:
        return OUTRO
    agora = time.time()
    guardado = _rotas.get(texto)
    if guardado and agora - guardado[0] < _PRAZO:
        return guardado[1]
    rotulo = _pergunta_ao_modelo(texto)
    _rotas[texto] = (agora, rotulo)
    return rotulo


def dica_de_rota(rotulo: str) -> str:
    """Dica curta para o contexto (``""`` quando não há). Nunca altera a mensagem do professor."""
    return _DICAS.get(rotulo, "")


def e_pedido_de_material(mensagem: str) -> bool:
    return rotear(mensagem) == MATERIAL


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


def _garantir_figuras(
    escolhidas: list[Any], componente: str, ano: str, descritores: list[str], nivel_min: int, nivel_max: int, quantidade: int,
) -> list[Any]:
    """Mistura questões COM figura (mapa, gráfico, croqui) ao caderno, dentro do nível da estação.

    Sem isto, as figuras quase nunca saíam: elas estão concentradas em poucos descritores e níveis, e a escolha
    pelos descritores frágeis as deixava de fora. Cota: um quarto do caderno (de 2 a 6), só se o banco tiver
    figuras no nível da estação. Troca as últimas questões sem figura; nunca sobe de nível.
    """
    from deeptutor.edutrilha.banco_questoes import repositorio

    cota = min(max(2, quantidade // 4), 6)
    ja = sum(1 for q in escolhidas if q.figura_svg)
    if ja >= cota:
        return escolhidas
    try:
        ids = [q.id for q in escolhidas]
        base = dict(componente=componente, ano_avaliado=ano, nivel_min=nivel_min, nivel_max=nivel_max, excluir_ids=ids, so_figura=True)
        # Uma só ida ao banco (cada conexão custa ~1 s com o banco remoto); a preferência pelos descritores frágeis é aqui.
        todas = repositorio.candidatas(limite=80, **base)
        achadas = [q for q in todas if q.descritor_codigo in descritores] + [q for q in todas if q.descritor_codigo not in descritores]
    except Exception:
        logger.debug("banco_questoes: sem figuras extras", exc_info=True)
        return escolhidas
    sementes = {q.semente_id or q.id for q in escolhidas}
    novas: list[Any] = []
    for q in achadas:
        chave = q.semente_id or q.id
        if chave in sementes or len(novas) >= cota - ja:
            continue
        sementes.add(chave)
        novas.append(q)
    if not novas:
        return escolhidas
    sem_figura = [q for q in escolhidas if not q.figura_svg]
    sai = {id(q) for q in sem_figura[len(sem_figura) - len(novas):]} if len(sem_figura) >= len(novas) else set()
    mantidas = [q for q in escolhidas if id(q) not in sai]
    return mantidas + novas if len(mantidas) + len(novas) <= quantidade or not sai else mantidas + novas


def montar(
    *, professor_id: str | None, turma_id: str, componente: str, faixa: str, frageis: list[str],
    mensagem: str, ano: str = "9º ano",
) -> str:
    from deeptutor.edutrilha.banco_questoes import cadernos, repositorio

    componente = componente.upper()
    banda = BANDAS.get(ano, {}).get(componente, {})
    if not faixa.isdigit() or int(faixa) not in banda:
        return ""  # sem estação (ou ano sem banda) não há como respeitar o nível: o modelo segue como antes
    nivel_min, nivel_max = banda[int(faixa)]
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
    escolhidas = _garantir_figuras(escolhidas, componente, ano, descritores, nivel_min, nivel_max, quantidade)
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
        f"O professor pediu material para a turma. O servidor já montou, do banco compartilhado, o caderno {cid} com {len(qs)} questão(ões) "
        f"({', '.join(cobertos)}), todas do nível da estação da turma (níveis {nivel_min} a {nivel_max})"
        + (f", escolhidas pelas fragilidades do grupo ({', '.join(descritores)})" if descritores else "")
        + ". Sua resposta é entregar ESTE caderno, seja qual for o jeito em que o professor pediu (material, atividade, folha, treino, revisão, simulado):\n"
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
        if not getattr(selecao, "tem_estacao", False) or dados is None or not e_pedido_de_material(mensagem):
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
        from deeptutor.edutrilha.pratica.anos import ano_avaliado

        turma = next((t for t in getattr(ficha, "turmas", ()) if t.turma_id == selecao.turma_id), None)
        texto = montar(
            professor_id=professor_id, turma_id=selecao.turma_id, componente=selecao.componente,
            faixa=selecao.faixa, frageis=frageis, mensagem=mensagem,
            ano=ano_avaliado(getattr(turma, "ano_escolar", None)),
        )
        _recentes[chave] = (agora, texto)
        return texto
    except Exception:
        logger.warning("banco_questoes: erro ao montar o caderno do pedido; turno segue sem ele", exc_info=True)
        return ""

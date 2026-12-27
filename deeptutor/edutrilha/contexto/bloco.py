"""O texto de contexto que o modelo recebe (design §3). Função pura: sem rede, sem relógio.

Só lê campos de uma lista permitida. NUNCA entram: nome do professor ou de aluno, ``estudante_id``,
CPF, matrícula, e-mail, telefone, laudo, saúde, PEI. Aluno aparece só por código.
"""

from __future__ import annotations

import re

from deeptutor.edutrilha.contexto import codigos
from deeptutor.edutrilha.contexto.modelos import AlunoNaEstacao, DadosDaEstacao
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha.modelos import Faixa, Ficha, Turma

LIMITE_SEM_ESTACAO = 800
LIMITE_COM_ESTACAO = 3000
FRAGIL_ABAIXO = 0.5  # taxa de acerto do descritor
DESCRITORES_DO_GRUPO = 5
DESCRITORES_POR_ALUNO = 4
MIN_ALUNOS_NO_DESCRITOR = 2

COMPONENTES = {"LP": "Língua Portuguesa", "MT": "Matemática"}
PERFIS = {"DOCENTE": "docente", "GESTOR_ESCOLAR": "gestor escolar", "GESTOR_REDE": "gestor de rede"}
GESTORES_NO_MODO_PROFESSOR = frozenset({"GESTOR_ESCOLAR", "GESTOR_REDE"})

INSTRUCAO = (
    "Use este contexto para ajustar a resposta, sem repeti-lo ao professor e sem inventar dado que não "
    "esteja nele. Os códigos ALUNO_XXXXXXXXXX são identificadores de alunos, não nomes: ao citar um aluno, "
    "escreva o código exatamente como está."
)


def rotulo_componente(componente: str) -> str:
    return COMPONENTES.get(componente.upper(), componente)


def rotulo_ano(ano: str) -> str:
    """"5" vira "5º ano"; quem já vem por extenso ("5º ano", "3ª série") fica como está."""
    ano = (ano or "").strip()
    return f"{ano}º ano" if ano.isdigit() else ano


def _limpo(texto: str, limite: int = 120) -> str:
    texto = re.sub(r"\s+", " ", str(texto or "")).strip()
    return texto if len(texto) <= limite else texto[: limite - 1].rstrip() + "…"


def _ordem(faixa: Faixa) -> int | None:
    return int(faixa.faixa) if faixa.faixa.isdigit() else None


def estacoes_da_turma(turma: Turma) -> list[Faixa]:
    """As estações de verdade: faixa numerada e com alunos (a "Sem resultado" e as vazias ficam de fora)."""
    return sorted(
        (f for f in turma.faixas if _ordem(f) is not None and f.quantidade > 0),
        key=lambda f: (f.componente, _ordem(f)),
    )


def proxima_estacao(turma: Turma, componente: str, faixa: str) -> Faixa | None:
    """A faixa seguinte do mesmo componente (P6). A mais avançada não tem próxima; nada é inventado."""
    if not faixa.isdigit():
        return None
    acima = [
        f for f in estacoes_da_turma(turma) if f.componente.upper() == componente.upper() and _ordem(f) > int(faixa)
    ]
    return min(acima, key=_ordem) if acima else None


def _taxa(acertos: int, itens: int) -> float:
    return acertos / itens if itens else 1.0


def _numero(codigo: str) -> int:
    achado = re.search(r"\d+", codigo)
    return int(achado.group()) if achado else 0


def descritores_frageis_do_aluno(aluno: AlunoNaEstacao) -> list[str]:
    fracos = [
        (_taxa(a, n), c)
        for c, (a, n) in aluno.descritores.items()
        if n >= 1 and _taxa(a, n) < FRAGIL_ABAIXO
    ]
    return [c for _, c in sorted(fracos, key=lambda x: (x[0], _numero(x[1]), x[1]))]


def descritores_frageis_do_grupo(alunos: tuple[AlunoNaEstacao, ...]) -> list[tuple[str, float]]:
    soma: dict[str, list[int]] = {}
    for aluno in alunos:
        for c, (a, n) in aluno.descritores.items():
            if n >= 1:
                s = soma.setdefault(c, [0, 0, 0])
                s[0] += a
                s[1] += n
                s[2] += 1
    candidatos = [
        (c, _taxa(a, n)) for c, (a, n, quem) in soma.items() if quem >= MIN_ALUNOS_NO_DESCRITOR and _taxa(a, n) < 1.0
    ]
    return sorted(candidatos, key=lambda x: (x[1], _numero(x[0]), x[0]))[:DESCRITORES_DO_GRUPO]


def _anos(turmas: tuple[Turma, ...]) -> str:
    anos = sorted({rotulo_ano(t.ano_escolar) for t in turmas if t.ano_escolar})
    return ", ".join(anos)


def _implicito(ficha: Ficha, perfil: str) -> list[str]:
    linhas = [f"Perfil: {PERFIS.get(perfil, 'docente')}."]
    if perfil in GESTORES_NO_MODO_PROFESSOR:
        # spec 20261226-1810 (D3): o gestor escolhe uma turma da escola ou da rede e conversa no lugar do professor.
        linhas = [f"Perfil: {PERFIS[perfil]}, consultando a turma no lugar do professor."]
    escola = ficha.escola_principal
    if escola and escola.nome:
        rede = f" (rede {_limpo(escola.rede_nome, 60)})" if escola.rede_nome else ""
        linhas.append(f"Escola: {_limpo(escola.nome, 80)}{rede}.")
    formacao = " · ".join(p for p in (_limpo(ficha.cargo, 40), _limpo(ficha.especialidade, 40)) if p)
    if formacao:
        linhas.append(f"Formação/cargo: {formacao}.")
    componentes = sorted({rotulo_componente(f.componente) for t in ficha.turmas for f in estacoes_da_turma(t)})
    atua = ", ".join(p for p in (" e ".join(componentes), _anos(ficha.turmas)) if p)
    if atua:
        linhas.append(f"Atua em: {atua}.")
    if ficha.demonstracao:
        linhas.append("Dados de demonstração.")
    return linhas


def _distribuicao(turma: Turma, componente: str | None) -> list[str]:
    por_comp: dict[str, list[Faixa]] = {}
    for f in estacoes_da_turma(turma):
        if componente is None or f.componente.upper() == componente.upper():
            por_comp.setdefault(f.componente, []).append(f)
    return [
        f"- {rotulo_componente(c)}: " + ", ".join(f"{_limpo(f.nome, 30)} {f.quantidade}" for f in faixas)
        for c, faixas in sorted(por_comp.items())
    ]


def _linha_aluno(codigo: str, aluno: AlunoNaEstacao) -> str:
    partes = [codigo, f"prof. {round(aluno.proficiencia)}"]
    if aluno.nivel is not None:
        partes.append(f"nível {aluno.nivel}")
    if aluno.acertos is not None and aluno.itens_validos:
        partes.append(f"{aluno.acertos}/{aluno.itens_validos}")
    fracos = descritores_frageis_do_aluno(aluno)[:DESCRITORES_POR_ALUNO]
    partes.append("fracos: " + (", ".join(fracos) if fracos else "nenhum"))
    return " · ".join(partes)


def montar_bloco(
    ficha: Ficha | None,
    selecao: Selecao | None = None,
    dados: DadosDaEstacao | None = None,
    perfil: str = "DOCENTE",
) -> str:
    """O bloco de contexto, ou ``""`` se não há Ficha. Respeita os limites do design (P5)."""
    if ficha is None:
        return ""
    selecao = selecao or Selecao()
    turma = next((t for t in ficha.turmas if t.turma_id == selecao.turma_id), None) if selecao.tem_turma else None
    com_estacao = bool(turma and selecao.tem_estacao and dados is not None and dados.turma_id == turma.turma_id)
    limite = LIMITE_COM_ESTACAO if com_estacao else LIMITE_SEM_ESTACAO

    fixo = ["[Contexto do professor]", *_implicito(ficha, perfil)]
    rodape = [INSTRUCAO]
    opcional: list[str] = []
    if turma:
        cab = f"Turma selecionada: {_limpo(turma.nome, 40)}" + (f" ({rotulo_ano(turma.ano_escolar)})" if turma.ano_escolar else "")
        escola_da_turma = next((e for e in ficha.escolas if e.escola_id == turma.escola_id), None)
        onde = f", na escola {_limpo(escola_da_turma.nome, 80)}" if escola_da_turma and escola_da_turma != ficha.escola_principal else ""
        opcional.append(cab + (" (demonstração)" if turma.demonstracao else "") + onde + ".")
        if selecao.componente and not selecao.faixa:  # turma sem estação: só o componente (spec 20261227-1700, D3)
            opcional.append(f"Componente escolhido: {rotulo_componente(selecao.componente)}.")
        distribuicao = _distribuicao(turma, selecao.componente if com_estacao else None)
        if distribuicao:
            opcional.append("Alunos por estação:")
            opcional.extend(distribuicao)
    if com_estacao:
        opcional.extend(_estacao(turma, selecao, dados, limite, fixo, opcional, rodape))
    return _compor(fixo, opcional, rodape, limite)


def _compor(fixo: list[str], opcional: list[str], rodape: list[str], limite: int) -> str:
    linhas = list(fixo)
    for linha in opcional:
        if len("\n".join([*linhas, linha, *rodape])) <= limite:
            linhas.append(linha)
    texto = "\n".join([*linhas, *rodape])
    return texto if len(texto) <= limite else texto[: limite - 1].rstrip() + "…"


def _estacao(
    turma: Turma, selecao: Selecao, dados: DadosDaEstacao, limite: int,
    fixo: list[str], ate_aqui: list[str], rodape: list[str],
) -> list[str]:
    nome = next(
        (f.nome for f in estacoes_da_turma(turma) if f.componente.upper() == selecao.componente and f.faixa == selecao.faixa),
        f"faixa {selecao.faixa}",
    )
    proxima = proxima_estacao(turma, selecao.componente, selecao.faixa)
    com = [a for a in dados.alunos if a.tem_resultado]
    sem = len(dados.alunos) - len(com)
    saida = [
        f"Estação selecionada: {_limpo(nome, 30)} ({rotulo_componente(selecao.componente)}), {len(dados.alunos)} alunos"
        + (f"; próxima estação: {_limpo(proxima.nome, 30)}" if proxima else "; é a estação mais avançada")
        + (" (demonstração)" if dados.demonstracao else "")
        + "."
    ]
    frageis = descritores_frageis_do_grupo(tuple(com))
    if frageis:
        saida.append("Descritores mais frágeis do grupo:")
        for codigo, taxa in frageis:
            d = dados.descritores.get(codigo)
            texto = f": {_limpo(d.descricao, 90)}" if d and d.descricao else ""
            saida.append(f"- {codigo}{texto} (acerto {round(taxa * 100)}%)")
    if sem:
        saida.append(f"{sem} aluno(s) sem resultado nesta avaliação.")
    if com:
        mapa = codigos.atribuir(a.estudante_id for a in dados.alunos)
        saida.append("Alunos (identificador · proficiência · nível · acertos · descritores fracos):")
        ordenados = sorted(com, key=lambda a: (a.proficiencia, mapa[a.estudante_id]))
        reserva = 130  # espaço do resumo de quem não coube
        usados = len("\n".join([*fixo, *ate_aqui, *saida, *rodape]))
        entram: list[AlunoNaEstacao] = []
        for aluno in ordenados:
            linha = _linha_aluno(mapa[aluno.estudante_id], aluno)
            if usados + len(linha) + 1 + reserva > limite and len(entram) < len(ordenados):
                break
            usados += len(linha) + 1
            entram.append(aluno)
        saida.extend(_linha_aluno(mapa[a.estudante_id], a) for a in entram)
        resto = [a for a in ordenados if a not in entram]
        if resto:
            media = sum(a.proficiencia for a in resto) / len(resto)
            saida.append(f"e mais {len(resto)} alunos (proficiência média {round(media)}).")
    return saida

"""Consultas consolidadas do acompanhamento da prática (spec 20261227-0954, D3). Só leitura, sem IA.

Cada função é uma consulta de agregação sobre ``tutor.pratica_tentativas`` (pelo pool da Prática). Recebem turmas já
conferidas com o alcance do professor; nomes de alunos NÃO saem daqui (a rota junta os nomes, só para a tela).

"Acerto na primeira": só a primeira resposta do aluno a cada questão conta (``primeira``). Dentro de um quiz, cada
questão é respondida uma vez, e vale a resposta do quiz.
"""

from __future__ import annotations

from typing import Any

from deeptutor.edutrilha.pratica import banco
from deeptutor.edutrilha.pratica.questoes import BANCO, LETRAS

PERIODOS = {"7": 7, "30": 30, "90": 90, "tudo": None}
POUCAS = 5  # questão com menos alunos que isso vem marcada (R4.4)


def dias_do_periodo(texto: str | None) -> int | None:
    return PERIODOS.get(str(texto or "30"), 30)


def _onde(
    turma_ids: list[str],
    dias: int | None,
    *,
    estudante_id: str | None = None,
    componente: str | None = None,
    descritor: str | None = None,
    origem: str | None = None,
) -> tuple[str, list[Any]]:
    """O ``where`` comum: turmas, período e filtros. ``origem``: None/todas, ``livre``, ``quiz`` ou o id de um quiz."""
    partes = ["t.turma_id = any(%s::uuid[])"]
    args: list[Any] = [list(turma_ids)]
    if dias:
        partes.append("t.criado_em >= now() - make_interval(days => %s)")
        args.append(int(dias))
    if estudante_id:
        partes.append("t.estudante_id = %s::uuid")
        args.append(estudante_id)
    if componente:
        partes.append("t.componente = %s")
        args.append(componente)
    if descritor:
        partes.append("t.descritor_codigo = %s")
        args.append(descritor)
    if origem == "livre":
        partes.append("t.quiz_id is null")
    elif origem == "quiz":
        partes.append("t.quiz_id is not null")
    elif origem and origem != "todas":
        partes.append("t.quiz_id = %s::uuid")
        args.append(origem)
    return " and ".join(partes), args


def _pct(certas: int, feitas: int) -> int | None:
    return round(100 * certas / feitas) if feitas else None


def _consultar(sql: str, args: list[Any]) -> list[dict[str, Any]]:
    with banco.cursor() as cur:
        cur.execute(sql, args)
        return banco.linhas(cur)


# --- turma ------------------------------------------------------------------------------------------------------


def resumo_da_turma(turma_id: str, dias: int | None) -> list[dict[str, Any]]:
    """Por componente: alunos que praticaram, respostas, primeiras e acerto na primeira (R5.1)."""
    onde, args = _onde([turma_id], dias)
    linhas = _consultar(
        "select t.componente, count(distinct t.estudante_id) as alunos, count(*) as respostas, "
        "count(*) filter (where t.primeira) as feitas, count(*) filter (where t.primeira and t.acertou) as certas "
        f"from tutor.pratica_tentativas t where {onde} group by t.componente order by t.componente",
        args,
    )
    return [{**r, "acerto": _pct(r["certas"], r["feitas"])} for r in linhas]


def por_descritor(turma_ids: list[str], dias: int | None, *, estudante_id: str | None = None) -> list[dict[str, Any]]:
    """Acerto na primeira por descritor, do mais fraco ao mais forte (R5.2, R6.2)."""
    onde, args = _onde(turma_ids, dias, estudante_id=estudante_id)
    linhas = _consultar(
        "select t.componente, t.descritor_codigo as descritor, count(*) filter (where t.primeira) as feitas, "
        "count(*) filter (where t.primeira and t.acertou) as certas "
        f"from tutor.pratica_tentativas t where {onde} group by 1, 2",
        args,
    )
    saida = [{**r, "acerto": _pct(r["certas"], r["feitas"])} for r in linhas if r["feitas"]]
    return sorted(saida, key=lambda r: (r["acerto"], -r["feitas"], r["descritor"]))


def por_semana(turma_ids: list[str], dias: int | None, *, estudante_id: str | None = None) -> list[dict[str, Any]]:
    """Acerto na primeira por semana (segunda-feira), para ver a evolução (R5.3, R6.3)."""
    onde, args = _onde(turma_ids, dias, estudante_id=estudante_id)
    linhas = _consultar(
        "select date_trunc('week', t.criado_em)::date as semana, t.componente, "
        "count(*) filter (where t.primeira) as feitas, count(*) filter (where t.primeira and t.acertou) as certas "
        f"from tutor.pratica_tentativas t where {onde} and t.quiz_id is null group by 1, 2 order by 1, 2",
        args,
    )
    return [
        {"semana": r["semana"].isoformat(), "componente": r["componente"], "feitas": r["feitas"], "certas": r["certas"],
         "acerto": _pct(r["certas"], r["feitas"])}
        for r in linhas
    ]


def alunos(turma_id: str, dias: int | None) -> dict[str, dict[str, Any]]:
    """Por estudante: última prática, respostas e, por componente, primeiras e acertos (R5.4; estação na tela)."""
    onde, args = _onde([turma_id], dias)
    linhas = _consultar(
        "select t.estudante_id::text as estudante_id, t.componente, max(t.criado_em) as ultima, count(*) as respostas, "
        "count(*) filter (where t.primeira) as feitas, count(*) filter (where t.primeira and t.acertou) as certas "
        f"from tutor.pratica_tentativas t where {onde} group by 1, 2",
        args,
    )
    saida: dict[str, dict[str, Any]] = {}
    for r in linhas:
        a = saida.setdefault(r["estudante_id"], {"ultima": None, "respostas": 0, "feitas": 0, "certas": 0, "componentes": {}})
        a["ultima"] = max(filter(None, [a["ultima"], r["ultima"]]))
        a["respostas"] += r["respostas"]
        a["feitas"] += r["feitas"]
        a["certas"] += r["certas"]
        a["componentes"][r["componente"]] = {"feitas": r["feitas"], "certas": r["certas"],
                                             "acerto": _pct(r["certas"], r["feitas"])}
    for a in saida.values():
        a["acerto"] = _pct(a["certas"], a["feitas"])
        a["ultima"] = a["ultima"].isoformat() if a["ultima"] else None
    return saida


# --- questões ---------------------------------------------------------------------------------------------------


def questoes(
    turma_ids: list[str],
    dias: int | None,
    *,
    componente: str | None = None,
    descritor: str | None = None,
    origem: str | None = None,
    questao_id: str | None = None,
) -> list[dict[str, Any]]:
    """Por questão: vezes que caiu, alunos, acerto e contagem por alternativa; distrator e "poucas" (R4.1–4.4, R7.4).

    Na prática livre (ou em "todas") o acerto é o da primeira resposta; num quiz, o da resposta do quiz.
    """
    onde, args = _onde(turma_ids, dias, componente=componente, descritor=descritor, origem=origem)
    if questao_id:
        onde += " and t.questao_id = %s"
        args.append(questao_id)
    base = "t.quiz_id is not null" if origem and origem not in ("todas", "livre") else "t.primeira"
    contagens = ", ".join(f"count(*) filter (where t.alternativa = '{letra}') as alt_{letra.lower()}" for letra in LETRAS)
    linhas = _consultar(
        "select t.questao_id, max(t.componente) as componente, max(t.descritor_codigo) as descritor, count(*) as vezes, "
        "count(distinct t.estudante_id) as alunos, "
        f"count(*) filter (where {base}) as feitas, count(*) filter (where {base} and t.acertou) as certas, {contagens} "
        f"from tutor.pratica_tentativas t where {onde} group by t.questao_id",
        args,
    )
    saida = []
    for r in linhas:
        item = BANCO.pelo_id(r["questao_id"])
        gabarito = item.questao.gabarito if item else None
        alternativas = {letra: r[f"alt_{letra.lower()}"] for letra in LETRAS if r[f"alt_{letra.lower()}"]}
        erradas = {k: v for k, v in alternativas.items() if k != gabarito}
        saida.append({
            "id": r["questao_id"],
            "componente": r["componente"],
            "descritor": r["descritor"],
            "nivel": item.questao.nivel if item else None,
            "enunciado": (item.questao.enunciado or "")[:160] if item else "",
            "gabarito": gabarito,
            "vezes": r["vezes"],
            "alunos": r["alunos"],
            "feitas": r["feitas"],
            "certas": r["certas"],
            "acerto": _pct(r["certas"], r["feitas"]),
            "alternativas": alternativas,
            "distrator": max(erradas, key=erradas.get) if erradas else None,
            "poucas": r["alunos"] < POUCAS,
        })
    return saida


def ordenar_questoes(lista: list[dict[str, Any]], ordem: str = "mais_erradas") -> list[dict[str, Any]]:
    """Mais erradas (padrão) ou mais acertadas; as com poucas respostas vão para o fim, para não tirar conclusão."""
    if ordem == "mais_acertadas":
        chave = lambda q: (q["poucas"], -(q["acerto"] or 0), -q["alunos"], q["id"])  # noqa: E731
    elif ordem == "mais_vezes":
        chave = lambda q: (-q["vezes"], q["id"])  # noqa: E731
    else:
        chave = lambda q: (q["poucas"], q["acerto"] if q["acerto"] is not None else 101, -q["alunos"], q["id"])  # noqa: E731
    return sorted(lista, key=chave)


# --- aluno ------------------------------------------------------------------------------------------------------


def tentativas_do_aluno(turma_id: str, estudante_id: str, *, pagina: int = 1, por_pagina: int = 30) -> dict[str, Any]:
    """Tudo o que o aluno respondeu na turma, do mais novo ao mais antigo, com a origem (R6.4)."""
    pagina = max(1, pagina)
    linhas = _consultar(
        "select t.questao_id, t.componente, t.descritor_codigo as descritor, t.alternativa, t.acertou, t.primeira, "
        "t.criado_em, t.quiz_id::text as quiz_id, q.nome as quiz, count(*) over () as total "
        "from tutor.pratica_tentativas t left join tutor.pratica_quizzes q on q.id = t.quiz_id "
        "where t.turma_id = %s::uuid and t.estudante_id = %s::uuid order by t.criado_em desc limit %s offset %s",
        [turma_id, estudante_id, por_pagina, (pagina - 1) * por_pagina],
    )
    saida = []
    for r in linhas:
        item = BANCO.pelo_id(r["questao_id"])
        saida.append({
            "id": r["questao_id"],
            "componente": r["componente"],
            "descritor": r["descritor"],
            "enunciado": (item.questao.enunciado or "")[:140] if item else "",
            "alternativa": r["alternativa"],
            "gabarito": item.questao.gabarito if item else None,
            "acertou": r["acertou"],
            "primeira": r["primeira"],
            "quando": r["criado_em"].isoformat(),
            "quiz_id": r["quiz_id"],
            "quiz": r["quiz"],
        })
    return {"total": linhas[0]["total"] if linhas else 0, "pagina": pagina, "por_pagina": por_pagina, "respostas": saida}


def resumo_do_aluno(turma_id: str, estudante_id: str, dias: int | None) -> dict[str, Any]:
    onde, args = _onde([turma_id], dias, estudante_id=estudante_id)
    linhas = _consultar(
        "select t.componente, count(*) as respostas, count(*) filter (where t.primeira) as feitas, "
        "count(*) filter (where t.primeira and t.acertou) as certas, max(t.criado_em) as ultima "
        f"from tutor.pratica_tentativas t where {onde} group by 1 order by 1",
        args,
    )
    componentes = [
        {"componente": r["componente"], "respostas": r["respostas"], "feitas": r["feitas"], "certas": r["certas"],
         "acerto": _pct(r["certas"], r["feitas"])}
        for r in linhas
    ]
    feitas = sum(c["feitas"] for c in componentes)
    certas = sum(c["certas"] for c in componentes)
    ultima = max((r["ultima"] for r in linhas), default=None)
    return {
        "respostas": sum(c["respostas"] for c in componentes),
        "feitas": feitas,
        "certas": certas,
        "acerto": _pct(certas, feitas),
        "ultima": ultima.isoformat() if ultima else None,
        "componentes": componentes,
    }


# --- quizzes ----------------------------------------------------------------------------------------------------


def quizzes_do_aluno(turma_id: str, estudante_id: str) -> list[dict[str, Any]]:
    """A nota do aluno em cada quiz da turma, em ordem de data (R6.3): para ver a melhoria."""
    linhas = _consultar(
        "select q.id::text as id, q.nome, q.componente, q.abre_em, "
        "(select count(*) from tutor.pratica_quiz_questoes qq where qq.quiz_id = q.id) as questoes, "
        "count(t.id) as respondidas, count(t.id) filter (where t.acertou) as certas "
        "from tutor.pratica_quizzes q left join tutor.pratica_tentativas t "
        "  on t.quiz_id = q.id and t.estudante_id = %s::uuid "
        "where q.turma_id = %s::uuid and q.removido_em is null and q.abre_em <= now() "
        "group by q.id order by q.abre_em",
        [estudante_id, turma_id],
    )
    return [
        {"id": r["id"], "nome": r["nome"], "componente": r["componente"], "abre_em": r["abre_em"].isoformat(),
         "questoes": r["questoes"], "respondidas": r["respondidas"], "certas": r["certas"],
         "nota": _pct(r["certas"], r["questoes"]) if r["respondidas"] else None}
        for r in linhas
    ]


def quizzes_da_turma(turma_id: str) -> list[dict[str, Any]]:
    """Por quiz: participação e média de acerto entre quem terminou (R3.5), em ordem de data."""
    linhas = _consultar(
        "with qs as (select q.*, (select count(*) from tutor.pratica_quiz_questoes qq where qq.quiz_id = q.id) as n "
        "  from tutor.pratica_quizzes q where q.turma_id = %s::uuid and q.removido_em is null), "
        "por_aluno as (select t.quiz_id, t.estudante_id, count(*) as feitas, count(*) filter (where t.acertou) as certas "
        "  from tutor.pratica_tentativas t join qs on qs.id = t.quiz_id group by 1, 2) "
        "select qs.id::text as id, qs.nome, qs.componente, qs.descritores, qs.abre_em, qs.fecha_em, qs.encerrado_em, "
        "qs.n as questoes, count(pa.estudante_id) as comecaram, "
        "count(pa.estudante_id) filter (where pa.feitas >= qs.n) as terminaram, "
        "avg(100.0 * pa.certas / nullif(qs.n, 0)) filter (where pa.feitas >= qs.n) as media "
        "from qs left join por_aluno pa on pa.quiz_id = qs.id group by qs.id, qs.nome, qs.componente, qs.descritores, "
        "qs.abre_em, qs.fecha_em, qs.encerrado_em, qs.n order by qs.abre_em desc",
        [turma_id],
    )
    return [
        {"id": r["id"], "nome": r["nome"], "componente": r["componente"], "descritores": list(r["descritores"] or []),
         "abre_em": r["abre_em"].isoformat(), "fecha_em": r["fecha_em"].isoformat(),
         "encerrado_em": r["encerrado_em"].isoformat() if r["encerrado_em"] else None,
         "questoes": r["questoes"], "comecaram": r["comecaram"], "terminaram": r["terminaram"],
         "media": round(float(r["media"])) if r["media"] is not None else None}
        for r in linhas
    ]


def respostas_do_quiz(quiz_id: str) -> list[dict[str, Any]]:
    """Todas as respostas do quiz (estudante, questão, alternativa, acerto): a rota monta a visão (R3)."""
    return _consultar(
        "select t.estudante_id::text as estudante_id, t.questao_id, t.alternativa, t.acertou, t.criado_em, "
        "t.pontos, t.dificil from tutor.pratica_tentativas t where t.quiz_id = %s::uuid order by t.criado_em, t.id",
        [quiz_id],
    )


def contagens_da_pratica(turma_id: str) -> tuple[int, int, int]:
    """Quizzes abertos agora, todos os quizzes (para a tela saber se falta criar o primeiro) e respostas dos últimos 7 dias (resumo da "Prática no Tutor", spec 20261227-1532)."""
    linhas = _consultar(
        "select (select count(*) from tutor.pratica_quizzes where turma_id = %s::uuid and removido_em is null "
        "  and encerrado_em is null and abre_em <= now() and fecha_em > now()) as abertos, "
        "(select count(*) from tutor.pratica_quizzes where turma_id = %s::uuid and removido_em is null) as total, "
        "(select count(*) from tutor.pratica_tentativas where turma_id = %s::uuid "
        "  and criado_em >= now() - interval '7 days') as respostas",
        [turma_id, turma_id, turma_id],
    )
    return int(linhas[0]["abertos"]), int(linhas[0]["total"]), int(linhas[0]["respostas"])

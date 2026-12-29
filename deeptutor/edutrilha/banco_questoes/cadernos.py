"""Cadernos de questões: conjunto que o professor monta e imprime (folha do aluno e folha do professor)."""

from __future__ import annotations

import secrets

from deeptutor.edutrilha.banco_questoes import repositorio
from deeptutor.edutrilha.banco_questoes.modelo import Questao

MAX_QUESTOES = 60
LETRAS = "ABCDE"
_ALFABETO = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"


def novo_id() -> str:
    return "CAD-" + "".join(secrets.choice(_ALFABETO) for _ in range(6))


def criar(professor_id: str, titulo: str, ids: list[str], turma_id: str | None = None) -> tuple[str, list[Questao], list[str]]:
    """Cria o caderno com as questões que existem; devolve (id, questões na ordem, ids inexistentes)."""
    ordenados: list[Questao] = []
    faltam: list[str] = []
    vistos: set[str] = set()
    for i in ids[:MAX_QUESTOES]:
        i = str(i).strip().strip("[]")
        if not i or i in vistos:
            continue
        vistos.add(i)
        q = repositorio.ver(i)
        (ordenados if q else faltam).append(q or i)  # type: ignore[arg-type]
    if not ordenados:
        raise ValueError("Nenhuma das questões informadas existe no banco.")
    comps = {q.componente for q in ordenados}
    anos = {q.ano_avaliado for q in ordenados}
    cid = novo_id()
    with repositorio._cursor() as cur:
        cur.execute(
            "insert into tutor.cadernos (id, titulo, professor_id, turma_id, componente, ano_avaliado) values (%s,%s,%s,%s,%s,%s)",
            (cid, titulo.strip()[:200] or "Caderno de questões", professor_id, turma_id,
             next(iter(comps)) if len(comps) == 1 else None, next(iter(anos)) if len(anos) == 1 else None),
        )
        for ordem, q in enumerate(ordenados, start=1):
            cur.execute("insert into tutor.cadernos_questoes (caderno_id, questao_id, ordem) values (%s,%s,%s)", (cid, q.id, ordem))
            cur.execute("update tutor.questoes set usos = usos + 1, atualizado_em = now() where id = %s", (q.id,))
    from deeptutor.edutrilha.uso.registrar import registrar  # spec 20261227-1700 (D7): folha conta como uso

    registrar("folha", professor_id=professor_id, turma_id=turma_id)
    return cid, ordenados, faltam


def ler(caderno_id: str, professor_id: str) -> tuple[dict, list[Questao]] | None:
    """Só o dono lê o próprio caderno (as questões em si são compartilhadas)."""
    cols = repositorio._COLUNAS
    with repositorio._cursor() as cur:
        cur.execute(
            "select id, titulo from tutor.cadernos where id = %s and professor_id = %s and removido_em is null",
            (caderno_id, professor_id),
        )
        cab = cur.fetchone()
        if not cab:
            return None
        cur.execute(
            f"select {', '.join('q.' + c for c in cols)} from tutor.cadernos_questoes cq "
            "join tutor.questoes q on q.id = cq.questao_id where cq.caderno_id = %s order by cq.ordem",
            (caderno_id,),
        )
        questoes = [repositorio._para_questao(r) for r in cur.fetchall()]
    return {"id": cab[0], "titulo": cab[1]}, questoes


def listar(professor_id: str, limite: int = 20) -> list[dict]:
    with repositorio._cursor() as cur:
        cur.execute(
            "select c.id, c.titulo, c.criado_em, count(cq.questao_id) from tutor.cadernos c "
            "left join tutor.cadernos_questoes cq on cq.caderno_id = c.id "
            "where c.professor_id = %s and c.removido_em is null group by c.id order by c.criado_em desc limit %s",
            (professor_id, max(1, min(limite, 50))),
        )
        return [{"id": r[0], "titulo": r[1], "criado_em": r[2].strftime("%d/%m/%Y"), "questoes": r[3]} for r in cur.fetchall()]


def _item(n: int, q: Questao) -> list[str]:
    linhas = []
    if q.texto_base:
        linhas += [f"> {q.texto_base}", ""]
    if q.marcador_figura():
        linhas += [q.marcador_figura(), ""]
    linhas.append(f"**{n}. [{q.id}] {q.enunciado}**")
    linhas += [f"{LETRAS[i]}) {a}" for i, a in enumerate(q.alternativas)]
    linhas.append("")
    return linhas


def _rotulo_do_nivel(q: Questao) -> str:
    """Ano leve: o nome do nível ("Precisa de apoio", "No caminho", "Avançando"); 5º e 9º: "nível N" (spec 20261228-2203)."""
    from deeptutor.edutrilha.banco_questoes.leve import NOME_DO_NUMERO
    from deeptutor.edutrilha.pratica.anos import tipo_do_ano

    if tipo_do_ano(q.ano_avaliado) == "leve" and q.nivel in NOME_DO_NUMERO:
        return NOME_DO_NUMERO[q.nivel]
    return f"nível {q.nivel}"


def folhas(titulo: str, caderno_id: str, questoes: list[Questao]) -> str:
    """Markdown com as duas folhas; os títulos são os que a impressão reconhece."""
    aluno = ["## Folha do aluno", f"**{titulo}**", (f"*Caderno {caderno_id}. " if caderno_id else "*") + "Nome: ________________  Turma: ______  Data: ___/___/_____*", ""]
    prof = ["## Folha do professor", f"**{titulo}**", (f"*Caderno {caderno_id}*" if caderno_id else ""), "", "**Gabarito:** " + " · ".join(f"{n}) {q.gabarito}" for n, q in enumerate(questoes, 1)), ""]
    for n, q in enumerate(questoes, 1):
        aluno += _item(n, q)
        prof.append(f"**{n}. [{q.id}]** {q.descritor_codigo} · {_rotulo_do_nivel(q)} · {q.bloom}")
        prof.append(f"Resposta: **{q.gabarito}**" + (f". {q.nota_pedagogica}" if q.nota_pedagogica else ""))
        prof.append("")
    return "\n".join(aluno) + "\n" + "\n".join(prof)

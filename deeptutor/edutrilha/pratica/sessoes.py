"""Sessão única do aluno (spec 20261227-0037, D15, R13.5–13.6). Tabela ``tutor.pratica_sessoes``.

Uma sessão ativa por estudante (índice único parcial). Entrar de novo encerra a anterior; o motivo diz o porquê:

- ``outra_entrada``: o mesmo aluno entrou em outro aparelho (o que o professor vê como "entrada duplicada");
- ``sair``: o aluno saiu, ou entrou de novo no mesmo navegador (o cookie trazia a sessão anterior);
- ``vencida``: a anterior já tinha passado das 8 h do cookie (não é duplicada);
- ``codigo``: o professor desativou ou trocou o código da turma.

Sem IP, sem aparelho: só estudante, turma e horários.
"""

from __future__ import annotations

from dataclasses import dataclass

from deeptutor.edutrilha.pratica import banco

MOTIVOS = ("sair", "outra_entrada", "codigo", "vencida")
DIAS_DO_AVISO = 7


@dataclass(frozen=True)
class Aberta:
    id: str
    derrubou: bool  # encerrou uma sessão de outro aparelho


def abrir(estudante_id: str, turma_id: str, *, anterior: str | None = None, horas: int = 8) -> Aberta:
    """Encerra a sessão ativa do aluno (com o motivo certo) e abre outra, numa transação.

    ``anterior`` é a sessão do cookie que o navegador já tinha (mesmo aparelho: não conta como duplicada).
    Duas entradas ao mesmo tempo: o índice único deixa uma só passar; a outra tenta de novo e derruba a primeira.
    """
    for tentativa in range(3):
        try:
            with banco.transacao() as cur:
                cur.execute(
                    "update tutor.pratica_sessoes set encerrada_em = now(), motivo = case "
                    "  when id::text = %s then 'sair' "
                    "  when iniciada_em < now() - make_interval(hours => %s) then 'vencida' "
                    "  else 'outra_entrada' end "
                    "where estudante_id = %s and encerrada_em is null returning motivo",
                    (anterior or "", horas, estudante_id),
                )
                derrubou = any(r[0] == "outra_entrada" for r in cur.fetchall())
                cur.execute(
                    "insert into tutor.pratica_sessoes (estudante_id, turma_id) values (%s, %s) returning id",
                    (estudante_id, turma_id),
                )
                return Aberta(str(cur.fetchone()[0]), derrubou)
        except Exception as exc:
            if "pratica_sessoes_ativa_uq" not in str(exc) or tentativa == 2:
                raise
    raise RuntimeError("não abriu a sessão")  # inalcançável


def situacao(sessao_id: str) -> str | None:
    """``None`` se a sessão está ativa; senão o motivo do encerramento (ou ``"desconhecida"``)."""
    with banco.cursor() as cur:
        cur.execute("select encerrada_em, motivo from tutor.pratica_sessoes where id::text = %s", (sessao_id,))
        linha = cur.fetchone()
    if linha is None:
        return "desconhecida"
    return None if linha[0] is None else (linha[1] or "desconhecida")


def encerrar(sessao_id: str, motivo: str = "sair") -> None:
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.pratica_sessoes set encerrada_em = now(), motivo = %s "
            "where id::text = %s and encerrada_em is null",
            (motivo, sessao_id),
        )


def encerrar_da_turma(turma_id: str, cur=None) -> list[str]:
    """Código desativado ou trocado: encerra as sessões ativas da turma. Devolve os ids (para limpar o cache)."""
    sql = (
        "update tutor.pratica_sessoes set encerrada_em = now(), motivo = 'codigo' "
        "where turma_id = %s and encerrada_em is null returning id"
    )
    if cur is not None:
        cur.execute(sql, (turma_id,))
        return [str(r[0]) for r in cur.fetchall()]
    with banco.cursor() as c:
        c.execute(sql, (turma_id,))
        return [str(r[0]) for r in c.fetchall()]


def duplicadas(turma_id: str, dias: int = DIAS_DO_AVISO) -> dict[str, int]:
    """Por estudante, quantas vezes entrou em outro aparelho nos últimos ``dias`` (só quem teve alguma)."""
    with banco.cursor() as cur:
        cur.execute(
            "select estudante_id, count(*) as vezes from tutor.pratica_sessoes "
            "where turma_id = %s and motivo = 'outra_entrada' and encerrada_em > now() - make_interval(days => %s) "
            "group by estudante_id",
            (turma_id, dias),
        )
        return {str(r["estudante_id"]): int(r["vezes"]) for r in banco.linhas(cur)}

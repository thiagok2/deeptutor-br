"""Leituras do EduTrilha (só ``tutor_leitura.*``) e gravações da Prática (``tutor.pratica_*``). Spec 20261227-0037.

Tudo pelo pool da Prática (``banco``). Erros de banco sobem; as rotas decidem a resposta.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
import threading
import time
from typing import Any

from deeptutor.edutrilha.pratica import banco
from deeptutor.edutrilha.pratica.ordem import Historico

logger = logging.getLogger(__name__)

CACHE_TURMA = 60.0
SITUACAO_ATIVA = "ATIVO"


# --- turma e alunos (EduTrilha, views de contrato) --------------------------------------------------------------


@dataclass(frozen=True)
class AlunoDaTurma:
    estudante_id: str
    nome: str


def alunos_da_turma(turma_id: str) -> list[AlunoDaTurma]:
    """Alunos ativos da turma, pelo nome de exibição (só para a tela de entrada)."""
    with banco.cursor() as cur:
        cur.execute(
            "select estudante_id, nome from tutor_leitura.turma_estudantes "
            "where turma_id = %s and situacao = %s and coalesce(nome, '') <> '' order by nome",
            (turma_id, SITUACAO_ATIVA),
        )
        return [AlunoDaTurma(str(r["estudante_id"]), str(r["nome"])) for r in banco.linhas(cur)]


def aluno_ativo(turma_id: str, estudante_id: str) -> AlunoDaTurma | None:
    with banco.cursor() as cur:
        cur.execute(
            "select estudante_id, nome from tutor_leitura.turma_estudantes "
            "where turma_id = %s and estudante_id = %s and situacao = %s",
            (turma_id, estudante_id, SITUACAO_ATIVA),
        )
        achados = banco.linhas(cur)
    return AlunoDaTurma(str(achados[0]["estudante_id"]), str(achados[0]["nome"])) if achados else None


_turmas: dict[str, tuple[float, dict[str, Any] | None]] = {}
_turmas_lock = threading.Lock()


def turma(turma_id: str) -> dict[str, Any] | None:
    """Nome, ano e escola da turma (cache de 60 s)."""
    agora = time.monotonic()
    with _turmas_lock:
        guardada = _turmas.get(turma_id)
        if guardada and agora - guardada[0] < CACHE_TURMA:
            return guardada[1]
    with banco.cursor() as cur:
        cur.execute(
            "select turma_id, nome, ano_escolar, escola_nome from tutor_leitura.turma_detalhes where turma_id = %s",
            (turma_id,),
        )
        achados = banco.linhas(cur)
    dados = (
        {
            "turma_id": str(achados[0]["turma_id"]),
            "nome": achados[0]["nome"] or "",
            "ano_escolar": achados[0]["ano_escolar"] or "",
            "escola": achados[0]["escola_nome"] or "",
        }
        if achados
        else None
    )
    with _turmas_lock:
        _turmas[turma_id] = (agora, dados)
    return dados


def tem_pratica(dados_da_turma: dict[str, Any] | None) -> bool:
    """A turma é de um ano com prática (hoje só o 9º; a lista fica em ``anos``, spec 20261227-1608, D1)."""
    from deeptutor.edutrilha.pratica.anos import ano_tem_pratica

    return bool(dados_da_turma) and ano_tem_pratica(dados_da_turma.get("ano_escolar"))


# --- liberações (o que o professor abriu para a turma) ----------------------------------------------------------

_liberacoes: dict[str, tuple[float, list[dict[str, Any]]]] = {}
_liberacoes_lock = threading.Lock()


def liberacoes(turma_id: str, *, cache: bool = True) -> list[dict[str, Any]]:
    agora = time.monotonic()
    if cache:
        with _liberacoes_lock:
            guardada = _liberacoes.get(turma_id)
            if guardada and agora - guardada[0] < CACHE_TURMA:
                return guardada[1]
    with banco.cursor() as cur:
        cur.execute(
            "select id, componente, descritor_codigo, por_estacao, criado_em from tutor.pratica_liberacoes "
            "where turma_id = %s and removido_em is null order by componente, descritor_codigo nulls first",
            (turma_id,),
        )
        dados = [
            {
                "id": str(r["id"]),
                "componente": r["componente"],
                "descritor": r["descritor_codigo"],
                "por_estacao": bool(r["por_estacao"]),
                "criado_em": r["criado_em"].isoformat() if r["criado_em"] else None,
            }
            for r in banco.linhas(cur)
        ]
    with _liberacoes_lock:
        _liberacoes[turma_id] = (agora, dados)
    return dados


def esquecer_liberacoes(turma_id: str) -> None:
    with _liberacoes_lock:
        _liberacoes.pop(turma_id, None)


def liberar(turma_id: str, componente: str, descritor: str | None, criado_por: str, *, por_estacao: bool = False) -> str:
    with banco.cursor() as cur:
        cur.execute(
            "select id from tutor.pratica_liberacoes where turma_id = %s and componente = %s "
            "and descritor_codigo is not distinct from %s and por_estacao = %s and removido_em is null",
            (turma_id, componente, descritor, por_estacao),
        )
        ja = cur.fetchone()
        if ja:
            esquecer_liberacoes(turma_id)
            return str(ja[0])
        cur.execute(
            "insert into tutor.pratica_liberacoes (turma_id, componente, descritor_codigo, por_estacao, criado_por) "
            "values (%s, %s, %s, %s, %s) returning id",
            (turma_id, componente, descritor, por_estacao, criado_por),
        )
        novo = str(cur.fetchone()[0])
    esquecer_liberacoes(turma_id)
    return novo


def retirar(turma_id: str, liberacao_id: str) -> bool:
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.pratica_liberacoes set removido_em = now() where id = %s and turma_id = %s "
            "and removido_em is null",
            (liberacao_id, turma_id),
        )
        mudou = cur.rowcount == 1
    esquecer_liberacoes(turma_id)
    return mudou


def liberada(lib: list[dict[str, Any]], componente: str, descritor: str) -> bool:
    """A questão (componente, descritor) está aberta para a turma? ``por_estacao`` ainda vale como o componente todo
    até a estação entrar (tarefa 10)."""
    return any(l["componente"] == componente and (l["descritor"] in (None, descritor)) for l in lib)


# --- tentativas -------------------------------------------------------------------------------------------------


def historico(estudante_id: str) -> dict[str, Historico]:
    """Por questão: se o aluno já fez e se a última tentativa foi certa."""
    with banco.cursor() as cur:
        cur.execute(
            "select distinct on (questao_id) questao_id, acertou from tutor.pratica_tentativas "
            "where estudante_id = %s order by questao_id, criado_em desc, id desc",
            (estudante_id,),
        )
        return {r["questao_id"]: Historico(True, bool(r["acertou"])) for r in banco.linhas(cur)}


def ultimas_respostas(estudante_id: str, componente: str, n: int = 20) -> list[bool]:
    """Acertos das últimas ``n`` respostas do aluno no componente (Prática e quiz), da mais recente (spec 1700, D5)."""
    with banco.cursor() as cur:
        cur.execute(
            "select acertou from tutor.pratica_tentativas where estudante_id = %s and componente = %s "
            "order by criado_em desc, id desc limit %s",
            (estudante_id, componente, n),
        )
        return [bool(r["acertou"]) for r in banco.linhas(cur)]


def ultimas_respostas_da_turma(turma_id: str, componente: str, n: int = 20) -> dict[str, list[bool]]:
    """Por aluno da turma: os acertos das últimas ``n`` respostas no componente, da mais recente. Sem nomes."""
    with banco.cursor() as cur:
        cur.execute(
            "select estudante_id, acertou from ("
            "  select estudante_id, acertou, row_number() over (partition by estudante_id "
            "    order by criado_em desc, id desc) as ordem "
            "  from tutor.pratica_tentativas where turma_id = %s and componente = %s"
            ") x where ordem <= %s order by estudante_id, ordem",
            (turma_id, componente, n),
        )
        por_aluno: dict[str, list[bool]] = {}
        for r in banco.linhas(cur):
            por_aluno.setdefault(str(r["estudante_id"]), []).append(bool(r["acertou"]))
        return por_aluno


class JaRespondida(Exception):
    """A questão já foi respondida neste quiz."""


def gravar_tentativa(
    estudante_id: str,
    turma_id: str,
    questao_id: str,
    componente: str,
    descritor: str,
    alternativa: str,
    acertou: bool,
    faixa: str | None = None,
    *,
    quiz_id: str | None = None,
    jogo: bool = False,
) -> Any:
    """Grava e devolve se esta foi a 1ª tentativa do aluno nesta questão (a que conta nos acertos).

    Com ``quiz_id`` (spec 20261227-0954), a resposta é do quiz: a segunda resposta à mesma questão no mesmo quiz
    levanta ``JaRespondida`` (índice único ``pratica_tentativas_quiz_uq``).
    """
    if jogo and quiz_id:
        return _gravar_no_jogo(estudante_id, turma_id, questao_id, componente, descritor, alternativa, acertou, faixa,
                               quiz_id)
    sql = (
        "insert into tutor.pratica_tentativas (estudante_id, turma_id, questao_id, componente, descritor_codigo, "
        "alternativa, acertou, primeira, faixa, quiz_id) values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    )
    valores = [estudante_id, turma_id, questao_id, componente, descritor, alternativa, acertou]
    with banco.cursor() as cur:
        cur.execute(
            "select 1 from tutor.pratica_tentativas where estudante_id = %s and questao_id = %s and primeira",
            (estudante_id, questao_id),
        )
        primeira = cur.fetchone() is None
    try:
        with banco.cursor() as cur:
            cur.execute(sql, (*valores, primeira, faixa, quiz_id))
        return primeira
    except Exception as exc:
        if "pratica_tentativas_quiz_uq" in str(exc):
            raise JaRespondida() from None
        # Dois cliques ao mesmo tempo: o índice único garante uma só "primeira".
        if primeira and "pratica_tentativas_primeira_uq" in str(exc):
            with banco.cursor() as cur:
                cur.execute(sql, (*valores, False, faixa, quiz_id))
            return False
        raise


def resumo_do_aluno(estudante_id: str) -> dict[str, Any]:
    """Por componente: questões feitas e acertos na 1ª tentativa; por descritor, o mesmo."""
    with banco.cursor() as cur:
        cur.execute(
            "select componente, descritor_codigo, count(*) as feitas, count(*) filter (where acertou) as certas "
            "from tutor.pratica_tentativas where estudante_id = %s and primeira group by 1, 2 order by 1, 2",
            (estudante_id,),
        )
        linhas = banco.linhas(cur)
    por_componente: dict[str, dict[str, Any]] = {}
    for r in linhas:
        c = por_componente.setdefault(r["componente"], {"feitas": 0, "certas": 0, "descritores": []})
        c["feitas"] += r["feitas"]
        c["certas"] += r["certas"]
        c["descritores"].append({"descritor": r["descritor_codigo"], "feitas": r["feitas"], "certas": r["certas"]})
    return por_componente


def _gravar_no_jogo(
    estudante_id: str, turma_id: str, questao_id: str, componente: str, descritor: str, alternativa: str,
    acertou: bool, faixa: str | None, quiz_id: str,
):
    """Resposta de quiz com modo jogo (spec 20261227-1343, D2): calcula e grava ``pontos`` e ``dificil`` junto.

    Devolve um ``jogo.Lance``. A sequência sai das respostas anteriores do aluno no quiz; a dificuldade, do acerto dos
    colegas nesta questão do quiz (ou do histórico da questão, quando a turma ainda respondeu pouco).
    """
    from deeptutor.edutrilha.pratica import jogo

    with banco.cursor() as cur:
        cur.execute(
            "select acertou, pontos from tutor.pratica_tentativas where quiz_id = %s::uuid and estudante_id = %s::uuid "
            "order by criado_em, id",
            (quiz_id, estudante_id),
        )
        anteriores = banco.linhas(cur)
        cur.execute(
            "select count(*) filter (where acertou), count(*) from tutor.pratica_tentativas "
            "where quiz_id = %s::uuid and questao_id = %s and estudante_id <> %s::uuid",
            (quiz_id, questao_id, estudante_id),
        )
        turma = tuple(int(x) for x in cur.fetchone())
        historico = None
        if turma[1] < jogo.MINIMO_TURMA:
            cur.execute(
                "select count(*) filter (where acertou), count(*) from tutor.pratica_tentativas "
                "where questao_id = %s and primeira",
                (questao_id,),
            )
            historico = tuple(int(x) for x in cur.fetchone())
        cur.execute(
            "select 1 from tutor.pratica_tentativas where estudante_id = %s and questao_id = %s and primeira",
            (estudante_id, questao_id),
        )
        primeira = cur.fetchone() is None
    dificil = jogo.e_dificil(turma, historico)
    seq = jogo.sequencia([bool(r["acertou"]) for r in anteriores], acertou)
    ganhou = jogo.pontos(acertou, seq, dificil is not None)
    sql = (
        "insert into tutor.pratica_tentativas (estudante_id, turma_id, questao_id, componente, descritor_codigo, "
        "alternativa, acertou, primeira, faixa, quiz_id, pontos, dificil) "
        "values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    )
    valores = [estudante_id, turma_id, questao_id, componente, descritor, alternativa, acertou]
    try:
        with banco.cursor() as cur:
            cur.execute(sql, (*valores, primeira, faixa, quiz_id, ganhou, dificil is not None))
    except Exception as exc:
        if "pratica_tentativas_quiz_uq" in str(exc):
            raise JaRespondida() from None
        if primeira and "pratica_tentativas_primeira_uq" in str(exc):
            primeira = False
            with banco.cursor() as cur:
                cur.execute(sql, (*valores, False, faixa, quiz_id, ganhou, dificil is not None))
        else:
            raise
    return jogo.Lance(primeira, ganhou, seq, jogo.total(anteriores) + ganhou, dificil)


# --- descritores (spec 20261227-1532, D3) -----------------------------------------------------------------------------

_descritores: dict[tuple[str, str], dict[str, str]] = {}
_descritores_lock = threading.Lock()


def descritores(componente: str, ano: str = "9º ano") -> dict[str, str]:
    """Código → descrição, de ``tutor_leitura.descritores``, com cache por processo. Falhou: ``{}`` (sem cache)."""
    with _descritores_lock:
        guardado = _descritores.get((componente, ano))
    if guardado is not None:
        return guardado
    try:
        with banco.cursor() as cur:
            cur.execute(
                "select codigo, descricao from tutor_leitura.descritores where componente = %s and ano_avaliado = %s",
                (componente, ano),
            )
            nomes = {r["codigo"]: r["descricao"] or "" for r in banco.linhas(cur)}
    except Exception:
        return {}
    with _descritores_lock:
        _descritores[(componente, ano)] = nomes
    return nomes


# --- EduTrilha na página do aluno (spec 20261227-1532, D1) ------------------------------------------------------------


def resultados_do_aluno(estudante_id: str) -> list[dict[str, Any]]:
    """As avaliações do aluno no EduTrilha (todas as turmas), em ordem de data, por componente."""
    with banco.cursor() as cur:
        cur.execute(
            "select componente, faixa, nome_da_faixa, nivel, proficiencia, acertos, itens_validos, acertos_por_descritor, "
            "rodada, nome_da_rodada, ano_avaliado, publicada_em, demonstracao "
            "from tutor_leitura.estacao_resultados where estudante_id = %s::uuid "
            "order by componente, publicada_em nulls first, rodada",
            (estudante_id,),
        )
        return banco.linhas(cur)


def _numero(valor: Any) -> float | None:
    return float(valor) if valor is not None else None


def edutrilha_do_aluno(linhas: list[dict[str, Any]]) -> dict[str, Any]:
    """Monta o bloco ``edutrilha``: por componente, a última avaliação, a evolução e os acertos por descritor da
    última. Função pura (as linhas vêm de ``resultados_do_aluno``)."""
    por_componente: dict[str, list[dict[str, Any]]] = {}
    for r in linhas:
        por_componente.setdefault(r["componente"], []).append(r)
    componentes = []
    for comp in sorted(por_componente):
        lista = por_componente[comp]
        ultima = lista[-1]
        por_descritor = {}
        for d, v in (ultima.get("acertos_por_descritor") or {}).items():
            try:
                por_descritor[d] = {"itens": int(v.get("itens", 0)), "acertos": int(v.get("acertos", 0))}
            except (AttributeError, TypeError, ValueError):
                continue
        componentes.append({
            "componente": comp,
            "ultima": {
                "faixa": ultima["faixa"],
                "nome_da_faixa": ultima["nome_da_faixa"],
                "nivel": ultima["nivel"],
                "proficiencia": _numero(ultima["proficiencia"]),
                "acertos": ultima["acertos"],
                "itens": ultima["itens_validos"],
                "avaliacao": ultima["nome_da_rodada"],
                "ano_avaliado": ultima["ano_avaliado"],
                "publicada_em": ultima["publicada_em"].isoformat() if ultima["publicada_em"] else None,
                "demonstracao": bool(ultima["demonstracao"]),
            },
            "evolucao": [
                {
                    "avaliacao": r["nome_da_rodada"],
                    "publicada_em": r["publicada_em"].isoformat() if r["publicada_em"] else None,
                    "proficiencia": _numero(r["proficiencia"]),
                    "faixa": r["faixa"],
                    "nome_da_faixa": r["nome_da_faixa"],
                    "nivel": r["nivel"],
                }
                for r in lista
            ],
            "por_descritor": por_descritor,
        })
    return {"componentes": componentes}

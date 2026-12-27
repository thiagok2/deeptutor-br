"""Quiz do professor (spec 20261227-0954, D1 e D4): um conjunto fixo de questões para a turma, com nome e prazo.

Tabelas ``tutor.pratica_quizzes`` e ``tutor.pratica_quiz_questoes``; as respostas são tentativas com ``quiz_id``.
Sem IA: o sorteio é por contagem (primeiro o que a turma ainda não fez) e acaso.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import random
import threading
import time
from typing import Any

from deeptutor.edutrilha.pratica import banco, jogo
from deeptutor.edutrilha.pratica.anos import numero_do_ano
from deeptutor.edutrilha.pratica.questoes import BANCO

MIN_QUESTOES = 5
MAX_QUESTOES = 30
JANELA_DO_ALUNO = 30  # dias: quizzes encerrados que o aluno ainda vê para rever


class Recusa(Exception):
    """Pedido que não pode ser atendido (a rota responde 400/409 com a mensagem)."""

    def __init__(self, mensagem: str, status: int = 400) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status


@dataclass(frozen=True)
class Quiz:
    id: str
    turma_id: str
    nome: str
    componente: str
    descritores: list[str]
    abre_em: datetime
    fecha_em: datetime
    encerrado_em: datetime | None
    modo_jogo: bool = False  # spec 20261227-1343; no banco, o padrão é ligado
    ranking_para_alunos: bool = False  # spec 20261227-1532 (D10): alunos veem o top 5 quando o quiz fecha

    def estado(self, agora: datetime | None = None) -> str:
        agora = agora or datetime.now(timezone.utc)
        if self.encerrado_em is not None or agora >= self.fecha_em:
            return "encerrado"
        if agora < self.abre_em:
            return "agendado"
        return "aberto"

    def para_tela(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "nome": self.nome,
            "componente": self.componente,
            "descritores": self.descritores,
            "abre_em": self.abre_em.isoformat(),
            "fecha_em": self.fecha_em.isoformat(),
            "encerrado_em": self.encerrado_em.isoformat() if self.encerrado_em else None,
            "estado": self.estado(),
            "modo_jogo": self.modo_jogo,
            "ranking_para_alunos": self.ranking_para_alunos,
        }


_COLUNAS = (
    "id::text as id, turma_id::text as turma_id, nome, componente, descritores, abre_em, fecha_em, encerrado_em, "
    "modo_jogo, ranking_para_alunos"
)


def _de(r: dict[str, Any]) -> Quiz:
    return Quiz(r["id"], r["turma_id"], r["nome"], r["componente"], list(r["descritores"] or []), r["abre_em"],
                r["fecha_em"], r["encerrado_em"], bool(r.get("modo_jogo")), bool(r.get("ranking_para_alunos")))


def ler(quiz_id: str) -> Quiz | None:
    with banco.cursor() as cur:
        cur.execute(f"select {_COLUNAS} from tutor.pratica_quizzes where id::text = %s and removido_em is null", (quiz_id,))
        linhas = banco.linhas(cur)
    return _de(linhas[0]) if linhas else None


def da_turma(turma_id: str) -> list[Quiz]:
    with banco.cursor() as cur:
        cur.execute(
            f"select {_COLUNAS} from tutor.pratica_quizzes where turma_id = %s::uuid and removido_em is null "
            "order by abre_em desc",
            (turma_id,),
        )
        return [_de(r) for r in banco.linhas(cur)]


def questoes_do_quiz(quiz_id: str) -> list[str]:
    with banco.cursor() as cur:
        cur.execute("select questao_id from tutor.pratica_quiz_questoes where quiz_id = %s::uuid order by posicao", (quiz_id,))
        return [r[0] for r in cur.fetchall()]


def tem_respostas(quiz_id: str) -> bool:
    with banco.cursor() as cur:
        cur.execute("select 1 from tutor.pratica_tentativas where quiz_id = %s::uuid limit 1", (quiz_id,))
        return cur.fetchone() is not None


# --- sorteio ------------------------------------------------------------------------------------------------------


def _ano_da_turma(turma_id: str) -> str:
    """O ano da turma; vazio (nenhuma questão) se a turma não for achada (P2)."""
    from deeptutor.edutrilha.pratica import repositorio

    return str((repositorio.turma(turma_id) or {}).get("ano_escolar") or "")


def _feitas_pela_turma(turma_id: str) -> dict[str, int]:
    with banco.cursor() as cur:
        cur.execute(
            "select questao_id, count(*) from tutor.pratica_tentativas where turma_id = %s::uuid group by 1", (turma_id,)
        )
        return {r[0]: int(r[1]) for r in cur.fetchall()}


def sortear(
    componente: str,
    descritores: list[str],
    quantidade: int,
    feitas: dict[str, int],
    *,
    evitar: set[str] | None = None,
    semente: str | None = None,
    ano: str | None = None,
) -> list[str]:
    """Escolhe ``quantidade`` questões: assuntos em rodízio (divisão igual) e, dentro de cada assunto, primeiro as
    que a turma ainda não fez, depois as menos feitas; empate por sorteio. Função pura (o banco vem da memória).
    Com ``ano``, só questões desse ano (spec 20261227-1700, D2).

    O EduTrilha guarda alguns itens duas vezes, com o mesmo texto (o ATIVO e o rascunho ``P-…``): o quiz nunca leva
    duas questões de texto igual."""
    acaso = random.Random(semente)
    evitar = evitar or set()
    por_descritor: dict[str, list[str]] = {}
    texto: dict[str, str] = {}
    for item in BANCO.todos(ano):
        q = item.questao
        if q.componente != componente or q.id in evitar:
            continue
        if descritores and q.descritor_codigo not in descritores:
            continue
        por_descritor.setdefault(q.descritor_codigo, []).append(q.id)
        texto[q.id] = f"{(q.texto_base or '').strip()}|{q.enunciado.strip()}"
    filas = []
    for d in sorted(por_descritor, key=lambda d: (len(d), d)):
        ids = por_descritor[d]
        acaso.shuffle(ids)
        filas.append(sorted(ids, key=lambda i: feitas.get(i, 0)))
    acaso.shuffle(filas)
    escolhidas: list[str] = []
    vistos: set[str] = set()
    while len(escolhidas) < quantidade and any(filas):
        for fila in filas:
            while fila and texto[fila[0]] in vistos:
                fila.pop(0)
            if fila and len(escolhidas) < quantidade:
                qid = fila.pop(0)
                vistos.add(texto[qid])
                escolhidas.append(qid)
    return escolhidas


# --- professor ----------------------------------------------------------------------------------------------------


def _validar(nome: str, componente: str, quantidade: int, abre_em: datetime, fecha_em: datetime) -> None:
    if not 1 <= len(nome.strip()) <= 80:
        raise Recusa("Dê um nome ao quiz (até 80 letras).")
    if componente not in ("LP", "MT"):
        raise Recusa("Componente desconhecido.")
    if not MIN_QUESTOES <= quantidade <= MAX_QUESTOES:
        raise Recusa(f"O quiz tem de {MIN_QUESTOES} a {MAX_QUESTOES} questões.")
    if fecha_em <= abre_em:
        raise Recusa("O prazo tem de ser depois da abertura.")


def criar(
    turma_id: str,
    nome: str,
    componente: str,
    descritores: list[str],
    quantidade: int,
    abre_em: datetime,
    fecha_em: datetime,
    criado_por: str,
    questoes: list[str] | None = None,
    modo_jogo: bool = True,
    ranking_para_alunos: bool = False,
) -> Quiz:
    """Cria o quiz e as questões numa transação. Com ``questoes`` (do banco), usa essas; sem, sorteia."""
    descritores = sorted({d.strip().upper() for d in descritores if d.strip()})
    if questoes:
        ids = []
        for qid in questoes:
            item = BANCO.pelo_id(qid)
            if item is None or item.questao.componente != componente:
                raise Recusa("Há questão marcada de outro componente ou fora do banco.")
            if numero_do_ano(item.questao.ano_avaliado) != numero_do_ano(_ano_da_turma(turma_id)):
                raise Recusa("Há questão marcada de outro ano.")
            if qid not in ids:
                ids.append(qid)
        quantidade = len(ids)
        _validar(nome, componente, quantidade, abre_em, fecha_em)
    else:
        _validar(nome, componente, quantidade, abre_em, fecha_em)
        ids = sortear(componente, descritores, quantidade, _feitas_pela_turma(turma_id), ano=_ano_da_turma(turma_id))
        if len(ids) < MIN_QUESTOES:
            raise Recusa("Não há questões suficientes desses assuntos no banco.")
    with banco.transacao() as cur:
        cur.execute(
            "insert into tutor.pratica_quizzes (turma_id, nome, componente, descritores, abre_em, fecha_em, criado_por, "
            f"modo_jogo, ranking_para_alunos) values (%s, %s, %s, %s, %s, %s, %s, %s, %s) returning {_COLUNAS}",
            (turma_id, nome.strip(), componente, descritores, abre_em, fecha_em, criado_por, bool(modo_jogo),
             bool(ranking_para_alunos)),
        )
        quiz = _de(banco.linhas(cur)[0])
        for posicao, qid in enumerate(ids, start=1):
            cur.execute(
                "insert into tutor.pratica_quiz_questoes (quiz_id, posicao, questao_id) values (%s, %s, %s)",
                (quiz.id, posicao, qid),
            )
    return quiz


def _sem_respostas(quiz: Quiz) -> None:
    if tem_respostas(quiz.id):
        raise Recusa("Algum aluno já respondeu: as questões do quiz não mudam mais.", 409)


def trocar(quiz: Quiz, posicao: int) -> str:
    """Troca a questão da posição por outra do mesmo descritor (só antes da primeira resposta)."""
    _sem_respostas(quiz)
    atuais = questoes_do_quiz(quiz.id)
    if not 1 <= posicao <= len(atuais):
        raise Recusa("Posição inválida.")
    velha = BANCO.pelo_id(atuais[posicao - 1])
    descritor = velha.questao.descritor_codigo if velha else None
    nova = sortear(quiz.componente, [descritor] if descritor else quiz.descritores, 1,
                   _feitas_pela_turma(quiz.turma_id), evitar=set(atuais), ano=_ano_da_turma(quiz.turma_id))
    if not nova:
        raise Recusa("Não há outra questão deste assunto no banco.")
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.pratica_quiz_questoes set questao_id = %s where quiz_id = %s::uuid and posicao = %s",
            (nova[0], quiz.id, posicao),
        )
    return nova[0]


def sortear_de_novo(quiz: Quiz) -> list[str]:
    _sem_respostas(quiz)
    quantidade = len(questoes_do_quiz(quiz.id))
    ids = sortear(quiz.componente, quiz.descritores, quantidade, _feitas_pela_turma(quiz.turma_id),
                  ano=_ano_da_turma(quiz.turma_id))
    if len(ids) < MIN_QUESTOES:
        raise Recusa("Não há questões suficientes desses assuntos no banco.")
    with banco.transacao() as cur:
        cur.execute("delete from tutor.pratica_quiz_questoes where quiz_id = %s::uuid", (quiz.id,))
        for posicao, qid in enumerate(ids, start=1):
            cur.execute(
                "insert into tutor.pratica_quiz_questoes (quiz_id, posicao, questao_id) values (%s, %s, %s)",
                (quiz.id, posicao, qid),
            )
    return ids


def encerrar(quiz: Quiz) -> None:
    with banco.cursor() as cur:
        cur.execute("update tutor.pratica_quizzes set encerrado_em = now() where id = %s::uuid", (quiz.id,))


def reabrir(quiz: Quiz, fecha_em: datetime | None) -> None:
    agora = datetime.now(timezone.utc)
    prazo = fecha_em or quiz.fecha_em
    if prazo <= agora:
        raise Recusa("O prazo já passou: escolha um prazo novo para reabrir.")
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.pratica_quizzes set encerrado_em = null, fecha_em = %s where id = %s::uuid", (prazo, quiz.id)
        )


def mostrar_ranking(quiz: Quiz, para_alunos: bool) -> None:
    """Liga ou desliga o ranking para os alunos (spec 20261227-1532, D10), a qualquer momento."""
    with banco.cursor() as cur:
        cur.execute(
            "update tutor.pratica_quizzes set ranking_para_alunos = %s where id = %s::uuid", (bool(para_alunos), quiz.id)
        )


def apagar(quiz: Quiz) -> None:
    if tem_respostas(quiz.id):
        raise Recusa("Com respostas, o quiz não se apaga: encerre-o.", 409)
    with banco.cursor() as cur:
        cur.execute("update tutor.pratica_quizzes set removido_em = now() where id = %s::uuid", (quiz.id,))


# --- aluno --------------------------------------------------------------------------------------------------------


def ordem_do_aluno(quiz_id: str, estudante_id: str, ids: list[str], chave: bytes) -> list[str]:
    """Ordem embaralhada e estável por aluno (o colega do lado não vê a mesma questão ao mesmo tempo)."""
    def peso(qid: str) -> str:
        return hmac.new(chave, f"{quiz_id}:{estudante_id}:{qid}".encode(), hashlib.sha256).hexdigest()

    return sorted(ids, key=peso)


def respostas_do_aluno(quiz_id: str, estudante_id: str) -> dict[str, dict[str, Any]]:
    with banco.cursor() as cur:
        cur.execute(
            "select questao_id, alternativa, acertou from tutor.pratica_tentativas "
            "where quiz_id = %s::uuid and estudante_id = %s::uuid",
            (quiz_id, estudante_id),
        )
        return {r["questao_id"]: r for r in banco.linhas(cur)}


def para_o_aluno(turma_id: str, estudante_id: str) -> list[dict[str, Any]]:
    """Os quizzes que o aluno vê: abertos e os encerrados há até 30 dias, com o progresso e a nota."""
    limite = datetime.now(timezone.utc) - timedelta(days=JANELA_DO_ALUNO)
    with banco.cursor() as cur:
        cur.execute(
            "select q.id::text as id, q.turma_id::text as turma_id, q.nome, q.componente, q.descritores, q.abre_em, q.fecha_em, "
            "q.encerrado_em, q.modo_jogo, "
            "(select count(*) from tutor.pratica_quiz_questoes qq where qq.quiz_id = q.id) as questoes, "
            "(select coalesce(sum(coalesce(t.pontos, case when t.acertou then 100 else 0 end)), 0) "
            "  from tutor.pratica_tentativas t where t.quiz_id = q.id and t.estudante_id = %s::uuid) as pontos, "
            "(select count(*) from tutor.pratica_tentativas t where t.quiz_id = q.id and t.estudante_id = %s::uuid) "
            "  as respondidas, "
            "(select count(*) from tutor.pratica_tentativas t where t.quiz_id = q.id and t.estudante_id = %s::uuid "
            "  and t.acertou) as certas "
            "from tutor.pratica_quizzes q where q.turma_id = %s::uuid and q.removido_em is null and q.abre_em <= now() "
            "and coalesce(q.encerrado_em, q.fecha_em) >= %s order by q.fecha_em",
            (estudante_id, estudante_id, estudante_id, turma_id, limite),
        )
        linhas = banco.linhas(cur)
    saida = []
    for r in linhas:
        quiz = _de(r)
        terminou = r["respondidas"] >= r["questoes"]
        saida.append({
            **quiz.para_tela(),
            "questoes": r["questoes"],
            "respondidas": r["respondidas"],
            "certas": r["certas"] if terminou or quiz.estado() == "encerrado" else None,
            "terminou": terminou,
            "pontos": int(r["pontos"]) if quiz.modo_jogo else None,
        })
    return saida


# --- jogo (spec 20261227-1343, D3 e D4) -----------------------------------------------------------------------------

CACHE_PONTOS = 10.0  # segundos: a soma da turma serve todos os alunos do quiz
_pontos: dict[str, tuple[float, dict[str, int]]] = {}
_trava_pontos = threading.Lock()


def pontos_do_quiz(quiz_id: str, *, cache: bool = True) -> dict[str, int]:
    """estudante → pontos no quiz (só quem respondeu). Nulo (antes da DDL) vale 100 no acerto."""
    agora = time.monotonic()
    if cache:
        with _trava_pontos:
            guardado = _pontos.get(quiz_id)
            if guardado and agora - guardado[0] < CACHE_PONTOS:
                return guardado[1]
    with banco.cursor() as cur:
        cur.execute(
            "select estudante_id::text, sum(coalesce(pontos, case when acertou then 100 else 0 end)) "
            "from tutor.pratica_tentativas where quiz_id = %s::uuid group by 1",
            (quiz_id,),
        )
        soma = {r[0]: int(r[1]) for r in cur.fetchall()}
    with _trava_pontos:
        _pontos[quiz_id] = (agora, soma)
    return soma


def esquecer_pontos() -> None:
    with _trava_pontos:
        _pontos.clear()


def respostas_em_ordem(quiz_id: str, estudante_id: str) -> list[dict[str, Any]]:
    with banco.cursor() as cur:
        cur.execute(
            "select acertou, pontos, dificil from tutor.pratica_tentativas "
            "where quiz_id = %s::uuid and estudante_id = %s::uuid order by criado_em, id",
            (quiz_id, estudante_id),
        )
        return banco.linhas(cur)


def posicao(quiz_id: str, estudante_id: str, respostas: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """A posição do aluno (D3). Os próprios pontos vêm sempre frescos (o intervalo aparece logo depois da resposta);
    os da turma, do cache de 10 s. Só números: nenhum id de colega sai daqui."""
    respostas = respostas_em_ordem(quiz_id, estudante_id) if respostas is None else respostas
    meus = jogo.total(respostas)
    turma = pontos_do_quiz(quiz_id)
    outros = [p for e, p in turma.items() if e != estudante_id]
    numeros = outros + ([meus] if respostas else [])
    return jogo.posicao(meus, [bool(r["acertou"]) for r in respostas], numeros)


def jogo_do_aluno(quiz_id: str, estudante_id: str, total_de_questoes: int) -> dict[str, Any]:
    """O bloco ``jogo`` do resultado (D4)."""
    respostas = respostas_em_ordem(quiz_id, estudante_id)
    pos = posicao(quiz_id, estudante_id, respostas)
    return {
        "pontos": pos["pontos"],
        "maior_sequencia": pos["maior_sequencia"],
        "conquistas": jogo.conquistas(respostas, total_de_questoes),
        "posicao": pos,
    }

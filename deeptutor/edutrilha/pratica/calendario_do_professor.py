"""As atividades da prática no calendário do professor (specs/20261227-1608-pratica-em-abas-e-calendario, D3).

Adaptador único do calendário do DeepTutor (``CalendarStore`` por import; nenhum arquivo do upstream muda):

- ``get_calendar_store()`` abre o calendário da conta do pedido. As rotas do professor rodam em ``asyncio.to_thread``,
  que copia o contexto, e a conta continua a do professor;
- tudo fica num calendário próprio, "Prática no Tutor";
- o mapa (conta, chave, dia → id do evento) vai em ``tutor.pratica_eventos`` (``pratica_ddl.sql``, spec 20261227-0037);
- evento apagado pelo professor não volta: a linha do mapa fica marcada com ``apagado:``;
- qualquer erro aqui só vai para o log, sem conteúdo, e nunca impede o quiz nem a liberação (R3.6);
- nenhum nome ou código de aluno.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import logging
from typing import Any
from zoneinfo import ZoneInfo

from deeptutor.edutrilha.pratica import banco

logger = logging.getLogger(__name__)

NOME_DO_CALENDARIO = "Prática no Tutor"
COR = "#2563eb"
FUSO = "America/Maceio"
CHAVE_DO_CALENDARIO = "calendario"
DIA_DO_CALENDARIO = date(2000, 1, 1)
APAGADO = "apagado:"
NOMES = {"MT": "Matemática", "LP": "Língua Portuguesa"}


# --- o mapa em tutor.pratica_eventos ---------------------------------------------------------------------------------


def ler(conta: str, chave: str, dia: date) -> str | None:
    with banco.cursor() as cur:
        cur.execute(
            "select evento_id from tutor.pratica_eventos where conta = %s and chave = %s and dia = %s",
            (conta, chave, dia),
        )
        achados = banco.linhas(cur)
    return achados[0]["evento_id"] if achados else None


def ler_sem_dia(conta: str, chave: str) -> tuple[date, str] | None:
    """A linha de uma chave que não depende do dia (o quiz): a mais recente."""
    with banco.cursor() as cur:
        cur.execute(
            "select dia, evento_id from tutor.pratica_eventos where conta = %s and chave = %s "
            "order by atualizado_em desc limit 1",
            (conta, chave),
        )
        achados = banco.linhas(cur)
    return (achados[0]["dia"], achados[0]["evento_id"]) if achados else None


def gravar(conta: str, chave: str, dia: date, evento_id: str) -> None:
    with banco.cursor() as cur:
        cur.execute(
            "insert into tutor.pratica_eventos (conta, chave, dia, evento_id) values (%s, %s, %s, %s) "
            "on conflict (conta, chave, dia) do update set evento_id = excluded.evento_id, atualizado_em = now()",
            (conta, chave, dia, evento_id),
        )


def apagar_do_mapa(conta: str, chave: str) -> None:
    with banco.cursor() as cur:
        cur.execute("delete from tutor.pratica_eventos where conta = %s and chave = %s", (conta, chave))


# --- o calendário do DeepTutor ---------------------------------------------------------------------------------------


def _store():
    from deeptutor.services.calendar.store import get_calendar_store

    return get_calendar_store()


def _calendario(conta: str):
    """O calendário da conta e o id do "Prática no Tutor"; cria de novo se o professor o apagou. Lê o mapa ANTES de
    abrir o calendário: sem banco, nada é tocado."""
    from deeptutor.services.calendar.models import CreateCalendar

    guardado = ler(conta, CHAVE_DO_CALENDARIO, DIA_DO_CALENDARIO)
    store = _store()
    if guardado and any(c.id == guardado for c in store.calendars()["calendars"]):
        return store, guardado
    novo = store.create_calendar(CreateCalendar(name=NOME_DO_CALENDARIO, color=COR))["calendar"].id
    gravar(conta, CHAVE_DO_CALENDARIO, DIA_DO_CALENDARIO, novo)
    return store, novo


def _instante(momento: datetime) -> str:
    return momento.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def hoje() -> date:
    return datetime.now(ZoneInfo(FUSO)).date()


def _fim_do_quiz(quiz) -> datetime:
    fim = quiz.encerrado_em or quiz.fecha_em
    return fim if fim > quiz.abre_em else quiz.abre_em + timedelta(minutes=1)


def _seguro(nome: str):
    """Engole qualquer erro: o calendário nunca derruba a rota (R3.6). O log não leva conteúdo."""

    def decorar(funcao):
        def rodar(*args, **kwargs):
            try:
                return funcao(*args, **kwargs)
            except Exception as exc:  # noqa: BLE001
                logger.warning("calendario: %s falhou (%s)", nome, type(exc).__name__)
                return None

        return rodar

    return decorar


@_seguro("quiz_criado")
def quiz_criado(conta: str, quiz, turma_nome: str, n_questoes: int) -> str | None:
    """Evento com hora, da abertura até o prazo (R3.2)."""
    from deeptutor.services.calendar.models import EventInput

    store, calendario = _calendario(conta)
    notas = "\n".join([
        f"{NOMES.get(quiz.componente, quiz.componente)} · {n_questoes} questões",
        f"Prazo: {quiz.fecha_em.astimezone(ZoneInfo(FUSO)).strftime('%d/%m %H:%M')}",
        f"/turma/{quiz.turma_id}/quiz/{quiz.id}",
    ])
    evento = store.create(EventInput(
        calendar_id=calendario,
        title=f"Quiz: {quiz.nome} · {turma_nome}"[:200],
        notes=notas,
        start=_instante(quiz.abre_em),
        end=_instante(_fim_do_quiz(quiz)),
        tzid=FUSO,
        reminders=[],
    ))["event"]
    gravar(conta, f"quiz:{quiz.id}", quiz.abre_em.astimezone(ZoneInfo(FUSO)).date(), evento.id)
    return evento.id


@_seguro("quiz_mudou")
def quiz_mudou(conta: str, quiz) -> None:
    """Encerrar encurta, reabrir estende (R3.3). Evento apagado pelo professor fica apagado."""
    from deeptutor.services.calendar.models import EventPatch, EventPatchRequest

    linha = ler_sem_dia(conta, f"quiz:{quiz.id}")
    if linha is None or linha[1].startswith(APAGADO):
        return
    dia, evento_id = linha
    try:
        _store().update(evento_id, EventPatchRequest(changes=EventPatch(end=_instante(_fim_do_quiz(quiz)))))
    except KeyError:
        gravar(conta, f"quiz:{quiz.id}", dia, APAGADO + evento_id)


@_seguro("quiz_apagado")
def quiz_apagado(conta: str, quiz_id: str) -> None:
    linha = ler_sem_dia(conta, f"quiz:{quiz_id}")
    if linha is not None and not linha[1].startswith(APAGADO):
        try:
            _store().delete(linha[1])
        except KeyError:
            pass  # o professor já tinha apagado
    apagar_do_mapa(conta, f"quiz:{quiz_id}")


def texto_da_liberacao(componente: str, descritores: list[str] | None, por_estacao: bool = False) -> str:
    nome = NOMES.get(componente, componente)
    if por_estacao:
        return f"{nome}: por estação"
    return f"{nome}: {', '.join(descritores)}" if descritores else f"{nome}: todos os assuntos"


@_seguro("liberado")
def liberado(conta: str, turma_id: str, turma_nome: str, texto: str, dia: date | None = None) -> str | None:
    """Um evento de dia inteiro por turma e dia; as liberações seguintes juntam uma linha às notas (R3.4)."""
    from deeptutor.services.calendar.models import EventInput, EventPatch, EventPatchRequest

    dia = dia or hoje()
    chave = f"liberacao:{turma_id}"
    guardado = ler(conta, chave, dia)
    if guardado and guardado.startswith(APAGADO):
        return None
    if guardado:
        store = _store()
        try:
            atual = _evento(store, conta, guardado)
        except KeyError:
            gravar(conta, chave, dia, APAGADO + guardado)
            return None
        linhas = [linha for linha in (atual.get("notes") or "").split("\n") if linha]
        if texto not in linhas:
            store.update(guardado, EventPatchRequest(changes=EventPatch(notes="\n".join([*linhas, texto])[:5000])))
        return guardado
    store, calendario = _calendario(conta)
    evento = store.create(EventInput(
        calendar_id=calendario,
        title=f"Prática liberada · {turma_nome}"[:200],
        notes=texto,
        all_day=True,
        start=dia.isoformat(),
        end=(dia + timedelta(days=1)).isoformat(),
        tzid=FUSO,
        reminders=[],
    ))["event"]
    gravar(conta, chave, dia, evento.id)
    return evento.id


def _evento(store, conta: str, evento_id: str) -> dict[str, Any]:
    """O evento guardado (``KeyError`` se o professor o apagou). Lê pela exportação pública do store, pelo id do
    calendário, que inclui o calendário escondido."""
    calendario = ler(conta, CHAVE_DO_CALENDARIO, DIA_DO_CALENDARIO)
    if not calendario:
        raise KeyError(evento_id)
    for evento in store.export(calendar_id=calendario)[1]:
        if evento.id == evento_id:
            return evento.model_dump()
    raise KeyError(evento_id)

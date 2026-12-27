"""Atividades da prática no calendário do professor (specs/20261227-1608-pratica-em-abas-e-calendario, D3).

O ``CalendarStore`` do DeepTutor é o de verdade, num diretório temporário: estes testes quebram se a API dele mudar
num sync (contrato). O mapa ``tutor.pratica_eventos`` é falso, em memória.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from deeptutor.edutrilha.pratica import calendario_do_professor as cal
from deeptutor.edutrilha.pratica import quizzes
from deeptutor.services.calendar.store import CalendarStore

CONTA = "conta-prof"
TURMA = "bbbbbbbb-0000-4000-8000-000000000001"
ABRE = datetime(2026, 12, 28, 13, 0, tzinfo=timezone.utc)


@pytest.fixture
def ambiente(tmp_path, monkeypatch):
    store = CalendarStore(tmp_path / "calendar.sqlite")
    mapa: dict[tuple[str, str, date], str] = {}
    ordem: list[tuple[str, str, date]] = []

    def gravar(conta, chave, dia, evento_id):
        mapa[(conta, chave, dia)] = evento_id
        ordem.append((conta, chave, dia))

    def ler_sem_dia(conta, chave):
        for k in reversed(ordem):
            if k[0] == conta and k[1] == chave and k in mapa:
                return k[2], mapa[k]
        return None

    monkeypatch.setattr(cal, "_store", lambda: store)
    monkeypatch.setattr(cal, "ler", lambda conta, chave, dia: mapa.get((conta, chave, dia)))
    monkeypatch.setattr(cal, "ler_sem_dia", ler_sem_dia)
    monkeypatch.setattr(cal, "gravar", gravar)
    monkeypatch.setattr(cal, "apagar_do_mapa",
                        lambda conta, chave: [mapa.pop(k) for k in list(mapa) if k[:2] == (conta, chave)])
    return store, mapa


def _eventos(store):
    return store.export(calendar_id=next(c.id for c in store.calendars()["calendars"]
                                         if c.name == cal.NOME_DO_CALENDARIO))[1]


def _quiz(**kw):
    base = dict(id="qz1", turma_id=TURMA, nome="Frações", componente="MT", descritores=["D28"], abre_em=ABRE,
                fecha_em=ABRE + timedelta(days=1), encerrado_em=None, modo_jogo=True)
    base.update(kw)
    return quizzes.Quiz(**base)


def test_quiz_criado_vira_evento_da_abertura_ao_prazo(ambiente):
    store, mapa = ambiente
    evento_id = cal.quiz_criado(CONTA, _quiz(), "9º A", 10)
    assert evento_id
    (evento,) = _eventos(store)
    assert evento.title == "Quiz: Frações · 9º A" and not evento.all_day
    assert (evento.start, evento.end) == ("2026-12-28T13:00:00Z", "2026-12-29T13:00:00Z")
    assert "Matemática · 10 questões" in evento.notes and f"/turma/{TURMA}/quiz/qz1" in evento.notes
    assert evento.reminders == []
    calendario = next(c for c in store.calendars()["calendars"] if c.name == "Prática no Tutor")
    assert calendario.color == "#2563eb"
    assert mapa[(CONTA, "quiz:qz1", date(2026, 12, 28))] == evento_id


def test_encerrar_encurta_reabrir_estende_apagar_remove(ambiente):
    store, mapa = ambiente
    cal.quiz_criado(CONTA, _quiz(), "9º A", 10)
    cal.quiz_mudou(CONTA, _quiz(encerrado_em=ABRE + timedelta(hours=2)))
    assert _eventos(store)[0].end == "2026-12-28T15:00:00Z"
    cal.quiz_mudou(CONTA, _quiz(fecha_em=ABRE + timedelta(days=7)))
    assert _eventos(store)[0].end == "2027-01-04T13:00:00Z"
    cal.quiz_mudou(CONTA, _quiz(encerrado_em=ABRE - timedelta(hours=1)))  # encerrado antes de abrir
    assert _eventos(store)[0].end == "2026-12-28T13:01:00Z"
    cal.quiz_apagado(CONTA, "qz1")
    assert _eventos(store) == [] and not any(k[1] == "quiz:qz1" for k in mapa)


def test_evento_apagado_pelo_professor_nao_volta(ambiente):
    store, mapa = ambiente
    evento_id = cal.quiz_criado(CONTA, _quiz(), "9º A", 10)
    store.delete(evento_id)
    cal.quiz_mudou(CONTA, _quiz(fecha_em=ABRE + timedelta(days=7)))
    assert _eventos(store) == []
    assert mapa[(CONTA, "quiz:qz1", date(2026, 12, 28))] == f"apagado:{evento_id}"
    cal.quiz_mudou(CONTA, _quiz(fecha_em=ABRE + timedelta(days=8)))
    assert _eventos(store) == []

    dia = date(2026, 12, 28)
    lib = cal.liberado(CONTA, TURMA, "9º A", "Matemática: D28", dia)
    store.delete(lib)
    assert cal.liberado(CONTA, TURMA, "9º A", "Matemática: D30", dia) is None
    assert cal.liberado(CONTA, TURMA, "9º A", "Matemática: D31", dia) is None
    assert _eventos(store) == []


def test_liberacoes_do_dia_viram_um_evento(ambiente):
    store, _ = ambiente
    dia = date(2026, 12, 28)
    a = cal.liberado(CONTA, TURMA, "9º A", cal.texto_da_liberacao("MT", ["D28", "D30"]), dia)
    b = cal.liberado(CONTA, TURMA, "9º A", cal.texto_da_liberacao("LP", None), dia)
    c = cal.liberado(CONTA, TURMA, "9º A", cal.texto_da_liberacao("MT", ["D28", "D30"]), dia)  # repetida
    assert a == b == c
    (evento,) = _eventos(store)
    assert evento.all_day and (evento.start, evento.end) == ("2026-12-28", "2026-12-29")
    assert evento.title == "Prática liberada · 9º A"
    assert evento.notes == "Matemática: D28, D30\nLíngua Portuguesa: todos os assuntos"
    cal.liberado(CONTA, TURMA, "9º A", "Matemática: D6", date(2026, 12, 29))
    assert len(_eventos(store)) == 2  # outro dia, outro evento


def test_calendario_apagado_e_criado_de_novo(ambiente):
    store, _ = ambiente
    cal.quiz_criado(CONTA, _quiz(), "9º A", 10)
    antigo = next(c.id for c in store.calendars()["calendars"] if c.name == "Prática no Tutor")
    store.delete_calendar(antigo)
    cal.quiz_criado(CONTA, _quiz(id="qz2"), "9º A", 5)
    novos = [c.id for c in store.calendars()["calendars"] if c.name == "Prática no Tutor"]
    assert novos and antigo not in novos and len(_eventos(store)) == 1


def test_calendario_escondido_continua_valendo(ambiente):
    from deeptutor.services.calendar.models import UpdateCalendar

    store, _ = ambiente
    dia = date(2026, 12, 28)
    cal.liberado(CONTA, TURMA, "9º A", "Matemática: D28", dia)
    calendario = next(c.id for c in store.calendars()["calendars"] if c.name == "Prática no Tutor")
    store.update_calendar(calendario, UpdateCalendar(visible=False))
    cal.liberado(CONTA, TURMA, "9º A", "Matemática: D30", dia)
    assert _eventos(store)[0].notes == "Matemática: D28\nMatemática: D30"


def test_erro_no_calendario_nao_sobe(monkeypatch, caplog):
    def quebra():
        raise OSError("sem disco")

    monkeypatch.setattr(cal, "_store", quebra)
    monkeypatch.setattr(cal, "ler", lambda *a: None)
    monkeypatch.setattr(cal, "gravar", lambda *a: None)
    assert cal.quiz_criado(CONTA, _quiz(), "9º A", 10) is None
    assert cal.liberado(CONTA, TURMA, "9º A", "Matemática: D28") is None
    assert "calendario: quiz_criado falhou (OSError)" in caplog.text
    assert "Frações" not in caplog.text and "9º A" not in caplog.text


def test_texto_da_liberacao():
    assert cal.texto_da_liberacao("MT", ["D28", "D30"]) == "Matemática: D28, D30"
    assert cal.texto_da_liberacao("LP", None) == "Língua Portuguesa: todos os assuntos"
    assert cal.texto_da_liberacao("MT", None, por_estacao=True) == "Matemática: por estação"


# --- nas rotas --------------------------------------------------------------------------------------------------


@pytest.fixture
def prof(tutor, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha.ficha.modelos import Ficha, Turma
    from deeptutor.edutrilha.pratica import repositorio
    from tests.multi_user.test_edutrilha_home_do_docente import _professor

    monkeypatch.setattr("deeptutor.edutrilha.papel.turmas_da_tela", lambda: Ficha("p", turmas=(Turma(TURMA, "9º A"),)))
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "9º A", "ano_escolar": "9º ano"})
    return _professor(tutor)


from tests.multi_user.test_edutrilha_login import tutor  # noqa: E402, F401


def test_rotas_chamam_o_calendario_e_sobrevivem_ao_erro(prof, monkeypatch):
    from deeptutor.edutrilha.pratica import questoes, repositorio
    from tests.multi_user.test_edutrilha_acompanhamento import _q

    questoes.BANCO.carregar([_q(1, "D28"), _q(2, "D30")])
    chamadas: list[tuple] = []
    real_liberado = cal.liberado
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [])
    monkeypatch.setattr(repositorio, "liberar", lambda tid, comp, d, por, **kw: f"id-{d}")
    monkeypatch.setattr(cal, "liberado", lambda *a, **k: chamadas.append(("liberado", a[1:])))
    url = f"/api/edutrilha/pratica/turmas/{TURMA}/liberacoes"
    assert prof.post(url, json={"componente": "MT", "descritores": ["D28", "D30"]}).status_code == 200
    assert prof.post(url, json={"componente": "MT"}).status_code == 200
    assert chamadas == [("liberado", (TURMA, "9º A", "Matemática: D28, D30")),
                        ("liberado", (TURMA, "9º A", "Matemática: todos os assuntos"))]

    # Nada novo liberado (já estavam): não vai ao calendário.
    chamadas.clear()
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [
        {"id": "l", "componente": "MT", "descritor": "D28", "por_estacao": False}])
    assert prof.post(url, json={"componente": "MT", "descritores": ["D28"]}).json()["liberados"] == []
    assert chamadas == []

    # O calendário de verdade, com o mapa quebrado: a resposta não muda.
    monkeypatch.setattr(cal, "liberado", real_liberado)
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [])

    def quebrado(*a):
        raise RuntimeError("fora")

    monkeypatch.setattr(cal, "ler", quebrado)
    assert prof.post(url, json={"componente": "MT", "descritores": ["D30"]}).status_code == 200


def test_quiz_criado_encerrado_e_apagado_pela_rota(prof, monkeypatch):
    chamadas: list[str] = []
    q = _quiz(abre_em=datetime.now(timezone.utc), fecha_em=datetime.now(timezone.utc) + timedelta(days=1))
    monkeypatch.setattr(quizzes, "criar", lambda *a, **k: q)
    monkeypatch.setattr(quizzes, "ler", lambda qid: q)
    monkeypatch.setattr(quizzes, "encerrar", lambda quiz: None)
    monkeypatch.setattr(quizzes, "reabrir", lambda quiz, fecha: None)
    monkeypatch.setattr(quizzes, "apagar", lambda quiz: None)
    monkeypatch.setattr(cal, "quiz_criado", lambda conta, quiz, nome, n: chamadas.append(f"criado {nome} {n}"))
    monkeypatch.setattr(cal, "quiz_mudou", lambda conta, quiz: chamadas.append("mudou"))
    monkeypatch.setattr(cal, "quiz_apagado", lambda conta, qid: chamadas.append(f"apagado {qid}"))
    fecha = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    r = prof.post(f"/api/edutrilha/pratica/turmas/{TURMA}/quizzes",
                  json={"nome": "Frações", "componente": "MT", "fecha_em": fecha, "quantidade": 8})
    assert r.status_code == 200, r.text
    assert prof.post("/api/edutrilha/pratica/quizzes/qz1/encerrar").status_code == 200
    assert prof.post("/api/edutrilha/pratica/quizzes/qz1/reabrir", json={}).status_code == 200
    assert prof.delete("/api/edutrilha/pratica/quizzes/qz1").status_code == 200
    assert chamadas == ["criado 9º A 8", "mudou", "mudou", "apagado qz1"]

"""Acompanhamento da prática: banco à vista, quiz do professor e quiz do aluno (specs/20261227-0954-acompanhamento-da-pratica).

Banco falso (monkeypatch); usa as fixtures da Prática do aluno. Nada aqui chama o modelo.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.pratica import banco_de_questoes, questoes, quizzes, repositorio, sessao
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_pratica import (  # noqa: F401
    ANA,
    BIA,
    OUTRA,
    Q_LP,
    Q_MT,
    TURMA,
    _chave,
    _entrar,
    api,
    escola,
)

AGORA = datetime.now(timezone.utc)


def _q(i: int, descritor: str, componente: str = "MT", origem: str = "EDUTRILHA", enunciado: str = "") -> Questao:
    return Questao(
        id=f"T-{componente}-{descritor}-{i}", origem=origem, componente=componente, ano_avaliado="9º ano",
        descritor_codigo=descritor, nivel=4, enunciado=enunciado or f"Questão {i} de {descritor}",
        alternativas=["1", "2", "3", "4"], gabarito="A", nota_pedagogica="Nível 4 da escala: algo.\n\nPorque sim.",
    )


# --- banco à vista ------------------------------------------------------------------------------------------------


def test_banco_filtra_conta_por_descritor_e_busca_sem_acento():
    questoes.BANCO.carregar([
        _q(1, "D28"), _q(2, "D28", origem="TUTOR_VARIANTE"), _q(3, "D6", enunciado="Qual é a área do triângulo?"),
        _q(4, "D15", componente="LP"),
    ])
    r = banco_de_questoes.listar(banco_de_questoes.Filtro(componente="MT"))
    assert r["total"] == 3 and {d["descritor"]: d["questoes"] for d in r["por_descritor"]} == {"D6": 1, "D28": 2}
    # O descritor filtra a lista, mas as contagens continuam as do filtro sem descritor (para escolher outro).
    r = banco_de_questoes.listar(banco_de_questoes.Filtro(componente="MT", descritor="D28"))
    assert r["total"] == 2 and len(r["por_descritor"]) == 2
    assert banco_de_questoes.listar(banco_de_questoes.Filtro(origem="TUTOR_VARIANTE"))["total"] == 1
    assert [q["id"] for q in banco_de_questoes.listar(banco_de_questoes.Filtro(busca="AREA triangulo"))["questoes"]] == [
        "T-MT-D6-3"]
    assert "gabarito" not in r["questoes"][0]  # a lista é resumo; o gabarito só na questão aberta
    assert banco_de_questoes.questao("T-MT-D6-3")["gabarito"] == "A"
    assert banco_de_questoes.questao("nao-existe") is None


def test_banco_pagina_de_trinta():
    questoes.BANCO.carregar([_q(i, "D28") for i in range(65)])
    assert len(banco_de_questoes.listar(banco_de_questoes.Filtro(pagina=1))["questoes"]) == 30
    assert len(banco_de_questoes.listar(banco_de_questoes.Filtro(pagina=3))["questoes"]) == 5


def test_cookie_do_aluno_nao_abre_o_banco(api, escola):  # noqa: F811
    _entrar(api)
    assert api.get("/api/edutrilha/pratica/questoes").status_code == 401
    assert api.get("/api/edutrilha/pratica/questoes/T-P-MT9-1").status_code == 401


def test_professor_sem_turma_recebe_403_e_aluno_de_fora_404(tutor, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha.ficha.modelos import Ficha, Turma
    from tests.multi_user.test_edutrilha_home_do_docente import _professor

    ficha = {"f": Ficha("p", turmas=())}
    monkeypatch.setattr("deeptutor.edutrilha.papel.turmas_da_tela", lambda: ficha["f"])
    prof = _professor(tutor)
    assert prof.get("/api/edutrilha/pratica/questoes").status_code == 403
    ficha["f"] = Ficha("p", turmas=(Turma(TURMA, "9º A"),))
    r = prof.get("/api/edutrilha/pratica/questoes?componente=MT")
    assert r.status_code == 200 and r.json()["turmas"] == [{"id": TURMA, "nome": "9º A"}]
    assert prof.get(f"/api/edutrilha/pratica/turmas/{OUTRA}/acompanhamento").status_code == 403
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "9º A", "ano_escolar": "9º ano"})
    monkeypatch.setattr(repositorio, "alunos_da_turma", lambda tid: [])
    assert prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}/alunos/ALUNO_XYZ").status_code == 404


# --- sorteio e ordem ----------------------------------------------------------------------------------------------


def test_sorteio_divide_os_assuntos_e_prefere_o_que_a_turma_nao_fez():
    questoes.BANCO.carregar([_q(i, d) for d in ("D28", "D6") for i in range(4)] + [_q(9, "D15", componente="LP")])
    feitas = {"T-MT-D28-0": 3, "T-MT-D28-1": 1, "T-MT-D6-0": 2}
    ids = quizzes.sortear("MT", ["D28", "D6"], 4, feitas, semente="x")
    assert len(ids) == len(set(ids)) == 4
    assert sum(i.startswith("T-MT-D28") for i in ids) == 2  # rodízio: metade de cada assunto
    assert not set(ids) & set(feitas)  # há não feitas suficientes: as feitas ficam de fora
    assert all(i.startswith("T-MT") for i in quizzes.sortear("MT", [], 30, {}))  # só o componente pedido
    assert "T-MT-D6-1" not in quizzes.sortear("MT", ["D6"], 4, {}, evitar={"T-MT-D6-1"})


def test_ordem_do_aluno_e_estavel_e_muda_de_um_aluno_para_outro():
    ids = [f"Q{i}" for i in range(12)]
    a = quizzes.ordem_do_aluno("quiz", ANA, ids, b"k" * 32)
    assert a == quizzes.ordem_do_aluno("quiz", ANA, list(reversed(ids)), b"k" * 32)
    assert sorted(a) == sorted(ids) and a != quizzes.ordem_do_aluno("quiz", BIA, ids, b"k" * 32)


def test_estado_do_quiz():
    q = quizzes.Quiz("q", TURMA, "Q", "MT", [], AGORA + timedelta(hours=1), AGORA + timedelta(days=1), None)
    assert q.estado() == "agendado"
    assert q.estado(AGORA + timedelta(hours=2)) == "aberto"
    assert q.estado(AGORA + timedelta(days=2)) == "encerrado"
    encerrado = quizzes.Quiz("q", TURMA, "Q", "MT", [], AGORA, AGORA + timedelta(days=1), AGORA)
    assert encerrado.estado() == "encerrado"


def test_questoes_nao_mudam_depois_da_primeira_resposta(monkeypatch):
    q = quizzes.Quiz("q", TURMA, "Q", "MT", [], AGORA, AGORA + timedelta(days=1), None)
    monkeypatch.setattr(quizzes, "tem_respostas", lambda qid: True)
    for fazer in (lambda: quizzes.trocar(q, 1), lambda: quizzes.sortear_de_novo(q), lambda: quizzes.apagar(q)):
        with pytest.raises(quizzes.Recusa) as erro:
            fazer()
        assert erro.value.status == 409


# --- quiz do aluno ------------------------------------------------------------------------------------------------


@pytest.fixture
def quiz(escola, monkeypatch):  # noqa: F811
    """Um quiz aberto da turma com as duas questões de MT do banco; respostas numa lista."""
    q2 = _q(2, "D28")
    questoes.BANCO.carregar([Q_MT, q2, Q_LP])
    estado = {"quiz": quizzes.Quiz("qz1", TURMA, "Quiz 1", "MT", ["D28"], AGORA - timedelta(hours=1),
                                   AGORA + timedelta(days=1), None),
              "respostas": {}}
    monkeypatch.setattr(quizzes, "ler", lambda qid: estado["quiz"] if qid == estado["quiz"].id else None)
    monkeypatch.setattr(quizzes, "questoes_do_quiz", lambda qid: [Q_MT.id, q2.id])
    monkeypatch.setattr(quizzes, "respostas_do_aluno", lambda qid, eid: {
        k[1]: v for k, v in estado["respostas"].items() if k[0] == eid})

    def gravar(eid, tid, qid, comp, desc, alt, acertou, faixa=None, *, quiz_id=None):
        assert quiz_id == "qz1"
        if (eid, qid) in estado["respostas"]:
            raise repositorio.JaRespondida()
        estado["respostas"][(eid, qid)] = {"questao_id": qid, "alternativa": alt, "acertou": acertou}
        return True

    monkeypatch.setattr(repositorio, "gravar_tentativa", gravar)
    return estado


def test_quiz_do_aluno_do_comeco_ao_resultado(api, quiz):
    _entrar(api)
    r = api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()
    assert r["numero"] == 1 and r["total"] == 2
    assert "gabarito" not in r["questao"] and Q_MT.id not in str(r["questao"])  # nem gabarito nem id
    # Antes de responder, o resultado não traz o gabarito.
    antes = api.get("/api/edutrilha/aluno/quizzes/qz1/resultado").json()
    assert antes["respondidas"] == 0 and all(x["gabarito"] is None for x in antes["questoes"])
    chave = r["questao"]["questao"]
    resp = api.post("/api/edutrilha/aluno/quizzes/qz1/responder", json={"questao": chave, "alternativa": "a"})
    assert resp.status_code == 200 and "gabarito" in resp.json()
    de_novo = api.post("/api/edutrilha/aluno/quizzes/qz1/responder", json={"questao": chave, "alternativa": "B"})
    assert de_novo.status_code == 409
    r2 = api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()
    assert r2["numero"] == 2 and r2["questao"]["questao"] != chave
    api.post("/api/edutrilha/aluno/quizzes/qz1/responder", json={"questao": r2["questao"]["questao"], "alternativa": "A"})
    fim = api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()
    assert fim["terminou"] is True and fim["questao"] is None
    res = api.get("/api/edutrilha/aluno/quizzes/qz1/resultado").json()
    assert res["respondidas"] == 2 and res["total"] == 2 and all(x["gabarito"] for x in res["questoes"])


def test_questao_de_fora_do_quiz_e_404(api, quiz):
    _entrar(api)
    livre = api.get("/api/edutrilha/aluno/proxima?componente=MT").json()["questao"]
    questoes.BANCO.carregar([Q_MT, _q(2, "D28"), Q_LP])
    lp = next(i for i in questoes.BANCO.todos() if i.questao.id == Q_LP.id)
    from deeptutor.edutrilha.pratica.questoes import publica

    r = api.post("/api/edutrilha/aluno/quizzes/qz1/responder", json={"questao": publica(lp)["questao"], "alternativa": "A"})
    assert r.status_code == 404
    assert livre is not None


def test_quiz_encerrado_nao_aceita_resposta(api, quiz):
    _entrar(api)
    chave = api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()["questao"]["questao"]
    q = quiz["quiz"]
    quiz["quiz"] = quizzes.Quiz(q.id, q.turma_id, q.nome, q.componente, q.descritores, q.abre_em, q.fecha_em, AGORA)
    r = api.post("/api/edutrilha/aluno/quizzes/qz1/responder", json={"questao": chave, "alternativa": "A"})
    assert r.status_code == 409 and "encerrado" in r.json()["detail"]
    assert api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()["encerrado"] is True


def test_quiz_de_outra_turma_ou_agendado_e_404(api, quiz):
    _entrar(api)
    q = quiz["quiz"]
    quiz["quiz"] = quizzes.Quiz(q.id, OUTRA, q.nome, q.componente, q.descritores, q.abre_em, q.fecha_em, None)
    assert api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").status_code == 404
    quiz["quiz"] = quizzes.Quiz(q.id, TURMA, q.nome, q.componente, q.descritores, AGORA + timedelta(hours=2),
                                q.fecha_em, None)
    assert api.get("/api/edutrilha/aluno/quizzes/qz1/resultado").status_code == 404
    assert api.get("/api/edutrilha/aluno/quizzes/nao-existe/proxima").status_code == 404


def test_quiz_sem_sessao_e_401(api, quiz):
    assert api.get("/api/edutrilha/aluno/quizzes").status_code == 401
    assert sessao.COOKIE not in api.cookies

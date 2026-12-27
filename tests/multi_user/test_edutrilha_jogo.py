"""Quiz gamificado (specs/20261227-1343-quiz-gamificado): pontos, difícil, posição, conquistas e rotas.

Funções puras de ``jogo`` testadas direto; rotas com banco falso (as fixtures da Prática). Nada aqui chama o modelo.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import re

import pytest

from deeptutor.edutrilha.pratica import jogo, questoes, quizzes, repositorio
from tests.multi_user.test_edutrilha_acompanhamento import _q
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_pratica import (  # noqa: F401
    ANA,
    BIA,
    Q_LP,
    Q_MT,
    TURMA,
    _chave,
    _entrar,
    api,
    escola,
)

AGORA = datetime.now(timezone.utc)
COLEGAS = ["cccccccc-0000-4000-8000-00000000000%d" % i for i in range(1, 4)]


# --- funções puras ------------------------------------------------------------------------------------------------


def test_sequencia_e_pontos_com_teto():
    assert jogo.sequencia([], True) == 1
    assert jogo.sequencia([True, False, True, True], True) == 3
    assert jogo.sequencia([True, True], False) == 0
    assert jogo.pontos(True, 1, False) == 100
    assert jogo.pontos(True, 3, False) == 140
    assert jogo.pontos(True, 20, False) == 200  # teto de +100
    assert jogo.pontos(True, 2, True) == 170
    assert jogo.pontos(False, 0, True) == 0  # erro não tira nem ganha


def test_dificil_pela_turma_e_pelo_historico():
    assert jogo.e_dificil((1, 5)) == {"acerto": 20, "fonte": "turma"}
    assert jogo.e_dificil((2, 5)) is None  # 40% não é abaixo de 40%
    assert jogo.e_dificil((0, 4)) is None  # poucas respostas da turma e sem histórico
    assert jogo.e_dificil((0, 4), (5, 20)) == {"acerto": 25, "fonte": "historico"}
    assert jogo.e_dificil((0, 4), (5, 19)) is None  # histórico curto
    assert jogo.e_dificil((4, 5), (0, 100)) is None  # com turma suficiente, só ela decide


def test_faixa_e_falta_para_subir():
    turma = [0, 100, 200, 300, 400, 500, 600, 700, 800, 900]
    assert jogo.faixa(900, turma) == 10
    assert jogo.faixa(800, turma) == 25
    assert jogo.faixa(500, turma) == 50
    assert jogo.faixa(100, turma) is None
    assert jogo.faixa(100, [100]) is None  # sozinho não tem faixa
    assert jogo.falta_para_subir(900, turma) == 0
    assert jogo.falta_para_subir(500, turma) == 2  # passar 600 pede 101 pontos
    assert jogo.falta_para_subir(500, [500, 540]) == 1


def test_conquistas():
    def r(*acertos, dificil=()):
        return [{"acertou": a, "dificil": i in dificil} for i, a in enumerate(acertos)]

    assert jogo.conquistas(r(True, True, True, True, True), 5) == [
        "terminou", "sequencia_3", "sequencia_5", "sem_erro"]
    assert jogo.conquistas(r(False, False, True, True, True), 6) == ["sequencia_3", "virada"]
    assert jogo.conquistas(r(True, False, dificil=(0,)), 2) == ["terminou", "dificil"]
    assert jogo.conquistas(r(False, True, dificil=(0,)), 2) == ["terminou"]  # difícil errada não conta
    assert jogo.conquistas([], 5) == []


def test_posicao_so_com_numeros():
    p = jogo.posicao(300, [True, False, True], [100, 300, 500])
    assert p == {"pontos": 300, "sequencia": 1, "maior_sequencia": 1, "jogaram": 3, "faixa": None, "acima_de": 1,
                 "falta_para_subir": 3, "turma": [100, 300, 500]}


def test_total_trata_resposta_sem_pontos():
    assert jogo.total([{"acertou": True, "pontos": None}, {"acertou": False, "pontos": None}, {"acertou": True,
                                                                                               "pontos": 170}]) == 270


# --- rotas --------------------------------------------------------------------------------------------------------


@pytest.fixture
def partida(escola, monkeypatch):  # noqa: F811
    """Quiz com modo jogo, 3 questões de MT; respostas em memória, pontos calculados pelo ``jogo`` de verdade."""
    q2, q3 = _q(2, "D28"), _q(3, "D28")
    questoes.BANCO.carregar([Q_MT, q2, q3, Q_LP])
    ids = [Q_MT.id, q2.id, q3.id]
    estado = {"quiz": quizzes.Quiz("qz1", TURMA, "Quiz", "MT", ["D28"], AGORA - timedelta(hours=1),
                                   AGORA + timedelta(days=1), None, True),
              "respostas": []}
    # Três colegas já jogaram (pontos 100, 300 e 500), e todos erraram a questão Q_MT: ela é difícil.
    for colega, pts in zip(COLEGAS, (100, 300, 500)):
        estado["respostas"].append({"eid": colega, "qid": "outra", "acertou": True, "pontos": pts, "dificil": False})
    for colega in COLEGAS + ["dddddddd-0000-4000-8000-000000000009", "dddddddd-0000-4000-8000-000000000008"]:
        estado["respostas"].append({"eid": colega, "qid": Q_MT.id, "acertou": False, "pontos": 0, "dificil": False})
    quizzes.esquecer_pontos()
    monkeypatch.setattr(quizzes, "ler", lambda qid: estado["quiz"] if qid == "qz1" else None)
    monkeypatch.setattr(quizzes, "questoes_do_quiz", lambda qid: ids)

    def minhas(eid):
        return [r for r in estado["respostas"] if r["eid"] == eid]

    monkeypatch.setattr(quizzes, "respostas_do_aluno", lambda qid, eid: {
        r["qid"]: {"questao_id": r["qid"], "alternativa": "A", "acertou": r["acertou"]} for r in minhas(eid)})
    monkeypatch.setattr(quizzes, "respostas_em_ordem", lambda qid, eid: minhas(eid))

    def soma(qid, cache=True):
        out: dict[str, int] = {}
        for r in estado["respostas"]:
            out[r["eid"]] = out.get(r["eid"], 0) + r["pontos"]
        return out

    monkeypatch.setattr(quizzes, "pontos_do_quiz", soma)

    def gravar(eid, tid, qid, comp, desc, alt, acertou, faixa=None, *, quiz_id=None, jogo=False):
        from deeptutor.edutrilha.pratica import jogo as j

        if any(r["eid"] == eid and r["qid"] == qid for r in estado["respostas"]):
            raise repositorio.JaRespondida()
        outros = [r for r in estado["respostas"] if r["qid"] == qid and r["eid"] != eid]
        dificil = j.e_dificil((sum(r["acertou"] for r in outros), len(outros)))
        anteriores = minhas(eid)
        seq = j.sequencia([r["acertou"] for r in anteriores], acertou)
        ganhou = j.pontos(acertou, seq, dificil is not None)
        estado["respostas"].append({"eid": eid, "qid": qid, "acertou": acertou, "pontos": ganhou,
                                    "dificil": dificil is not None})
        if not jogo:
            return True
        return j.Lance(True, ganhou, seq, j.total(anteriores) + ganhou, dificil)

    monkeypatch.setattr(repositorio, "gravar_tentativa", gravar)
    return estado


def _responder(api, certa=True):
    r = api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()
    chave = r["questao"]["questao"]
    item = questoes.BANCO.pela_chave(chave)
    letra = item.questao.gabarito if certa else next(x for x in "ABCD" if x != item.questao.gabarito)
    resp = api.post("/api/edutrilha/aluno/quizzes/qz1/responder", json={"questao": chave, "alternativa": letra})
    assert resp.status_code == 200, resp.text
    return item.questao.id, resp.json()


def test_partida_inteira_com_pontos_posicao_e_conquistas(api, partida):
    _entrar(api)
    assert api.get("/api/edutrilha/aluno/quizzes/qz1/proxima").json()["quiz"]["modo_jogo"] is True
    lances = []
    for _ in range(3):
        qid, corpo = _responder(api)
        lances.append((qid, corpo["jogo"]))
    pontos = {qid: j["ganhou"] for qid, j in lances}
    assert pontos[Q_MT.id] >= 150 and lances[-1][1]["sequencia"] == 3
    dificil = next(j for qid, j in lances if qid == Q_MT.id)["dificil"]
    assert dificil == {"acerto": 0, "fonte": "turma"}
    total = lances[-1][1]["total"]
    assert total == sum(pontos.values()) == 100 + 120 + 140 + 50

    pos = api.get("/api/edutrilha/aluno/quizzes/qz1/posicao").json()
    # 2º de 6 (um colega tem 500): fatia dos 50%, falta 1 acerto para passar.
    assert pos["pontos"] == total and pos["faixa"] == 50 and pos["falta_para_subir"] == 1 and pos["acima_de"] == 4
    assert pos["jogaram"] == 6 and len(pos["turma"]) == 6

    res = api.get("/api/edutrilha/aluno/quizzes/qz1/resultado").json()
    assert res["jogo"]["conquistas"] == ["terminou", "sequencia_3", "dificil", "sem_erro"]
    assert res["jogo"]["pontos"] == total


def test_posicao_com_dois_jogadores_mostra_a_lista(api, partida):
    partida["respostas"] = [{"eid": COLEGAS[0], "qid": "outra", "acertou": True, "pontos": 100, "dificil": False}]
    _entrar(api)
    _responder(api, certa=False)
    pos = api.get("/api/edutrilha/aluno/quizzes/qz1/posicao").json()
    assert pos["turma"] == [0, 100] and pos["falta_para_subir"] == 2


def test_sem_modo_jogo_fica_como_antes(api, partida):
    q = partida["quiz"]
    partida["quiz"] = quizzes.Quiz(q.id, q.turma_id, q.nome, q.componente, q.descritores, q.abre_em, q.fecha_em, None)
    _entrar(api)
    _, corpo = _responder(api)
    assert "jogo" not in corpo
    assert api.get("/api/edutrilha/aluno/quizzes/qz1/posicao").status_code == 404
    assert "jogo" not in api.get("/api/edutrilha/aluno/quizzes/qz1/resultado").json()


UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def test_nenhuma_resposta_do_aluno_traz_colega(api, partida):
    _entrar(api)
    textos = [str(_responder(api)[1])]
    for rota in ("posicao", "resultado", "proxima"):
        textos.append(api.get(f"/api/edutrilha/aluno/quizzes/qz1/{rota}").text)
    textos.append(api.get("/api/edutrilha/aluno/quizzes").text)
    tudo = " ".join(textos)
    assert "Bia" not in tudo and "ALUNO_" not in tudo
    assert not UUID.findall(tudo)  # nem o id do próprio aluno, nem de colega


# --- professor ----------------------------------------------------------------------------------------------------


def test_podio_e_visao_com_pontos_so_do_professor(tutor, escola, monkeypatch):  # noqa: F811
    from fastapi.testclient import TestClient

    from deeptutor.edutrilha.ficha.modelos import Ficha, Turma
    from deeptutor.edutrilha.pratica import painel
    from tests.multi_user.test_edutrilha_home_do_docente import _professor
    from tests.multi_user.test_edutrilha_pratica import OUTRA

    questoes.BANCO.carregar([Q_MT, _q(2, "D28"), Q_LP])
    quiz = {"q": quizzes.Quiz("qz1", TURMA, "Quiz", "MT", [], AGORA, AGORA + timedelta(days=1), None, True)}
    monkeypatch.setattr("deeptutor.edutrilha.papel.turmas_da_tela", lambda: Ficha("p", turmas=(Turma(TURMA, "9º A"),)))
    monkeypatch.setattr(quizzes, "ler", lambda qid: quiz["q"])
    monkeypatch.setattr(quizzes, "questoes_do_quiz", lambda qid: [Q_MT.id, "T-MT-D28-2"])
    monkeypatch.setattr(painel, "respostas_do_quiz", lambda qid: [
        {"estudante_id": ANA, "questao_id": Q_MT.id, "alternativa": "B", "acertou": True, "pontos": 150, "dificil": True},
        {"estudante_id": BIA, "questao_id": Q_MT.id, "alternativa": "A", "acertou": False, "pontos": 0, "dificil": False},
        {"estudante_id": BIA, "questao_id": "T-MT-D28-2", "alternativa": "A", "acertou": True, "pontos": 100,
         "dificil": False},
    ])
    prof = _professor(tutor)
    visao = prof.get("/api/edutrilha/pratica/quizzes/qz1").json()
    assert [(a["nome"], a["pontos"]) for a in visao["alunos"]] == [("Ana", 150), ("Bia", 100)]
    assert visao["alunos"][0]["conquistas"] == ["dificil"]
    podio = prof.get("/api/edutrilha/pratica/quizzes/qz1/podio").json()
    assert [(p["lugar"], p["nome"]) for p in podio["podio"]] == [(1, "Ana"), (2, "Bia")] and podio["jogaram"] == 2

    aluno = TestClient(prof.app)
    _entrar(aluno)
    assert aluno.get("/api/edutrilha/pratica/quizzes/qz1/podio").status_code == 401
    quiz["q"] = quizzes.Quiz("qz1", OUTRA, "Quiz", "MT", [], AGORA, AGORA + timedelta(days=1), None, True)
    assert prof.get("/api/edutrilha/pratica/quizzes/qz1/podio").status_code == 403
    quiz["q"] = quizzes.Quiz("qz1", TURMA, "Quiz", "MT", [], AGORA, AGORA + timedelta(days=1), None)
    assert prof.get("/api/edutrilha/pratica/quizzes/qz1/podio").status_code == 404
    assert "pontos" not in prof.get("/api/edutrilha/pratica/quizzes/qz1").json()["alunos"][0]

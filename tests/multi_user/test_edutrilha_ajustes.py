"""Ajustes do acompanhamento (specs/20261227-1532-ajustes-do-acompanhamento): resumo da prática e vários assuntos.

Banco falso (monkeypatch); usa as fixtures da Prática do aluno.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from deeptutor.edutrilha.pratica import codigos, painel, questoes, repositorio
from tests.multi_user.test_edutrilha_acompanhamento import _q
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_pratica import (  # noqa: F401
    CODIGO,
    OUTRA,
    TURMA,
    _chave,
    _entrar,
    escola,
)


@pytest.fixture
def prof(tutor, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha.ficha.modelos import Ficha, Turma
    from tests.multi_user.test_edutrilha_home_do_docente import _professor

    monkeypatch.setattr("deeptutor.edutrilha.papel.turmas_da_tela", lambda: Ficha("p", turmas=(Turma(TURMA, "9º A"),)))
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "9º A", "ano_escolar": "9º ano"})
    return _professor(tutor)


def test_resumo_da_pratica(prof, monkeypatch):
    estado = {"codigo": CODIGO, "libs": []}
    monkeypatch.setattr(codigos, "da_turma", lambda tid: estado["codigo"])
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: estado["libs"])
    monkeypatch.setattr(painel, "contagens_da_pratica", lambda tid: (2, 3, 34))
    r = prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}/resumo-da-pratica").json()
    assert r == {"tem_pratica": True, "nono_ano": True, "pronta": False, "quizzes_abertos": 2,
                 "quizzes_total": 3, "respostas_7d": 34}  # sem liberação
    estado["libs"] = [{"id": "l1", "componente": "MT", "descritor": None, "por_estacao": False}]
    assert prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}/resumo-da-pratica").json()["pronta"] is True
    estado["codigo"] = None
    assert prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}/resumo-da-pratica").json()["pronta"] is False
    assert prof.get(f"/api/edutrilha/pratica/turmas/{OUTRA}/resumo-da-pratica").status_code == 403


def test_resumo_de_turma_que_nao_e_de_nono_ano(prof, monkeypatch):
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "2º A", "ano_escolar": "2º ano"})
    assert prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}/resumo-da-pratica").json() == {
        "tem_pratica": False, "nono_ano": False, "pronta": False, "quizzes_abertos": 0, "quizzes_total": 0,
        "respostas_7d": 0}


def test_liberar_varios_assuntos_pula_os_ja_liberados(prof, monkeypatch):
    questoes.BANCO.carregar([_q(1, "D28"), _q(2, "D29"), _q(3, "D30"), _q(4, "D15", componente="LP")])
    gravadas: list[tuple[str, str | None]] = []
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [
        {"id": "l0", "componente": "MT", "descritor": "D29", "por_estacao": False}])
    monkeypatch.setattr(repositorio, "liberar", lambda tid, comp, d, por, **kw: gravadas.append((comp, d)) or f"id-{d}")
    url = f"/api/edutrilha/pratica/turmas/{TURMA}/liberacoes"
    r = prof.post(url, json={"componente": "MT", "descritores": ["d30", "D28", "D29", "D28"]})
    assert r.status_code == 200, r.text
    assert r.json() == {"ids": ["id-D28", "id-D30"], "liberados": ["D28", "D30"], "ja_estavam": ["D29"]}
    assert gravadas == [("MT", "D28"), ("MT", "D30")]
    # Assunto sem questão no banco (ou de outro componente) recusa tudo, sem gravar nada.
    gravadas.clear()
    r = prof.post(url, json={"componente": "MT", "descritores": ["D28", "D15"]})
    assert r.status_code == 400 and "D15" in r.json()["detail"] and gravadas == []
    # O jeito antigo (um descritor) continua valendo.
    assert prof.post(url, json={"componente": "MT", "descritor": "D28"}).json() == {"id": "id-D28"}


def test_cookie_do_aluno_nao_abre_as_rotas_novas(escola):  # noqa: F811
    from deeptutor.api.main import app

    aluno = TestClient(app)
    _entrar(aluno)
    assert aluno.get(f"/api/edutrilha/pratica/turmas/{TURMA}/resumo-da-pratica").status_code == 401
    assert aluno.post(f"/api/edutrilha/pratica/turmas/{TURMA}/liberacoes",
                      json={"componente": "MT", "descritores": ["D28"]}).status_code == 401


def test_descritores_com_e_sem_todos(prof, monkeypatch):
    questoes.BANCO.carregar([_q(1, "D28"), _q(2, "D28"), _q(3, "D6")])
    monkeypatch.setattr(repositorio, "descritores", lambda comp, ano="9º ano": {"D6": "Área", "D28": "Porcentagem",
                                                                              "D36": "Gráficos"})
    url = "/api/edutrilha/pratica/descritores?componente=MT"
    assert prof.get(url).json()["descritores"] == [
        {"codigo": "D6", "descricao": "Área", "questoes": 1}, {"codigo": "D28", "descricao": "Porcentagem", "questoes": 2}]
    todos = prof.get(url + "&todos=true").json()["descritores"]
    assert {"codigo": "D36", "descricao": "Gráficos", "questoes": 0} in todos and len(todos) == 3


def test_descritores_pede_turma(tutor, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha.ficha.modelos import Ficha
    from tests.multi_user.test_edutrilha_home_do_docente import _professor

    monkeypatch.setattr("deeptutor.edutrilha.papel.turmas_da_tela", lambda: Ficha("p", turmas=()))
    assert _professor(tutor).get("/api/edutrilha/pratica/descritores?componente=MT").status_code == 403


# --- EduTrilha na página do aluno -------------------------------------------------------------------------------------


def _linha(comp, rodada, dia, prof, faixa, por_descritor=None, demo=False):
    from datetime import datetime, timezone

    return {"componente": comp, "faixa": faixa, "nome_da_faixa": ["", "Insuficiente", "Básico", "Proficiente"][faixa],
            "nivel": faixa + 1, "proficiencia": prof, "acertos": 10 + rodada, "itens_validos": 26,
            "acertos_por_descritor": por_descritor or {}, "rodada": rodada, "nome_da_rodada": f"{rodada}º ciclo",
            "ano_avaliado": "9º ano", "publicada_em": datetime(2026, dia, 1, tzinfo=timezone.utc), "demonstracao": demo}


def test_bloco_do_edutrilha_ultima_evolucao_e_descritores():
    linhas = [
        _linha("MT", 1, 3, 240.0, 1, {"D28": {"itens": 2, "acertos": 0}}),
        _linha("MT", 2, 9, 271.5, 2, {"D28": {"itens": 1, "acertos": 1}, "D6": {"itens": 1, "acertos": 0},
                                     "D9": "lixo"}, demo=True),
        _linha("LP", 1, 4, 230.0, 2),
    ]
    b = repositorio.edutrilha_do_aluno(linhas)
    assert [c["componente"] for c in b["componentes"]] == ["LP", "MT"]
    mt = b["componentes"][1]
    assert mt["ultima"]["avaliacao"] == "2º ciclo" and mt["ultima"]["proficiencia"] == 271.5
    assert mt["ultima"]["demonstracao"] is True and mt["ultima"]["nome_da_faixa"] == "Básico"
    assert [e["proficiencia"] for e in mt["evolucao"]] == [240.0, 271.5]
    assert mt["por_descritor"] == {"D28": {"itens": 1, "acertos": 1}, "D6": {"itens": 1, "acertos": 0}}  # só a última
    assert repositorio.edutrilha_do_aluno([]) == {"componentes": []}


def test_pagina_do_aluno_traz_o_edutrilha_e_sobrevive_a_falha(prof, monkeypatch):
    from deeptutor.edutrilha.contexto.codigos import codigo_do_aluno
    from deeptutor.edutrilha.pratica.repositorio import AlunoDaTurma
    from tests.multi_user.test_edutrilha_pratica import ANA

    monkeypatch.setattr(repositorio, "alunos_da_turma", lambda tid: [AlunoDaTurma(ANA, "Ana")])
    for nome in ("resumo_do_aluno", "por_descritor", "por_semana", "quizzes_do_aluno", "tentativas_do_aluno"):
        vazio = {} if nome in ("resumo_do_aluno", "tentativas_do_aluno") else []
        monkeypatch.setattr(painel, nome, lambda *a, _v=vazio, **k: _v)
    monkeypatch.setattr(repositorio, "resultados_do_aluno", lambda eid: [_linha("MT", 1, 3, 240.0, 1)])
    url = f"/api/edutrilha/pratica/turmas/{TURMA}/alunos/{codigo_do_aluno(ANA)}"
    r = prof.get(url)
    assert r.status_code == 200, r.text
    assert r.json()["edutrilha"]["componentes"][0]["ultima"]["proficiencia"] == 240.0

    def falha(eid):
        raise RuntimeError("view fora do ar")

    monkeypatch.setattr(repositorio, "resultados_do_aluno", falha)
    r = prof.get(url)
    assert r.status_code == 200 and r.json()["edutrilha"] is None
    assert prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}/alunos/ALUNO_OUTRO").status_code == 404


# --- Entrega 4: link e QR Code do quiz (D9) ---


def _quiz_de(turma):
    from datetime import datetime, timedelta, timezone

    from deeptutor.edutrilha.pratica import quizzes

    agora = datetime.now(timezone.utc)
    return quizzes.Quiz("qz1", turma, "Quiz", "MT", ["D28"], agora, agora + timedelta(days=1), None, True)


def test_qr_do_quiz_monta_o_link_com_o_codigo_ativo(prof, monkeypatch):
    from deeptutor.edutrilha.pratica import api_professor, quizzes

    monkeypatch.setattr(quizzes, "ler", lambda qid: _quiz_de(TURMA))
    monkeypatch.setattr(codigos, "da_turma", lambda tid: CODIGO)
    vistos: list[str] = []
    real = api_professor._svg_do_qr
    monkeypatch.setattr(api_professor, "_svg_do_qr", lambda texto: vistos.append(texto) or real(texto))
    r = prof.get("/api/edutrilha/pratica/quizzes/qz1/qr.svg", params={"origem": "https://tutor.exemplo.org/"})
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("image/svg+xml") and r.content.startswith(b"<svg")
    assert vistos == [f"https://tutor.exemplo.org/aluno?codigo={CODIGO.codigo}&quiz=qz1"]
    assert prof.get("/api/edutrilha/pratica/quizzes/qz1/qr.svg",
                    params={"origem": "http://localhost:8036"}).status_code == 200


@pytest.mark.parametrize("origem", [
    "javascript:alert(1)", "https://x.org/caminho", "ftp://x.org", "https://x.org?a=1", "https://user@x.org", "x.org"])
def test_qr_recusa_origem_invalida(prof, monkeypatch, origem):
    from deeptutor.edutrilha.pratica import quizzes

    monkeypatch.setattr(quizzes, "ler", lambda qid: _quiz_de(TURMA))
    monkeypatch.setattr(codigos, "da_turma", lambda tid: CODIGO)
    assert prof.get("/api/edutrilha/pratica/quizzes/qz1/qr.svg", params={"origem": origem}).status_code == 400


def test_qr_sem_codigo_sem_pacote_e_fora_do_alcance(prof, monkeypatch):
    from deeptutor.edutrilha.pratica import api_professor, quizzes

    url, params = "/api/edutrilha/pratica/quizzes/qz1/qr.svg", {"origem": "https://tutor.exemplo.org"}
    quiz = {"q": _quiz_de(TURMA)}
    monkeypatch.setattr(quizzes, "ler", lambda qid: quiz["q"])
    monkeypatch.setattr(codigos, "da_turma", lambda tid: None)
    r = prof.get(url, params=params)
    assert r.status_code == 409 and "código" in r.json()["detail"]
    monkeypatch.setattr(codigos, "da_turma", lambda tid: CODIGO)

    def sem_pacote(texto):
        raise ImportError("qrcode")

    monkeypatch.setattr(api_professor, "_svg_do_qr", sem_pacote)
    assert prof.get(url, params=params).status_code == 501
    quiz["q"] = _quiz_de(OUTRA)
    assert prof.get(url, params=params).status_code == 403
    quiz["q"] = None
    assert prof.get(url, params=params).status_code == 404


def test_qr_nao_abre_com_o_cookie_do_aluno(escola):  # noqa: F811
    from deeptutor.api.main import app

    aluno = TestClient(app)
    _entrar(aluno)
    assert aluno.get("/api/edutrilha/pratica/quizzes/qz1/qr.svg",
                     params={"origem": "https://tutor.exemplo.org"}).status_code == 401


# --- Entrega 5: ranking do quiz (D10) ---

from tests.multi_user.test_edutrilha_jogo import partida  # noqa: E402, F401
from tests.multi_user.test_edutrilha_pratica import ANA, BIA, api  # noqa: E402, F401


def test_nome_curto():
    from deeptutor.edutrilha.pratica.ranking import nome_curto

    assert nome_curto("ANA MARIA DA SILVA") == "Ana S."
    assert nome_curto("joão pedro dos santos") == "João S."
    assert nome_curto("Caio") == "Caio"
    assert nome_curto("Lia de") == "Lia"
    assert nome_curto("  ") == "Aluno"


def _r(eid, qid, acertou, pontos):
    return {"estudante_id": eid, "questao_id": qid, "alternativa": "A", "acertou": acertou, "pontos": pontos}


def test_classificar_desempata_por_acertos_e_nome():
    from deeptutor.edutrilha.pratica.ranking import classificar

    nomes = {"a": "Bruno", "b": "Ana", "c": "Carla", "d": "Davi"}
    respostas = [
        _r("a", "q1", True, 200), _r("a", "q2", False, 0),              # 200 pontos, 1 acerto
        _r("b", "q1", True, 100), _r("b", "q2", True, 100),             # 200 pontos, 2 acertos
        _r("c", "q1", True, 100), _r("c", "q2", True, 100),             # 200 pontos, 2 acertos (Ana antes pelo nome)
        _r("x", "q1", True, 900),                                       # não está mais na turma
    ]
    lista = classificar(respostas, nomes)
    assert [(a["lugar"], a["nome"]) for a in lista] == [(1, "Ana"), (2, "Carla"), (3, "Bruno")]  # Davi não jogou
    assert lista[0]["maior_sequencia"] == 2 and lista[2]["respondidas"] == 2


def _turma_grande(monkeypatch):
    from deeptutor.edutrilha.pratica import painel
    from deeptutor.edutrilha.pratica.repositorio import AlunoDaTurma

    nomes = ["ANA MARIA DA SILVA", "BIA COSTA", "CAIO LIMA", "DANI ROCHA", "EVA MELO", "FABIO DIAS", "GIL REIS"]
    eids = [ANA, BIA] + [f"eeeeeeee-0000-4000-8000-00000000000{i}" for i in range(5)]
    monkeypatch.setattr(repositorio, "alunos_da_turma",
                        lambda tid: [AlunoDaTurma(e, n) for e, n in zip(eids, nomes)] if tid == TURMA else [])
    # Ana fica em 6º (100 pontos); os outros têm 700, 600, 500, 400, 300 e 50.
    pontos = dict(zip(eids, (100, 700, 600, 500, 400, 300, 50)))
    monkeypatch.setattr(painel, "respostas_do_quiz", lambda qid: [_r(e, "q1", p > 0, p) for e, p in pontos.items()])
    return eids


def test_aluno_ve_o_ranking_so_com_as_tres_condicoes(partida, monkeypatch):  # noqa: F811
    from datetime import datetime, timedelta, timezone

    from deeptutor.edutrilha.pratica import quizzes, ranking

    from fastapi.testclient import TestClient

    from deeptutor.api.main import app

    aluno = TestClient(app)
    _entrar(aluno)
    eids = _turma_grande(monkeypatch)
    agora = datetime.now(timezone.utc)

    def com(**kw):
        base = dict(id="qz1", turma_id=TURMA, nome="Quiz", componente="MT", descritores=["D28"],
                    abre_em=agora - timedelta(days=2), fecha_em=agora - timedelta(hours=1), encerrado_em=None,
                    modo_jogo=True, ranking_para_alunos=True)
        base.update(kw)
        return quizzes.Quiz(**base)

    atual = {"q": com()}
    monkeypatch.setattr(quizzes, "ler", lambda qid: atual["q"] if qid == "qz1" else None)
    url = "/api/edutrilha/aluno/quizzes/qz1/resultado"
    ranking.esquecer()
    r = aluno.get(url)
    assert r.status_code == 200, r.text
    rk = r.json()["ranking"]
    assert rk == {
        "primeiros": [{"lugar": 1, "nome_curto": "Bia C.", "pontos": 700},
                      {"lugar": 2, "nome_curto": "Caio L.", "pontos": 600},
                      {"lugar": 3, "nome_curto": "Dani R.", "pontos": 500},
                      {"lugar": 4, "nome_curto": "Eva M.", "pontos": 400},
                      {"lugar": 5, "nome_curto": "Fabio D.", "pontos": 300}],
        "meu_lugar": 6,
        "jogaram": 7,
    }
    texto = r.text
    assert not any(e in texto for e in eids[1:]) and "ALUNO_" not in texto and "COSTA" not in texto
    # Cada condição que falta tira o ranking.
    for faltando in (dict(ranking_para_alunos=False), dict(modo_jogo=False),
                     dict(fecha_em=agora + timedelta(days=1))):
        atual["q"] = com(**faltando)
        ranking.esquecer()
        assert "ranking" not in aluno.get(url).json(), faltando
    # Encerrado pelo professor antes do prazo também vale.
    atual["q"] = com(fecha_em=agora + timedelta(days=1), encerrado_em=agora)
    assert aluno.get(url).json()["ranking"]["meu_lugar"] == 6


def test_professor_ve_o_ranking_completo_e_liga_para_os_alunos(prof, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from deeptutor.edutrilha.pratica import quizzes

    _turma_grande(monkeypatch)
    agora = datetime.now(timezone.utc)
    atual = {"q": quizzes.Quiz("qz1", TURMA, "Quiz", "MT", [], agora, agora + timedelta(days=1), None, True)}
    monkeypatch.setattr(quizzes, "ler", lambda qid: atual["q"])
    monkeypatch.setattr(quizzes, "questoes_do_quiz", lambda qid: ["q1"])
    p = prof.get("/api/edutrilha/pratica/quizzes/qz1/podio").json()
    assert [a["nome"] for a in p["ranking"]] == [
        "BIA COSTA", "CAIO LIMA", "DANI ROCHA", "EVA MELO", "FABIO DIAS", "ANA MARIA DA SILVA", "GIL REIS"]
    assert p["podio"] == p["ranking"][:3] and p["jogaram"] == 7 and p["terminaram"] == 7
    assert p["quiz"]["ranking_para_alunos"] is False

    mudados: list[bool] = []
    monkeypatch.setattr(quizzes, "mostrar_ranking", lambda q, v: mudados.append(v))
    url = "/api/edutrilha/pratica/quizzes/qz1/ranking"
    assert prof.post(url, json={"para_alunos": True}).json() == {"ranking_para_alunos": True}
    assert mudados == [True]
    atual["q"] = quizzes.Quiz("qz1", TURMA, "Quiz", "MT", [], agora, agora + timedelta(days=1), None, False)
    assert prof.post(url, json={"para_alunos": True}).status_code == 400
    from tests.multi_user.test_edutrilha_pratica import OUTRA as _outra

    atual["q"] = quizzes.Quiz("qz1", _outra, "Quiz", "MT", [], agora, agora + timedelta(days=1), None, True)
    assert prof.post(url, json={"para_alunos": False}).status_code == 403
    assert mudados == [True]


def test_criar_quiz_guarda_a_escolha_do_ranking(prof, monkeypatch):
    from datetime import datetime, timedelta, timezone

    from deeptutor.edutrilha.pratica import quizzes

    vistos: dict = {}

    def criar(*a, **kw):
        vistos.update(kw)
        agora = datetime.now(timezone.utc)
        return quizzes.Quiz("qz1", TURMA, "Quiz", "MT", [], agora, agora + timedelta(days=1), None, True,
                            kw["ranking_para_alunos"])

    monkeypatch.setattr(quizzes, "criar", criar)
    fecha = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    r = prof.post(f"/api/edutrilha/pratica/turmas/{TURMA}/quizzes",
                  json={"nome": "Quiz", "componente": "MT", "fecha_em": fecha, "ranking_para_alunos": True})
    assert r.status_code == 200, r.text
    assert vistos["ranking_para_alunos"] is True and r.json()["quiz"]["ranking_para_alunos"] is True
    prof.post(f"/api/edutrilha/pratica/turmas/{TURMA}/quizzes", json={"nome": "Quiz", "componente": "MT", "fecha_em": fecha})
    assert vistos["ranking_para_alunos"] is False  # padrão desligado

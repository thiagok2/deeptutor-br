"""Prática do aluno: entrada por código e resolução de questões (specs/20261227-0037-pratica-do-aluno).

Banco falso (monkeypatch nas funções de ``codigos`` e ``repositorio``); a varredura usa o app real com login ligado.
Se um sync com o upstream mudar o que a Prática usa (segredo do login, manifesto, proxy), um destes falha.
"""

from __future__ import annotations

import json
import threading
import time
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.pratica import api_aluno, banco, codigos, ordem, questoes, repositorio, sessao, sessoes
from deeptutor.edutrilha.pratica.ordem import Historico
from deeptutor.edutrilha.pratica.repositorio import AlunoDaTurma
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401

TURMA = "11111111-1111-4111-8111-111111111111"
OUTRA = "22222222-2222-4222-8222-222222222222"
ANA = "aaaaaaaa-0000-4000-8000-000000000001"
BIA = "aaaaaaaa-0000-4000-8000-000000000002"
CODIGO = codigos.Codigo("c0d1g0", TURMA, "K7MP2Q", datetime.now(timezone.utc) + timedelta(days=30))

Q_MT = Questao(
    id="T-P-MT9-1", origem="", componente="MT", ano_avaliado="9º ano", descritor_codigo="D28", nivel=5,
    enunciado="Quanto é 15% de 140?", alternativas=["14", "21", "28", "35"], gabarito="B",
    nota_pedagogica="Nível 5 da escala: determinar porcentagem. Como 0,15 × 140 = 21, a resposta é B.",
)
Q_LP = Questao(
    id="LP9-AAA", origem="", componente="LP", ano_avaliado="9º ano", descritor_codigo="D15", nivel=6,
    enunciado="Que relação “pois” estabelece?", alternativas=["condição", "tempo", "oposição", "explicação"],
    gabarito="D", nota_pedagogica="Nível 6 da escala: Reconhecer conjunções.\n\n“Pois” introduz uma explicação.",
)


@pytest.fixture(autouse=True)
def _chave():
    sessao.trocar_chave(b"k" * 32)
    sessao.esquecer_codigo()
    sessao.esquecer_sessao()
    questoes.BANCO.carregar([Q_MT, Q_LP])
    api_aluno.entrada_throttle = api_aluno.Throttle()
    yield
    sessao.trocar_chave(None)
    questoes.BANCO.esquecer()


@pytest.fixture
def escola(monkeypatch):
    """Uma turma de 9º ano com Ana e Bia, só MT liberado, e tentativas guardadas numa lista."""
    estado = {"tentativas": [], "liberacoes": [{"id": "l1", "componente": "MT", "descritor": None, "por_estacao": False}],
              "codigo_ativo": True}
    alunos = [AlunoDaTurma(ANA, "Ana"), AlunoDaTurma(BIA, "Bia")]
    monkeypatch.setattr(codigos, "pelo_texto", lambda t: CODIGO if codigos.normalizar(t) == CODIGO.codigo else None)
    monkeypatch.setattr(codigos, "ativo", lambda cid: estado["codigo_ativo"] and cid == CODIGO.id)
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "9º A", "ano_escolar": "9º ano",
                                                         "escola": "Escola X"} if tid == TURMA else None)
    monkeypatch.setattr(repositorio, "alunos_da_turma", lambda tid: alunos if tid == TURMA else [])
    monkeypatch.setattr(repositorio, "aluno_ativo", lambda tid, eid: next((a for a in alunos if a.estudante_id == eid
                                                                           and tid == TURMA), None))
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: estado["liberacoes"] if tid == TURMA else [])

    def gravar(eid, tid, qid, comp, desc, alt, acertou, faixa=None):
        primeira = not any(t["eid"] == eid and t["qid"] == qid for t in estado["tentativas"])
        estado["tentativas"].append({"eid": eid, "tid": tid, "qid": qid, "acertou": acertou, "primeira": primeira})
        return primeira

    monkeypatch.setattr(repositorio, "gravar_tentativa", gravar)
    monkeypatch.setattr(repositorio, "historico", lambda eid: {
        t["qid"]: Historico(True, t["acertou"]) for t in estado["tentativas"] if t["eid"] == eid})
    monkeypatch.setattr(repositorio, "resumo_do_aluno", lambda eid: {})
    monkeypatch.setattr(api_aluno, "_nomes_dos_descritores", lambda comp, ano="9º ano": {"D28": "Porcentagem"})

    # Sessões em memória, com a mesma regra do SQL de ``sessoes.abrir``.
    estado["sessoes"] = {}

    def abrir(eid, tid, anterior=None, horas=8):
        derrubou = False
        for sid, s in estado["sessoes"].items():
            if s["eid"] == eid and s["motivo"] is None:
                s["motivo"] = "sair" if sid == anterior else "outra_entrada"
                derrubou = derrubou or s["motivo"] == "outra_entrada"
        sid = f"s{len(estado['sessoes']) + 1}"
        estado["sessoes"][sid] = {"eid": eid, "tid": tid, "motivo": None}
        return sessoes.Aberta(sid, derrubou)

    def encerrar(sid, motivo="sair"):
        if sid in estado["sessoes"] and estado["sessoes"][sid]["motivo"] is None:
            estado["sessoes"][sid]["motivo"] = motivo

    monkeypatch.setattr(sessoes, "abrir", abrir)
    monkeypatch.setattr(sessoes, "encerrar", encerrar)
    monkeypatch.setattr(sessoes, "situacao", lambda sid: estado["sessoes"][sid]["motivo"]
                        if sid in estado["sessoes"] else "desconhecida")
    return estado


@pytest.fixture
def api():
    from deeptutor.api.main import app

    return TestClient(app)


def _entrar(api, nome="Ana"):
    lista = api.post("/api/edutrilha/aluno/entrar", json={"codigo": "k7m-p2q"})
    assert lista.status_code == 200, lista.text
    chave = next(a["chave"] for a in lista.json()["alunos"] if a["nome"] == nome)
    r = api.post("/api/edutrilha/aluno/entrar/escolher", json={"codigo": "K7MP2Q", "chave": chave})
    assert r.status_code == 200, r.text
    return r


# --- sessão --------------------------------------------------------------------------------------------------


def test_sessao_vale_e_carrega_so_ids():
    token = sessao.emitir(ANA, TURMA, "c1", "s1", agora=1000)
    aluno = sessao.ler(token, agora=1001)
    assert aluno and (aluno.estudante_id, aluno.turma_id, aluno.codigo_id, aluno.sessao_id) == (ANA, TURMA, "c1", "s1")
    corpo = json.loads(sessao._de_b64(token.split(".")[0]))
    assert set(corpo) == {"e", "t", "c", "s", "i", "v"}  # sem nome, sem CPF


def test_sessao_adulterada_ou_vencida_nao_vale():
    token = sessao.emitir(ANA, TURMA, "c1", "s1", agora=1000)
    corpo, assinatura = token.split(".")
    outro = sessao._b64(json.dumps({"e": BIA, "t": TURMA, "c": "c1", "i": 1000, "v": 99999999999}).encode())
    assert sessao.ler(f"{outro}.{assinatura}", agora=1001) is None
    assert sessao.ler(token, agora=1000 + sessao.VALIDADE + 1) is None
    assert sessao.ler("lixo") is None and sessao.ler(None) is None
    # cookie de antes da sessão única (sem "s"), mesmo bem assinado, não vale
    velho = json.dumps({"e": ANA, "t": TURMA, "c": "c1", "i": 1000, "v": 99999999999}).encode()
    assert sessao.ler(f"{sessao._b64(velho)}.{sessao.assinar(velho)}", agora=1001) is None


def test_chave_e_derivada_do_segredo_do_deeptutor(tmp_path, monkeypatch):
    """Contrato com o upstream: ``load_or_create_auth_secret`` existe e a chave do aluno é outra."""
    from deeptutor.multi_user import identity

    monkeypatch.setattr(identity, "load_or_create_auth_secret", lambda: "s" * 48)
    sessao.trocar_chave(None)
    chave = sessao.chave()
    assert len(chave) == 32 and chave != ("s" * 48).encode()[:32]
    assert sessao.chave() == chave  # estável


# --- resolução e ordem ----------------------------------------------------------------------------------------


def test_resolucao_tira_a_abertura_do_professor_nos_dois_formatos():
    assert questoes.resolucao(Q_MT.nota_pedagogica) == "Como 0,15 × 140 = 21, a resposta é B."
    assert questoes.resolucao(Q_LP.nota_pedagogica) == "“Pois” introduz uma explicação."
    assert questoes.resolucao("Sem abertura. Texto.") == "Sem abertura. Texto."
    assert questoes.resolucao(None) == ""


def test_ordem_poe_nao_feitas_primeiro_e_e_estavel():
    cand = [("a", 1, "D1"), ("b", 1, "D1"), ("c", 1, "D1")]
    hist = {"a": Historico(True, True), "b": Historico(True, False)}
    seq = ordem.ordenar(ANA, cand, hist)
    assert seq[0] == "c" and seq.index("b") < seq.index("a")
    assert ordem.ordenar(ANA, cand, hist) == seq


def test_ordem_respeita_estacao_e_revisao_vencida():
    cand = [("a", 3, "D1"), ("b", 7, "D9")]
    assert ordem.ordenar(ANA, cand, {}, niveis_da_estacao=frozenset({7}))[0] == "b"
    hist = {"a": Historico(True, False), "b": Historico(False, False)}
    assert ordem.ordenar(ANA, cand, hist, vencidas=frozenset({"a"}))[0] == "a"


# --- pool -----------------------------------------------------------------------------------------------------


class _Conexao:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def test_pool_nao_passa_do_limite(monkeypatch):
    monkeypatch.setattr(banco, "ESPERA", 0.2)
    pool = banco.Pool(limite=2, conectar=_Conexao)
    segura = threading.Event()
    dentro = threading.Barrier(3)

    def usar():
        with pool.conexao():
            dentro.wait()
            segura.wait(2)

    threads = [threading.Thread(target=usar) for _ in range(2)]
    for t in threads:
        t.start()
    dentro.wait()
    with pytest.raises(banco.BancoIndisponivel):
        with pool.conexao():
            pass
    segura.set()
    for t in threads:
        t.join()
    assert pool.max_abertas == 2
    with pool.conexao():  # reaproveita
        pass
    assert pool.abertas == 2


def test_pool_descarta_conexao_que_deu_erro():
    pool = banco.Pool(limite=1, conectar=_Conexao)
    with pytest.raises(ValueError):
        with pool.conexao():
            raise ValueError("consulta quebrou")
    assert pool.abertas == 0
    with pool.conexao():
        pass
    assert pool.abertas == 1


# --- entrada --------------------------------------------------------------------------------------------------


def test_entrar_lista_nomes_sem_ids(api, escola):
    r = api.post("/api/edutrilha/aluno/entrar", json={"codigo": "K7MP2Q"})
    assert r.status_code == 200
    corpo = r.json()
    assert [a["nome"] for a in corpo["alunos"]] == ["Ana", "Bia"]
    assert ANA not in r.text and TURMA not in r.text


def test_codigo_errado_recusa_igual_e_limita_tentativas(api, escola):
    respostas = {api.post("/api/edutrilha/aluno/entrar", json={"codigo": c}).json()["detail"] for c in ("AAAAAA", "x")}
    assert respostas == {api_aluno.RECUSA}
    for _ in range(5):
        api.post("/api/edutrilha/aluno/entrar", json={"codigo": "BBBBBB"})
    assert api.post("/api/edutrilha/aluno/entrar", json={"codigo": "K7MP2Q"}).status_code == 429


def test_turma_que_nao_e_de_nono_ano_nao_entra(api, escola, monkeypatch):
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "5º A", "ano_escolar": "5º ano",
                                                         "escola": "X"})
    assert api.post("/api/edutrilha/aluno/entrar", json={"codigo": "K7MP2Q"}).status_code == 400


def test_chave_forjada_nao_entra(api, escola):
    r = api.post("/api/edutrilha/aluno/entrar/escolher", json={"codigo": "K7MP2Q", "chave": "0" * 24})
    assert r.status_code == 400 and sessao.COOKIE not in r.cookies


def test_escolher_grava_o_cookie_e_abre_o_inicio(api, escola):
    _entrar(api)
    assert sessao.COOKIE in api.cookies
    inicio = api.get("/api/edutrilha/aluno/inicio")
    assert inicio.status_code == 200
    corpo = inicio.json()
    assert corpo["nome"] == "Ana"
    mt = next(c for c in corpo["componentes"] if c["componente"] == "MT")
    lp = next(c for c in corpo["componentes"] if c["componente"] == "LP")
    assert (mt["liberadas"], lp["liberadas"]) == (1, 0)


def test_sem_sessao_ou_com_codigo_desativado_e_401(api, escola):
    assert api.get("/api/edutrilha/aluno/inicio").status_code == 401
    _entrar(api)
    escola["codigo_ativo"] = False
    sessao.esquecer_codigo()
    assert api.get("/api/edutrilha/aluno/inicio").status_code == 401


# --- sessão única (D15) ---------------------------------------------------------------------------------------


def test_segunda_entrada_derruba_o_primeiro_aparelho_com_aviso(escola):
    from deeptutor.api.main import app

    celular, computador = TestClient(app), TestClient(app)
    _entrar(celular)
    assert celular.get("/api/edutrilha/aluno/inicio").status_code == 200
    _entrar(computador)  # mesma Ana, outro aparelho
    sessao.esquecer_sessao()  # como se os 15 s do cache tivessem passado
    r = celular.get("/api/edutrilha/aluno/inicio")
    assert r.status_code == 401
    assert r.headers[sessao.CABECALHO_MOTIVO] == "outra_entrada"
    assert r.json()["detail"] == sessao.MENSAGEM_OUTRA_ENTRADA
    assert computador.get("/api/edutrilha/aluno/inicio").status_code == 200
    motivos = [s["motivo"] for s in escola["sessoes"].values()]
    assert motivos == ["outra_entrada", None]


def test_entrar_de_novo_no_mesmo_navegador_nao_conta_como_duplicada(api, escola):
    _entrar(api)
    _entrar(api)
    assert [s["motivo"] for s in escola["sessoes"].values()] == ["sair", None]
    assert api.get("/api/edutrilha/aluno/inicio").status_code == 200


def test_outro_aluno_nao_derruba_ninguem(escola):
    from deeptutor.api.main import app

    ana, bia = TestClient(app), TestClient(app)
    _entrar(ana)
    _entrar(bia, "Bia")
    assert ana.get("/api/edutrilha/aluno/inicio").status_code == 200
    assert bia.get("/api/edutrilha/aluno/inicio").status_code == 200


def test_sair_encerra_a_sessao(api, escola):
    _entrar(api)
    token = api.cookies[sessao.COOKIE]
    assert api.post("/api/edutrilha/aluno/sair").status_code == 200
    assert [s["motivo"] for s in escola["sessoes"].values()] == ["sair"]
    api.cookies.set(sessao.COOKIE, token)  # cookie guardado não volta a valer
    r = api.get("/api/edutrilha/aluno/inicio")
    assert r.status_code == 401 and r.headers[sessao.CABECALHO_MOTIVO] == "sair"


def test_sessao_some_do_banco_e_401(api, escola):
    _entrar(api)
    escola["sessoes"].clear()
    sessao.esquecer_sessao()
    assert api.get("/api/edutrilha/aluno/inicio").status_code == 401


# --- resolução ------------------------------------------------------------------------------------------------


def test_proxima_nao_entrega_gabarito_nem_id(api, escola):
    _entrar(api)
    r = api.get("/api/edutrilha/aluno/proxima")
    assert r.status_code == 200
    q = r.json()["questao"]
    assert q["enunciado"] == Q_MT.enunciado  # LP não está liberado
    texto = r.text
    for proibido in ("gabarito", "nota_pedagogica", "resolucao", "nivel", Q_MT.id, "0,15"):
        assert proibido not in texto, proibido


def test_responder_confere_e_devolve_a_resolucao(api, escola):
    _entrar(api)
    chave = api.get("/api/edutrilha/aluno/proxima").json()["questao"]["questao"]
    errada = api.post("/api/edutrilha/aluno/responder", json={"questao": chave, "alternativa": "a"}).json()
    assert errada == {"acertou": False, "gabarito": "B", "resolucao": "Como 0,15 × 140 = 21, a resposta é B.",
                      "primeira": True}
    certa = api.post("/api/edutrilha/aluno/responder", json={"questao": chave, "alternativa": "B"}).json()
    assert certa["acertou"] and certa["primeira"] is False
    assert [t["tid"] for t in escola["tentativas"]] == [TURMA, TURMA]  # turma da sessão


def test_questao_nao_liberada_nao_responde(api, escola):
    _entrar(api)
    chave_lp = questoes.BANCO.pelo_id(Q_LP.id).chave
    assert api.post("/api/edutrilha/aluno/responder", json={"questao": chave_lp, "alternativa": "D"}).status_code == 404
    assert api.post("/api/edutrilha/aluno/responder", json={"questao": "x", "alternativa": "D"}).status_code == 404


def test_sem_liberacao_diz_isso(api, escola):
    escola["liberacoes"] = []
    _entrar(api)
    assert api.get("/api/edutrilha/aluno/proxima").json() == {"questao": None, "motivo": "sem_liberacao"}


def test_banco_fora_do_ar_vira_503(api, escola, monkeypatch):
    _entrar(api)

    def quebra(eid):
        raise banco.BancoIndisponivel("x")

    monkeypatch.setattr(repositorio, "historico", quebra)
    r = api.get("/api/edutrilha/aluno/proxima")
    assert r.status_code == 503 and "x" not in r.json()["detail"]


# --- o aluno não alcança o DeepTutor ---------------------------------------------------------------------------


def test_rotas_registradas_no_manifesto():
    """Contrato com o upstream: as duas entradas do fork no ``server.json``."""
    from pathlib import Path

    manifesto = json.loads(Path("deeptutor/modules/manifests/server.json").read_text(encoding="utf-8"))
    rotas = {r["reference"]: r for r in manifesto["routes"]}
    assert rotas["deeptutor.edutrilha.pratica.api_aluno:router"]["auth"] == "public"
    assert rotas["deeptutor.edutrilha.pratica.api_aluno:router"]["options"]["prefix"] == "/api/edutrilha/aluno"
    assert rotas["deeptutor.edutrilha.pratica.api_professor:router"]["auth"] == "authenticated"


def test_cookie_do_aluno_nao_abre_nada_do_deeptutor(tutor, escola):  # noqa: F811
    """Com login ligado: o cookie do aluno não vale mais que nenhum cookie em nenhuma rota GET sem parâmetro."""
    from deeptutor.api.main import app

    caminhos = [
        caminho
        for caminho, metodos in app.openapi()["paths"].items()
        if "get" in metodos and "{" not in caminho and not caminho.startswith("/api/edutrilha/aluno")
    ]
    anonimo = TestClient(app)
    aluno = TestClient(app)
    _entrar(aluno)
    assert sessao.COOKIE in aluno.cookies and "dt_token" not in aluno.cookies
    vistas = 0
    for caminho in caminhos:
        vistas += 1
        sem = anonimo.get(caminho).status_code
        com = aluno.get(caminho).status_code
        assert com == sem, (caminho, sem, com)
        if caminho.startswith(("/api/chat", "/api/sessions", "/api/question", "/api/calendar", "/api/practice")):
            assert com in (401, 403, 404, 405, 422), caminho
    assert vistas > 50


def test_professor_fora_do_alcance_recebe_403(tutor, monkeypatch):  # noqa: F811
    from deeptutor.edutrilha.ficha.modelos import Ficha, Turma
    from tests.multi_user.test_edutrilha_home_do_docente import _professor
    from tests.multi_user.test_edutrilha_login import _ok  # noqa: F401

    monkeypatch.setattr("deeptutor.edutrilha.papel.turmas_da_tela", lambda: Ficha("p", turmas=(Turma(TURMA, "9º A"),)))
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "9º A", "ano_escolar": "9º ano",
                                                         "escola": "X"})
    monkeypatch.setattr(codigos, "da_turma", lambda tid: CODIGO)
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [])
    monkeypatch.setattr(sessoes, "duplicadas", lambda tid: {ANA: 3, "fora-da-turma": 9})
    monkeypatch.setattr(repositorio, "alunos_da_turma", lambda tid: [AlunoDaTurma(ANA, "Ana"), AlunoDaTurma(BIA, "Bia")])
    prof = _professor(tutor)
    assert prof.get(f"/api/edutrilha/pratica/turmas/{OUTRA}").status_code == 403
    r = prof.get(f"/api/edutrilha/pratica/turmas/{TURMA}")
    assert r.status_code == 200 and r.json()["codigo"]["codigo"] == "K7MP2Q"
    assert r.json()["duplicadas"] == [{"nome": "Ana", "vezes": 3}]  # aluno que saiu da turma não aparece
    assert TestClient(prof.app).get(f"/api/edutrilha/pratica/turmas/{TURMA}").status_code == 401  # sem login

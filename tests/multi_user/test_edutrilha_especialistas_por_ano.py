"""Spec 20261227-1700-especialistas-por-ano: filtro por ano na Prática e no quiz (P2)."""

from __future__ import annotations

import pytest
from dataclasses import replace

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.pratica import anos, api_aluno, questoes, quizzes, repositorio
from deeptutor.edutrilha.pratica.sessao import Aluno


def _q(i: int, ano: str, descritor: str = "D1", componente: str = "MT") -> Questao:
    return Questao(
        id=f"T-{ano[0]}-{componente}-{descritor}-{i}", origem="EDUTRILHA", componente=componente, ano_avaliado=ano,
        descritor_codigo=descritor, nivel=3, enunciado=f"Questão {i}", alternativas=["1", "2", "3", "4"], gabarito="A",
    )


@pytest.fixture
def dois_anos(monkeypatch):
    questoes.BANCO.carregar([_q(i, "5º ano") for i in range(6)] + [_q(i, "9º ano") for i in range(6)])
    turmas = {"t5": "5º Ano B", "t9": "9º ano", "sem": ""}
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "nome": "X", "ano_escolar": turmas[tid],
                                                         "escola": "E"} if tid in turmas else None)
    yield
    questoes.BANCO.esquecer()


def test_banco_por_ano(dois_anos):
    assert len(questoes.BANCO.todos()) == 12
    assert {i.questao.ano_avaliado for i in questoes.BANCO.todos("5º Ano B")} == {"5º ano"}
    assert {i.questao.ano_avaliado for i in questoes.BANCO.todos("9")} == {"9º ano"}
    assert questoes.BANCO.todos("") == [] and questoes.BANCO.todos("7º ano") == []


def test_sorteio_so_do_ano(dois_anos):
    ids = quizzes.sortear("MT", [], 20, {}, ano="5º ano")
    assert len(ids) == 6 and all(i.startswith("T-5-") for i in ids)


def test_sorteio_nao_repete_texto_igual():
    """O EduTrilha guarda itens em dobro (ATIVO e rascunho P-…): o quiz não leva os dois."""
    gemeas = [_q(1, "5º ano"), replace(_q(1, "5º ano"), id="P-MT5-01"), _q(2, "5º ano")]
    questoes.BANCO.carregar(gemeas)
    try:
        for semente in ("a", "b", "c", "d"):
            ids = quizzes.sortear("MT", [], 10, {}, ano="5º ano", semente=semente)
            assert len(ids) == 2 and "T-5-MT-D1-2" in ids
    finally:
        questoes.BANCO.esquecer()


def test_candidatas_do_aluno_so_do_ano_da_turma(dois_anos, monkeypatch):
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [
        {"id": "l", "componente": "MT", "descritor": None, "por_estacao": False}])
    for turma, prefixo in (("t5", "T-5-"), ("t9", "T-9-")):
        aluno = Aluno(estudante_id="e", turma_id=turma, codigo_id="c", sessao_id="s", vence=0)
        itens = api_aluno._candidatas(aluno, "MT", None)
        assert itens and all(i.questao.id.startswith(prefixo) for i in itens)
    sem = Aluno(estudante_id="e", turma_id="sem", codigo_id="c", sessao_id="s", vence=0)
    assert api_aluno._candidatas(sem, "MT", None) == []


def test_quiz_recusa_questao_de_outro_ano(dois_anos):
    from datetime import datetime, timedelta, timezone

    agora = datetime.now(timezone.utc)
    with pytest.raises(quizzes.Recusa, match="outro ano"):
        quizzes.criar("t5", "Q", "MT", [], 5, agora, agora + timedelta(days=1), "prof",
                      questoes=[f"T-9-MT-D1-{i}" for i in range(5)])


def test_rotulo_do_ano_avaliado():
    assert anos.ano_avaliado("5º Ano B") == "5º ano" and anos.ano_avaliado("") == "9º ano"


def test_pedido_usa_a_banda_do_ano(monkeypatch):
    """D2: a estação 1 do 5º ano em MT vai dos níveis 1 a 2 (no 9º, 0 a 1); ano sem banda não monta caderno."""
    from deeptutor.edutrilha.banco_questoes import pedido, repositorio as banco_rep

    pedidos = []

    def candidatas(**kw):
        pedidos.append(kw)
        return []

    monkeypatch.setattr(banco_rep, "candidatas", candidatas)
    for ano, faixa in (("5º ano", (1, 2)), ("9º ano", (0, 1))):
        pedidos.clear()
        assert pedido.montar(professor_id=None, turma_id="t", componente="MT", faixa="1", frageis=[],
                             mensagem="10 questões", ano=ano) == ""
        assert (pedidos[0]["ano_avaliado"], pedidos[0]["nivel_min"], pedidos[0]["nivel_max"]) == (ano, *faixa)
    pedidos.clear()
    assert pedido.montar(professor_id=None, turma_id="t", componente="MT", faixa="1", frageis=[],
                         mensagem="10 questões", ano="4º ano") == "" and pedidos == []


def test_selecao_aceita_componente_sem_faixa_e_o_parceiro_vem_do_mapa(monkeypatch):
    """D3: turma sem estação manda só o componente; o de/para acha o parceiro pelo (componente, ano)."""
    from deeptutor.edutrilha.contexto import parceiro
    from deeptutor.edutrilha.contexto.selecao import Selecao
    from deeptutor.edutrilha.ficha.modelos import Turma

    tid = "11111111-1111-1111-1111-111111111111"
    s = Selecao.de_dict({"turma_id": tid, "componente": "mt"})
    assert (s.turma_id, s.componente, s.faixa, s.tem_estacao) == (tid, "MT", None, False)
    assert Selecao.de_dict({"turma_id": tid, "componente": "MT", "faixa": "x"}).componente is None  # faixa inválida
    monkeypatch.setattr(parceiro, "_mapa", lambda: {("MT", "4"): "parceiro-mt-4"})

    class Ficha:
        turmas = (Turma(turma_id=tid, nome="4º A", etapa="EF", ano_escolar="4º ano", escola_id="e", tipo_vinculo="ESP",
                        faixas=()),)

    assert parceiro.parceiro_da_selecao(Ficha(), s) == "parceiro-mt-4"
    assert parceiro.parceiro_da_selecao(Ficha(), Selecao(tid)) is None  # sem componente, sem especialista


# --- uso do professor (R6, D7, P5) -------------------------------------------------------------------------------


@pytest.fixture
def gravados(monkeypatch):
    from contextlib import contextmanager

    from deeptutor.edutrilha.pratica import banco
    from deeptutor.edutrilha.uso import registrar as uso

    linhas: list[tuple] = []

    class Cur:
        def execute(self, sql, args):
            linhas.append(args)

    @contextmanager
    def cursor():
        yield Cur()

    monkeypatch.setattr(banco, "cursor", cursor)
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"ano_escolar": "4º ano"})
    uso.esquecer()
    yield linhas
    uso.esquecer()


def test_cada_acao_grava_uma_linha_com_ano_e_tipo(gravados):
    from deeptutor.edutrilha.uso.registrar import registrar

    for acao in ("conteudo", "folha", "quiz", "pratica"):
        assert registrar(acao, conta="edu_x", turma_id="t")
    assert len(gravados) == 4
    assert all(l[3] == "4º ano" and l[4] == "leve" for l in gravados)
    assert registrar("folha", professor_id="abc") and gravados[-1][0] == "edu_abc"  # conta pelo id do EduTrilha


def test_conversa_conta_uma_vez_por_dia_e_turma(gravados):
    from datetime import date

    from deeptutor.edutrilha.uso.registrar import registrar

    for _ in range(5):
        registrar("conversa", conta="edu_x", turma_id="t", hoje=date(2027, 3, 1))
    registrar("conversa", conta="edu_x", turma_id="t", hoje=date(2027, 3, 2))
    registrar("conversa", conta="edu_x", turma_id="u", hoje=date(2027, 3, 2))
    assert len(gravados) == 3


def test_registro_falha_aberta_e_recusa_o_que_nao_conhece(monkeypatch, gravados):
    from deeptutor.edutrilha.pratica import banco
    from deeptutor.edutrilha.uso.registrar import registrar

    assert not registrar("apagar", conta="edu_x") and not registrar("quiz") and gravados == []

    def quebra():
        raise RuntimeError("fora do ar")

    monkeypatch.setattr(banco, "cursor", quebra)
    assert registrar("quiz", conta="edu_x", turma_id="t") is False  # não levanta


def test_uso_por_ano_monta_uma_linha_por_ano_na_ordem_dos_tipos():
    from deeptutor.edutrilha.uso import por_ano

    feito = por_ano.montar([
        {"ano_escolar": "4º ano", "tipo_ano": "leve", "acao": "quiz", "vezes": 2, "professores_do_ano": 1,
         "professores_total": 3},
        {"ano_escolar": "5º ano", "tipo_ano": "prova", "acao": "folha", "vezes": 5, "professores_do_ano": 2,
         "professores_total": 3},
        {"ano_escolar": "", "tipo_ano": None, "acao": "conteudo", "vezes": 1, "professores_do_ano": 1,
         "professores_total": 3},
    ])
    assert feito["professores"] == 3
    assert [a["ano"] for a in feito["anos"]] == ["5º ano", "4º ano", "sem turma"]
    assert feito["anos"][0]["folha"] == 5 and feito["anos"][1]["quiz"] == 2 and feito["anos"][1]["folha"] == 0
    assert por_ano.montar([]) == {"dias": 30, "professores": 0, "anos": []}


def test_mapa_tem_o_5_ano_e_as_almas_geradas_existem():
    """R1/R7: MT e LP do 5º no de/para; almas geradas com o aviso de versão preliminar."""
    from pathlib import Path

    from deeptutor.edutrilha.contexto import parceiro

    parceiro._mapa.cache_clear()
    mapa = parceiro._mapa()
    assert mapa[("MT", "5")] == "parceiro-de-matem-tica-5-ano"
    assert mapa[("LP", "5")] == "parceiro-de-l-ngua-portuguesa-5-ano"
    raiz = Path(__file__).resolve().parents[2] / "especialistas" / "almas" / "geradas"
    for nome in ("matematica-5ano.md", "lingua-portuguesa-5ano.md"):
        texto = (raiz / nome).read_text(encoding="utf-8")
        assert "Versão preliminar, ainda não validada" in texto and "{{" not in texto and "5º ano" in texto
        assert "9º" not in texto


# --- Entrega 5, tarefa 23: nível do aluno no ano leve (D5, P3) ---------------------------------------------------


def test_nivel_do_aluno_cortes_e_minimo():
    from deeptutor.edutrilha.pratica import nivel_leve

    assert nivel_leve.nivel_do_aluno([True] * 9) is None  # menos de 10: sem nível
    assert nivel_leve.nivel_do_aluno([True] * 4 + [False] * 6) == "apoio"  # 40%
    assert nivel_leve.nivel_do_aluno([True] * 5 + [False] * 5) == "caminho"  # 50%
    assert nivel_leve.nivel_do_aluno([True] * 15 + [False] * 5) == "caminho"  # 75%
    assert nivel_leve.nivel_do_aluno([True] * 16 + [False] * 4) == "avancando"  # 80%
    # Só as 20 mais recentes contam (a lista vem da mais recente).
    assert nivel_leve.nivel_do_aluno([True] * 20 + [False] * 30) == "avancando"


def test_nivel_vira_nivel_de_questao_e_contagem():
    from deeptutor.edutrilha.pratica import nivel_leve

    assert nivel_leve.niveis_da_questao("apoio") == frozenset({1})
    assert nivel_leve.niveis_da_questao("avancando") == frozenset({3})
    assert nivel_leve.niveis_da_questao(None) == frozenset()
    assert nivel_leve.contagem([[True] * 12, [False] * 12, [True] * 3]) == {
        "apoio": 1, "caminho": 0, "avancando": 1, "sem_nivel": 1}


def test_proxima_do_ano_leve_comeca_pelo_nivel_do_aluno(monkeypatch):
    """P3: no ano leve, o aluno "precisa de apoio" recebe primeiro questão de nível 1; sem nível, a ordem não muda."""
    qs = [replace(_q(i, "4º ano"), nivel=n) for i, n in ((1, 3), (2, 2), (3, 1))]
    questoes.BANCO.carregar(qs)
    monkeypatch.setattr(repositorio, "turma", lambda tid: {"turma_id": tid, "ano_escolar": "4º ano"})
    monkeypatch.setattr(repositorio, "liberacoes", lambda tid, cache=True: [
        {"id": "l", "componente": "MT", "descritor": None, "por_estacao": False}])
    monkeypatch.setattr(repositorio, "historico", lambda eid: {})
    respostas = {"acertos": [False] * 12}
    monkeypatch.setattr(repositorio, "ultimas_respostas", lambda eid, comp, n=20: respostas["acertos"])
    aluno = Aluno(estudante_id="e", turma_id="t4", codigo_id="c", sessao_id="s", vence=0)
    import asyncio

    try:
        r = asyncio.run(api_aluno.proxima(componente="MT", descritor=None, pular=None, aluno=aluno))
        nivel_da = {questoes.BANCO.pelo_id(q.id).chave: q.nivel for q in qs}
        assert nivel_da[r["questao"]["questao"]] == 1
        respostas["acertos"] = [True] * 12
        r = asyncio.run(api_aluno.proxima(componente="MT", descritor=None, pular=None, aluno=aluno))
        assert nivel_da[r["questao"]["questao"]] == 3
        assert api_aluno._niveis_do_ano_leve(aluno, None) == frozenset()
    finally:
        questoes.BANCO.esquecer()


def test_niveis_so_no_ano_leve(monkeypatch):
    from deeptutor.edutrilha.pratica import api_professor
    from deeptutor.edutrilha.pratica.repositorio import AlunoDaTurma

    monkeypatch.setattr(repositorio, "alunos_da_turma", lambda tid: [AlunoDaTurma("a", "A"), AlunoDaTurma("b", "B"),
                                                                     AlunoDaTurma("c", "C")])
    monkeypatch.setattr(repositorio, "ultimas_respostas_da_turma", lambda tid, comp, n=20: {
        "a": [True] * 12, "b": [False] * 3, "saiu": [True] * 12} if comp == "MT" else {})
    r = api_professor._niveis_da_turma("t", {"ano_escolar": "4º ano"})
    assert r["MT"] == {"apoio": 0, "caminho": 0, "avancando": 1, "sem_nivel": 2}
    assert r["LP"] == {"apoio": 0, "caminho": 0, "avancando": 0, "sem_nivel": 3}
    assert api_professor._niveis_da_turma("t", {"ano_escolar": "5º ano"}) is None


def test_anos_leves_tem_alma_leve_mapa_e_20_quinzenas():
    """Tarefa 25 (4º, 3º, 8º, 7º e 6º ano): alma do modelo leve, entrada no mapa e 20 quinzenas com os 3 níveis."""
    from pathlib import Path

    from deeptutor.edutrilha.contexto import parceiro
    from deeptutor.edutrilha.quinzena import modelo

    parceiro._mapa.cache_clear()
    mapa = parceiro._mapa()
    assert mapa[("MT", "4")] == "parceiro-de-matem-tica-4-ano"
    assert mapa[("LP", "4")] == "parceiro-de-l-ngua-portuguesa-4-ano"
    assert mapa[("MT", "3")] == "parceiro-de-matem-tica-3-ano"
    assert mapa[("LP", "3")] == "parceiro-de-l-ngua-portuguesa-3-ano"
    assert mapa[("MT", "8")] == "parceiro-de-matem-tica-8-ano"
    assert mapa[("LP", "8")] == "parceiro-de-l-ngua-portuguesa-8-ano"
    assert mapa[("MT", "7")] == "parceiro-de-matem-tica-7-ano"
    assert mapa[("LP", "7")] == "parceiro-de-l-ngua-portuguesa-7-ano"
    assert mapa[("MT", "6")] == "parceiro-de-matem-tica-6-ano"
    assert mapa[("LP", "6")] == "parceiro-de-l-ngua-portuguesa-6-ano"
    raiz = Path(__file__).resolve().parents[2] / "especialistas" / "almas" / "geradas"
    for nome, sigla in (("mt-4ano.md", "MT"), ("lp-4ano.md", "LP"), ("mt-3ano.md", "MT"), ("lp-3ano.md", "LP"), ("mt-8ano.md", "MT"), ("lp-8ano.md", "LP"),
                        ("mt-7ano.md", "MT"), ("lp-7ano.md", "LP"), ("mt-6ano.md", "MT"), ("lp-6ano.md", "LP")):
        texto = (raiz / nome).read_text(encoding="utf-8")
        assert "Versão preliminar, ainda não validada" in texto and "{{" not in texto
        assert "Precisa de apoio" in texto and "estações" in texto  # explica que não há estações
        assert "<!-- bloco:fonte" in texto and f"`{sigla}`" in texto
        qs = modelo.carregar(nome.removesuffix(".md"))
        assert [q["numero"] for q in qs] == list(range(1, 21))
        assert all(set(q["atividade_por_nivel"]) == {"apoio", "caminho", "avancando"} for q in qs)
        assert all(q["habilidade"].startswith(f"EF") for q in qs)


def test_anos_de_conteudo_tem_alma_de_conteudo_mapa_e_20_quinzenas_so_da_turma():
    """Tarefa 28 (1º e 2º ano, R5): alma do modelo de conteúdo, entrada no mapa e 20 quinzenas só com 'Turma', sem questões."""
    from pathlib import Path

    from deeptutor.edutrilha.contexto import parceiro
    from deeptutor.edutrilha.quinzena import modelo

    parceiro._mapa.cache_clear()
    mapa = parceiro._mapa()
    for ano in ("1", "2"):
        assert mapa[("MT", ano)] == f"parceiro-de-matem-tica-{ano}-ano"
        assert mapa[("LP", ano)] == f"parceiro-de-l-ngua-portuguesa-{ano}-ano"
    raiz = Path(__file__).resolve().parents[2] / "especialistas" / "almas" / "geradas"
    for nome in ("mt-1ano", "lp-1ano", "mt-2ano", "lp-2ano"):
        texto = (raiz / f"{nome}.md").read_text(encoding="utf-8")
        assert "Versão preliminar, ainda não validada" in texto and "{{" not in texto
        assert "ano de conteúdo" in texto and "Não anexe a ferramenta `banco_questoes`" in texto
        assert "<!-- bloco:fonte" in texto and "## Folha do aluno" in texto
        assert "Precisa de apoio" not in texto  # sem os níveis do ano leve
        qs = modelo.carregar(nome)
        assert [q["numero"] for q in qs] == list(range(1, 21))
        assert all(set(q["atividade_por_nivel"]) == {"turma"} and q["questoes"] == [] for q in qs)
        assert all(q["habilidade"].startswith("EF") for q in qs)

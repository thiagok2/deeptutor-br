"""Dados do Painel do professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D5, tarefa 8)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from deeptutor.edutrilha.ficha.modelos import Escola, Ficha, Turma
from deeptutor.edutrilha.painel import professor
from deeptutor.edutrilha.papel import DOCENTE, GESTOR_ESCOLAR, Papel
from tests.multi_user.test_edutrilha_cota_api import _admin
from tests.multi_user.test_edutrilha_home_do_docente import _professor
from tests.multi_user.test_edutrilha_login import tutor  # noqa: F401
from tests.multi_user.test_edutrilha_politica_docente import catalogo  # noqa: F401

BASE = "/api/edutrilha/painel/professor"
MAPA = {("MT", "9"): "mt9", ("LP", "9"): "lp9", ("MT", "5"): "mt5", ("LP", "5"): "lp5", ("MT", "1"): "mt1"}
TODOS = professor.Especialistas(MAPA, frozenset(MAPA.values()))
NOMES_DE_PESSOA = {"nome_exibicao", "professor", "pessoa", "aluno", "alunos", "estudante", "nome_completo", "full_name"}


def _turma(tid, ano, escola="e1", nome=None, etapa="ENSINO_FUNDAMENTAL"):
    return Turma(turma_id=tid, nome=nome or f"{ano} {tid}", etapa=etapa, ano_escolar=ano, escola_id=escola)


def _ficha(*turmas):
    return Ficha(
        professor_id="p1",
        nome_exibicao="Maria Silva",
        escolas=(Escola("e1", "EM Alfa"), Escola("e2", "EM Beta")),
        turmas=turmas,
    )


def test_anos_agrupados_e_em_ordem():
    ficha = _ficha(_turma("t1", "9º ano"), _turma("t2", "5º ano", "e2"), _turma("t3", "9º ano"), _turma("t4", "1ª série"))
    anos = professor.anos_das_turmas(ficha, TODOS)
    assert [a["ano"] for a in anos] == ["5", "9", "1S"]
    nono = anos[1]
    assert nono["rotulo"] == "9º ano"
    assert [t["turma_id"] for t in nono["turmas"]] == ["t1", "t3"]  # duas turmas no mesmo ano: o ano aparece uma vez
    assert nono["turmas"][0]["escola"] == "EM Alfa"
    assert nono["especialistas"] == {"MT": True, "LP": True}
    assert anos[0]["turmas"][0]["escola"] == "EM Beta"


def test_ano_sem_especialista():
    ficha = _ficha(_turma("t1", "1º ano"), _turma("t2", "1ª série"), _turma("t3", "", etapa="EDUCACAO_INFANTIL", nome="Pré A"))
    anos = {a["ano"]: a for a in professor.anos_das_turmas(ficha, TODOS)}
    assert anos["1"]["especialistas"] == {"MT": True, "LP": False}  # só MT no mapa
    assert anos["1S"]["especialistas"] == {"MT": False, "LP": False}  # médio: sem especialista
    assert anos[""]["especialistas"] == {"MT": False, "LP": False}
    assert anos[""]["rotulo"] == "Outras turmas"


def test_especialista_no_mapa_mas_nao_atribuido():
    so_mt = professor.Especialistas(MAPA, frozenset({"mt9"}))
    (nono,) = professor.anos_das_turmas(_ficha(_turma("t1", "9º ano")), so_mt)
    assert nono["especialistas"] == {"MT": True, "LP": False}


def test_sem_turma():
    assert professor.anos_das_turmas(None, TODOS) == []
    assert professor.anos_das_turmas(_ficha(), TODOS) == []


def test_muitas_turmas_no_ano_corta_e_conta():
    turmas = [_turma(f"t{i}", "9º ano") for i in range(professor.TURMAS_POR_ANO + 5)]
    (nono,) = professor.anos_das_turmas(_ficha(*turmas), TODOS)
    assert len(nono["turmas"]) == professor.TURMAS_POR_ANO
    assert nono["turmas_total"] == professor.TURMAS_POR_ANO + 5


def _sem_nome_de_pessoa(valor):
    if isinstance(valor, dict):
        assert not (set(valor) & NOMES_DE_PESSOA), set(valor) & NOMES_DE_PESSOA
        for v in valor.values():
            _sem_nome_de_pessoa(v)
    elif isinstance(valor, list):
        for v in valor:
            _sem_nome_de_pessoa(v)
    else:
        assert "Maria Silva" not in str(valor)


@pytest.fixture
def mundo(monkeypatch):
    from deeptutor.edutrilha import catalogo as catalogo_mod, papel as papel_mod
    from deeptutor.edutrilha.livros import publicacao

    estado = {"ficha": _ficha(_turma("t1", "9º ano"), _turma("t2", "5º ano")), "normas": "normas-maceio", "livros": ("a", "b")}
    monkeypatch.setattr(papel_mod, "alcance", lambda papel: estado["ficha"])
    monkeypatch.setattr(papel_mod, "ve_turmas", lambda papel: True)
    monkeypatch.setattr(professor, "_especialistas", lambda: TODOS)
    monkeypatch.setattr(catalogo_mod, "normas_da_rede", lambda papel: estado["normas"])

    class _Perm:
        def __init__(self, livros):
            self.books = livros

    def permissao(perfil):
        if estado["livros"] is None:
            raise OSError("sem acervo")
        return _Perm(estado["livros"])

    monkeypatch.setattr(publicacao, "permissao_para", permissao)
    return estado


def test_resumo_completo_sem_nome_de_pessoa(mundo):
    r = professor.resumo(Papel(DOCENTE, "c1", "DOCENTE"))
    assert r["tem_turma"] is True and r["pedagogico"] is True and r["livros"] == 2
    assert [a["ano"] for a in r["anos"]] == ["5", "9"]
    _sem_nome_de_pessoa(r)


def test_resumo_sem_turma_sem_normas_sem_livros(mundo):
    mundo.update(ficha=None, normas=None, livros=None)
    r = professor.resumo(Papel(GESTOR_ESCOLAR, "c1", "GESTOR_ESCOLAR"))
    assert r == {"tem_turma": False, "anos": [], "pedagogico": False, "livros": None}


def test_rota_do_docente(tutor, catalogo, mundo):  # noqa: F811
    r = _professor(tutor).get(BASE)
    assert r.status_code == 200
    assert r.json()["tem_turma"] is True and r.json()["livros"] == 2


def test_rota_recusa_admin_na_propria_tela(tutor):  # noqa: F811
    assert _admin().get(BASE).status_code == 403


def test_rota_no_manifesto_do_painel():
    manifesto = json.loads(Path("deeptutor/modules/manifests/server.json").read_text(encoding="utf-8"))
    rotas = {r["reference"]: r.get("options", {}).get("prefix") for r in manifesto["routes"]}
    assert rotas["deeptutor.edutrilha.painel.api:router"] == "/api/edutrilha/painel"

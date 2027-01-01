"""Equipe e cota com todos os professores do EduTrilha (spec 20261231-1710)."""

from __future__ import annotations

import re

import pytest

from deeptutor.edutrilha.ficha import equipe, fonte


@pytest.fixture(autouse=True)
def _sem_cache():
    equipe.limpar_cache()
    yield
    equipe.limpar_cache()


def _linha(pid, nome, funcao, escola="e1", escola_nome="E1", rede="r1", rede_nome="Rede 1"):
    return {
        "professor_id": pid,
        "nome_exibicao": nome,
        "funcao": funcao,
        "escola_id": escola,
        "escola_nome": escola_nome,
        "rede_id": rede,
        "rede_nome": rede_nome,
    }


# --- tarefa 1: equipe.py (D1) ---------------------------------------------------------------------------------------


def test_agrupa_funcoes_e_escolas_por_pessoa():
    pessoas = equipe.agrupar(
        [
            _linha("p1", "Ana", "DOCENTE", "e1", "E1"),
            _linha("p1", "Ana", "GESTOR_ESCOLAR", "e2", "E2"),
            _linha("p1", "Ana", "DOCENTE", "e1", "E1"),
            _linha("p2", "Beto", "DOCENTE"),
        ]
    )
    ana = next(p for p in pessoas if p.professor_id == "p1")
    assert ana.funcoes == ("DOCENTE", "GESTOR_ESCOLAR") and ana.funcao == "GESTOR_ESCOLAR"
    assert [e.escola_id for e in ana.escolas] == ["e1", "e2"]
    assert len(pessoas) == 2


def test_filtra_pela_rede_e_admin_sem_filtro(monkeypatch):
    chamadas = []

    def consultar(sql, argumentos=()):
        chamadas.append((sql, argumentos))
        return [_linha("p1", "Ana", "DOCENTE")]

    monkeypatch.setattr(fonte, "consultar", consultar)
    assert len(equipe.pessoas_da_equipe({"r1"}, agora=1.0)) == 1
    sql, args = chamadas[-1]
    assert "rede_id::text = ANY(%s)" in sql and args == (list(equipe.FUNCOES_DA_EQUIPE), ["r1"])
    equipe.pessoas_da_equipe(None, agora=1.0)
    sql, args = chamadas[-1]
    assert "rede_id" not in sql.split("WHERE")[1] and args == (list(equipe.FUNCOES_DA_EQUIPE),)


def test_gestor_sem_rede_conhecida_nao_ve_ninguem(monkeypatch):
    monkeypatch.setattr(fonte, "consultar", lambda *a: pytest.fail("não deve consultar"))
    assert equipe.pessoas_da_equipe(set()) == []


def test_cache_de_5_min_e_reserva_quando_o_banco_cai(monkeypatch):
    respostas = [[_linha("p1", "Ana", "DOCENTE")], None]
    chamadas = []

    def consultar(sql, argumentos=()):
        chamadas.append(1)
        return respostas[len(chamadas) - 1]

    monkeypatch.setattr(fonte, "consultar", consultar)
    assert len(equipe.pessoas_da_equipe({"r1"}, agora=0.0)) == 1
    assert len(equipe.pessoas_da_equipe({"r1"}, agora=200.0)) == 1 and len(chamadas) == 1  # do cache
    assert len(equipe.pessoas_da_equipe({"r1"}, agora=400.0)) == 1 and len(chamadas) == 2  # banco fora: reserva


def test_sem_conexao_e_sem_nada_guardado_devolve_none(monkeypatch):
    monkeypatch.setattr(fonte, "consultar", lambda *a: None)
    assert equipe.pessoas_da_equipe({"r1"}) is None


def test_sql_so_pede_colunas_sem_dado_sensivel():
    sql = equipe.sql_da_equipe(True).lower()
    assert "tutor_leitura.professor_escolas" in sql
    for proibido in ("cpf", "email", "e_mail", "telefone", "celular", "estudante", "aluno"):
        assert not re.search(rf"\b{proibido}", sql), proibido


# --- tarefa 2: GET /usuarios junta equipe e contas (D2) ---------------------------------------------------------------

from tests.multi_user.test_edutrilha_cota_api import _admin  # noqa: E402
from tests.multi_user.test_edutrilha_login import tutor  # noqa: E402,F401

from deeptutor.edutrilha import ficha as ficha_mod  # noqa: E402
from deeptutor.edutrilha.ficha.modelos import Escola  # noqa: E402

BASE = "/api/edutrilha"
AGORA = 1_800_000_000.0
DIA = 86400.0


def _pessoa(pid, nome, funcao="DOCENTE", rede="r1"):
    return equipe.PessoaDaEquipe(pid, nome, (funcao,), (Escola("e1", "Escola Um", funcao, rede, "Rede Municipal de Maceió"),))


def _montar(monkeypatch, *, pessoas, contas, ultimos, admin=True, redes=None):
    from types import SimpleNamespace

    from deeptutor.edutrilha.ficha import api as rotas

    ator = SimpleNamespace(id="ator", is_admin=admin, username="ator")
    pedidas = []

    def pessoas_da_equipe(r, agora=None):
        pedidas.append(r)
        return pessoas

    monkeypatch.setattr(rotas, "_quem", lambda: (ator, None if admin else "GESTOR_REDE"))
    monkeypatch.setattr(rotas, "_contas", lambda: contas)
    monkeypatch.setattr(rotas, "_redes_permitidas", lambda u: redes)
    monkeypatch.setattr(equipe, "pessoas_da_equipe", pessoas_da_equipe)
    monkeypatch.setattr(rotas, "_ultimo_uso", lambda cid: ultimos.get(cid))
    monkeypatch.setattr(rotas, "_uso", lambda uid, perfil: {"janela_pct": 10, "semana_pct": 5, "bloqueado": False})
    monkeypatch.setattr(rotas.time, "time", lambda: AGORA)
    monkeypatch.setattr(
        ficha_mod,
        "escolas_dos_professores",
        lambda ids, agora=None: {i: (Escola("e9", "Secretaria", "", "r1", "Rede Municipal de Maceió"),) for i in ids},
    )
    return _admin(), pedidas


CONTAS = [
    ("ana", {"id": "ua", "edutrilha_id": "pa", "full_name": "Ana Lima", "cpf": "111", "created_at": "2026-12-01T10:00:00+00:00"}),
    ("bia", {"id": "ub", "edutrilha_id": "pb", "full_name": "Bia Souza", "cpf": "222", "created_at": "2026-12-20T10:00:00+00:00"}),
    ("caio", {"id": "uc", "edutrilha_id": "pc", "full_name": "Caio Melo", "cpf": "333", "created_at": "2026-12-25T10:00:00+00:00"}),
    ("gil", {"id": "ug", "edutrilha_id": "pg", "full_name": "Gil Secretário", "edutrilha_role": "GESTOR_REDE", "created_at": "2026-12-02T10:00:00+00:00"}),
]
PESSOAS = [
    _pessoa("pa", "Ana L."),
    _pessoa("pb", "Bia S."),
    _pessoa("pc", "Caio M.", "GESTOR_ESCOLAR"),
    _pessoa("px", "Xavier Nunes"),
    _pessoa("pd", "Dora Alves"),
]
ULTIMOS = {"ua": AGORA - 10 * DIA, "ub": AGORA - 1 * DIA}


def test_lista_junta_equipe_e_contas_em_ordem(tutor, monkeypatch):  # noqa: F811
    api, _ = _montar(monkeypatch, pessoas=PESSOAS, contas=CONTAS, ultimos=ULTIMOS)
    r = api.get(f"{BASE}/usuarios").json()
    assert r["integracao"] is True
    nomes = [i["nome"] for i in r["itens"]]
    # usou (mais recente primeiro) → entrou (entrada mais recente primeiro) → não entrou (alfabética)
    assert nomes == ["Bia Souza", "Ana Lima", "Caio Melo", "Gil Secretário", "Dora Alves", "Xavier Nunes"]
    assert [i["situacao"] for i in r["itens"]] == ["usou", "usou", "entrou", "entrou", "nao_entrou", "nao_entrou"]
    assert r["resumo"] == {"pessoas": 6, "acessaram": 4, "usaram_7_dias": 1}
    bia = r["itens"][0]
    assert bia["conta"] is True and bia["id"] == "ub" and bia["cpf"] == "222" and bia["uso"]["semana_pct"] == 5
    assert bia["ultimo_uso"].startswith("20") and bia["entrou_em"].startswith("2026-12-20")
    dora = r["itens"][4]
    assert dora == {
        "id": "et:pd", "nome": "Dora Alves", "perfil": "DOCENTE", "escola": "Escola Um",
        "rede": "Rede Municipal de Maceió", "outras_escolas": 0, "conta": False, "situacao": "nao_entrou",
        "ultimo_uso": None, "entrou_em": None, "uso": None,
    }  # sem uso, sem CPF, sem ação
    assert next(i for i in r["itens"] if i["nome"] == "Caio Melo")["perfil"] == "GESTOR_ESCOLAR"
    assert next(i for i in r["itens"] if i["nome"] == "Gil Secretário")["escola"] == "Secretaria"  # conta fora da view


def test_filtro_de_acesso_e_resumo_antes_do_filtro(tutor, monkeypatch):  # noqa: F811
    api, _ = _montar(monkeypatch, pessoas=PESSOAS, contas=CONTAS, ultimos=ULTIMOS)
    acessaram = api.get(f"{BASE}/usuarios", params={"acesso": "acessaram"}).json()
    assert acessaram["total"] == 4 and acessaram["resumo"]["pessoas"] == 6
    nao = api.get(f"{BASE}/usuarios", params={"acesso": "nao_entraram"}).json()
    assert [i["nome"] for i in nao["itens"]] == ["Dora Alves", "Xavier Nunes"]
    busca = api.get(f"{BASE}/usuarios", params={"q": "xavier"}).json()
    assert busca["total"] == 1 and busca["resumo"] == {"pessoas": 1, "acessaram": 0, "usaram_7_dias": 0}
    assert api.get(f"{BASE}/usuarios", params={"acesso": "outro"}).status_code == 422


def test_gestor_da_rede_pede_so_as_proprias_redes_e_nao_ve_cpf(tutor, monkeypatch):  # noqa: F811
    api, pedidas = _montar(monkeypatch, pessoas=PESSOAS[:2], contas=CONTAS[:2], ultimos=ULTIMOS, admin=False, redes={"r1"})
    r = api.get(f"{BASE}/usuarios").json()
    assert pedidas == [{"r1"}]
    assert r["administrador"] is False and all("cpf" not in i for i in r["itens"])


def test_sem_edutrilha_lista_so_as_contas_como_antes(tutor, monkeypatch):  # noqa: F811
    api, _ = _montar(monkeypatch, pessoas=None, contas=CONTAS[:2], ultimos=ULTIMOS)
    r = api.get(f"{BASE}/usuarios").json()
    assert [i["nome"] for i in r["itens"]] == ["Bia Souza", "Ana Lima"]
    assert r["resumo"] == {"pessoas": 2, "acessaram": 2, "usaram_7_dias": 1}


def test_gestor_da_rede_alcanca_a_rede_do_vinculo_mesmo_sem_escola_na_ficha(monkeypatch):
    """O secretário não tem escola na ficha: a rede vem do vínculo (a mesma fonte do painel do gestor)."""
    from types import SimpleNamespace

    from deeptutor.edutrilha import catalogo
    from deeptutor.edutrilha.ficha import api as rotas

    monkeypatch.setattr(catalogo, "redes_do_papel", lambda papel, agora=None: [SimpleNamespace(rede_id="r1", rede_nome="Rede 1")])
    assert rotas._redes_permitidas(SimpleNamespace(id="g", is_admin=False)) == {"r1"}

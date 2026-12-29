"""Spec 20261228-2203 (caderno do banco nos anos leves)."""

import ast
from pathlib import Path

from deeptutor.edutrilha.banco_questoes import leve


def test_habilidades_da_mensagem_filtra_componente_e_mantem_ordem():
    msg = "Faça questões de EF07MA13 e ef07ma02, e também EF07LP01; de novo EF07MA13."
    assert leve.habilidades_da_mensagem(msg, "MT") == ["EF07MA13", "EF07MA02"]
    assert leve.habilidades_da_mensagem(msg, "LP") == ["EF07LP01"]
    assert leve.habilidades_da_mensagem("faça 8 questões", "MT") == []


def test_codigos_de_bloco():
    msg = "EF15LP03, EF35LP04, EF69LP05, EF67LP06, EF89LP07, EF12LP01"
    assert leve.habilidades_da_mensagem(msg, "LP") == ["EF15LP03", "EF35LP04", "EF69LP05", "EF67LP06", "EF89LP07"]  # no máximo 5


def test_habilidades_da_quinzena_inclui_as_juntas():
    q = {"habilidade": "EF35LP05. Inferir o sentido de palavras pelo contexto. (Junto: EF04LP03, dicionário.)"}
    assert leve.habilidades_da_quinzena(q, "LP") == ["EF35LP05", "EF04LP03"]
    assert leve.habilidades_da_quinzena(None, "LP") == []
    assert leve.habilidades_da_quinzena({"habilidade": "EF06MA03 e EF06MA04."}, "MT") == ["EF06MA03", "EF06MA04"]


def test_nivel_da_mensagem():
    assert leve.nivel_da_mensagem("8 questões para quem precisa de apoio") == "apoio"
    assert leve.nivel_da_mensagem("questões mais fáceis") == "apoio"
    assert leve.nivel_da_mensagem("para os alunos com dificuldade") == "apoio"
    assert leve.nivel_da_mensagem("questões mais difíceis") == "avancando"
    assert leve.nivel_da_mensagem("um desafio para os avançados") == "avancando"
    assert leve.nivel_da_mensagem("para quem está no caminho") == "caminho"
    assert leve.nivel_da_mensagem("faça 10 questões sobre frações") is None


def test_cotas_sem_nivel_seguem_3_3_2():
    assert leve.cotas(10) == {1: 4, 2: 4, 3: 2}
    assert leve.cotas(8) == {1: 3, 2: 3, 3: 2}
    assert leve.cotas(5) == {1: 2, 2: 2, 3: 1}
    assert leve.cotas(4) == {1: 2, 2: 1, 3: 1}
    assert leve.cotas(3) == {1: 1, 2: 1, 3: 1}
    for q in range(0, 31):
        c = leve.cotas(q)
        assert sum(c.values()) == q
        if q >= 3:
            assert all(c[n] >= 1 for n in (1, 2, 3))


def test_cotas_com_nivel_pedido():
    assert leve.cotas(8, "apoio") == {1: 8}
    assert leve.cotas(6, "avancando") == {3: 6}


def test_nomes_dos_niveis():
    assert leve.NOME_DO_NUMERO == {1: "Precisa de apoio", 2: "No caminho", 3: "Avançando"}


def test_sem_cliente_de_llm():
    arvore = ast.parse(Path(leve.__file__).read_text(encoding="utf-8"))
    nomes = {a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
    nomes |= {n.module or "" for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)}
    assert not any(x for x in nomes if "llm" in x or "openai" in x or "anthropic" in x)


# ---- tarefa 2: escolha das questões (repositório falso) ----
from types import SimpleNamespace

from deeptutor.edutrilha.banco_questoes import pedido, repositorio


def _banco(itens):
    """itens: (id, habilidade, nivel, figura?). Imita repositorio.candidatas (filtros e ordem estável)."""
    qs = [SimpleNamespace(id=i, descritor_codigo=h, nivel=n, figura_svg=("<svg/>" if f else None), semente_id=None,
                          enunciado=f"Enunciado {i}", componente="MT", ano_avaliado="7º ano") for i, h, n, f in itens]

    def candidatas(*, componente, ano_avaliado, descritores=None, nivel_min=None, nivel_max=None, excluir_ids=None,
                   limite=300, so_figura=False):
        return [q for q in qs if q.componente == componente and q.ano_avaliado == ano_avaliado
                and (not descritores or q.descritor_codigo in descritores)
                and (nivel_min is None or q.nivel >= nivel_min) and (nivel_max is None or q.nivel <= nivel_max)
                and q.id not in (excluir_ids or [])]
    return candidatas


QUINZENAS = [{"numero": 1, "habilidade": "EF07MA01. Múltiplos."}, {"numero": 2, "habilidade": "EF07MA02. Porcentagem."},
             {"numero": 3, "habilidade": "EF07MA03. Inteiros."}]


def _cheio(hab, n_por_nivel=4, figura_no_3=False):
    return [(f"{hab}-{n}{k}", hab, n, figura_no_3 and n == 3 and k == 0) for n in (1, 2, 3) for k in range(n_por_nivel)]


def test_quinzena_da_vez_e_cotas(monkeypatch):
    monkeypatch.setattr(repositorio, "candidatas", _banco(_cheio("EF07MA02") + _cheio("EF07MA01") + _cheio("EF07MA03")))
    qs, r = pedido.escolher_leve(componente="MT", ano="7º ano", mensagem="faça 8 questões", quinzenas=QUINZENAS, indice=1)
    assert r["origem"] == "quinzena" and r["quinzena"] == 2 and r["habilidades"] == ["EF07MA02"]
    assert [q.nivel for q in qs] == [1, 1, 1, 2, 2, 2, 3, 3]  # ordem por nível, 3/3/2
    assert {q.descritor_codigo for q in qs} == {"EF07MA02"} and r["vizinhas_usadas"] == [] and r["falta"] == 0
    assert len({q.id for q in qs}) == len(qs)


def test_completa_com_vizinhas_sem_mudar_de_nivel(monkeypatch):
    pouco = [("A1", "EF07MA02", 1, False), ("A2", "EF07MA02", 2, False)]
    monkeypatch.setattr(repositorio, "candidatas", _banco(pouco + _cheio("EF07MA01", 2) + _cheio("EF07MA03", 2)))
    qs, r = pedido.escolher_leve(componente="MT", ano="7º ano", mensagem="faça 8 questões", quinzenas=QUINZENAS, indice=1)
    assert r["por_nivel"] == {1: 3, 2: 3, 3: 2} and r["falta"] == 0
    assert set(r["vizinhas_usadas"]) <= {"EF07MA01", "EF07MA03"} and r["vizinhas_usadas"]
    assert all(q.nivel == n for q, n in zip(qs, [1, 1, 1, 2, 2, 2, 3, 3]))


def test_codigo_citado_nao_sai_da_habilidade_e_diz_a_falta(monkeypatch):
    monkeypatch.setattr(repositorio, "candidatas", _banco(_cheio("EF07MA13", 1) + _cheio("EF07MA02") + _cheio("EF07MA01")))
    qs, r = pedido.escolher_leve(componente="MT", ano="7º ano", mensagem="8 questões sobre EF07MA13", quinzenas=QUINZENAS, indice=1)
    assert r["origem"] == "pedida" and {q.descritor_codigo for q in qs} == {"EF07MA13"}  # P5
    assert len(qs) == 3 and r["falta"] == 5


def test_nivel_pedido(monkeypatch):
    monkeypatch.setattr(repositorio, "candidatas", _banco(_cheio("EF07MA02", 6)))
    qs, r = pedido.escolher_leve(componente="MT", ano="7º ano", mensagem="6 questões para quem precisa de apoio",
                                 quinzenas=QUINZENAS, indice=1)
    assert r["nivel_pedido"] == "apoio" and [q.nivel for q in qs] == [1] * 6


def test_figura_entra_sem_sair_do_nivel_nem_da_habilidade(monkeypatch):
    monkeypatch.setattr(repositorio, "candidatas", _banco(_cheio("EF07MA02", 4, figura_no_3=True) + [("F9", "EF07MA01", 1, True)]))
    qs, _ = pedido.escolher_leve(componente="MT", ano="7º ano", mensagem="faça 8 questões", quinzenas=QUINZENAS, indice=1)
    assert any(q.figura_svg and q.nivel == 3 for q in qs) and "F9" not in {q.id for q in qs}


def test_sem_habilidade_nao_ha_caderno(monkeypatch):
    monkeypatch.setattr(repositorio, "candidatas", _banco([]))
    assert pedido.escolher_leve(componente="MT", ano="7º ano", mensagem="faça 8 questões", quinzenas=None, indice=0) == ([], {})


# ---- tarefa 3: bloco e folhas ----
from deeptutor.edutrilha.banco_questoes import cadernos
from deeptutor.edutrilha.banco_questoes.modelo import Questao


def _q(i, ano, hab, nivel):
    return Questao(id=i, origem="TUTOR_NOVO", componente="MT", ano_avaliado=ano, descritor_codigo=hab, nivel=nivel,
                   bloom="APLICAR", enunciado=f"Quanto é {nivel}+{nivel}? ({i})", alternativas={"A": "1", "B": "2", "C": "3", "D": "4"},
                   gabarito="B", nota_pedagogica="Soma.")


def test_folha_leve_mostra_o_nome_do_nivel():
    texto = cadernos.folhas("T", "CAD-X", [_q("N7-MT-1", "7º ano", "EF07MA02", 1), _q("N7-MT-2", "7º ano", "EF07MA02", 3)])
    assert "Precisa de apoio" in texto and "Avançando" in texto and "nível 1" not in texto and "nível 3" not in texto  # P6


def test_folha_do_9_ano_continua_com_o_numero():
    texto = cadernos.folhas("T", "CAD-X", [_q("N9-MT-1", "9º ano", "D20", 4)])
    assert "**1. [N9-MT-1]** D20 · nível 4 · APLICAR" in texto


def test_bloco_leve(monkeypatch):
    banco = [_q(f"N7-MT-{n}{k}", "7º ano", "EF07MA02", n) for n in (1, 2, 3) for k in range(4)]
    monkeypatch.setattr(repositorio, "candidatas", lambda **kw: [q for q in banco if kw["nivel_min"] <= q.nivel <= kw["nivel_max"]
                                                              and q.descritor_codigo in (kw.get("descritores") or [q.descritor_codigo])
                                                              and q.id not in (kw.get("excluir_ids") or [])])
    monkeypatch.setattr(cadernos, "criar", lambda pid, titulo, ids, turma=None: ("CAD-TESTE", [q for i in ids for q in banco if q.id == i], []))
    texto = pedido.montar_leve(professor_id="p1", turma_id="t1", componente="MT", mensagem="faça 8 questões", ano="7º ano",
                               quinzenas=QUINZENAS, indice=1)
    assert texto.startswith("[CADERNO PRONTO DO BANCO DE QUESTÕES]") and "CAD-TESTE" in texto
    assert "quinzena 2 (EF07MA02)" in texto and "Precisa de apoio 3, No caminho 3, Avançando 2" in texto
    assert "## Folha do aluno" in texto and "## Folha do professor" in texto and "trouxe" not in texto
    texto = pedido.montar_leve(professor_id="p1", turma_id="t1", componente="MT", mensagem="20 questões sobre EF07MA02",
                               ano="7º ano", quinzenas=QUINZENAS, indice=1)
    assert "citou (EF07MA02)" in texto and "O banco trouxe 12 de 20" in texto


def test_sem_habilidade_o_bloco_e_vazio(monkeypatch):
    monkeypatch.setattr(repositorio, "candidatas", lambda **kw: [])
    assert pedido.montar_leve(professor_id=None, turma_id="t", componente="MT", mensagem="faça 8 questões", ano="7º ano",
                              quinzenas=None, indice=0) == ""


# ---- tarefa 4: ramo em bloco_do_pedido ----
import pytest

from deeptutor.edutrilha.contexto import turma as turma_mod
from deeptutor.edutrilha.contexto.selecao import Selecao

T7 = "11111111-1111-1111-1111-111111111111"
T9 = "99999999-9999-9999-9999-999999999999"
T1 = "10101010-1010-1010-1010-101010101010"
FICHA = SimpleNamespace(turmas=(SimpleNamespace(turma_id=T7, ano_escolar="7º Ano A"),
                                SimpleNamespace(turma_id=T9, ano_escolar="9º Ano B"),
                                SimpleNamespace(turma_id=T1, ano_escolar="1º Ano")))


@pytest.fixture
def ramo(monkeypatch):
    pedido._recentes.clear()
    chamadas = {"leve": [], "montar": []}
    monkeypatch.setattr(pedido, "e_pedido_de_material", lambda m: "quest" in m)
    monkeypatch.setattr(pedido, "montar_leve", lambda **kw: chamadas["leve"].append(kw) or "BLOCO LEVE")
    monkeypatch.setattr(pedido, "montar", lambda **kw: chamadas["montar"].append(kw) or "BLOCO 9")
    monkeypatch.setattr(turma_mod, "inicio_do_ano_letivo", lambda tid: None)
    import deeptutor.multi_user.identity as ident
    monkeypatch.setattr(ident, "get_user_by_id", lambda uid: ("x", {"edutrilha_id": "prof-1"}))
    yield chamadas
    pedido._recentes.clear()


def _bloco(sel, msg="faça 8 questões", dados=None):
    return pedido.bloco_do_pedido(user_id="u1", mensagem=msg, selecao=sel, dados=dados, ficha=FICHA)


def test_turma_leve_com_componente_monta_o_caderno(ramo):
    assert _bloco(Selecao(T7, "MT")) == "BLOCO LEVE"
    kw = ramo["leve"][0]
    assert kw["ano"] == "7º ano" and kw["componente"] == "MT" and kw["professor_id"] == "prof-1" and kw["turma_id"] == T7
    assert kw["quinzenas"] and kw["quinzenas"][0]["numero"] == 1  # dados reais da quinzena do 7º
    assert ramo["montar"] == []


def test_sem_caderno_leve(ramo):
    assert _bloco(Selecao(T7)) == ""  # sem componente
    assert _bloco(Selecao(T1, "MT")) == ""  # 1º ano (conteúdo)
    assert _bloco(Selecao(T9, "MT")) == ""  # 9º sem estação: segue como hoje
    assert _bloco(Selecao(T7, "MT"), msg="o que é a habilidade EF07MA02?") == ""  # não é pedido
    assert _bloco(Selecao()) == ""
    assert ramo["leve"] == [] and ramo["montar"] == []  # P2


def test_estacao_segue_o_caminho_de_hoje(ramo):
    alunos = (SimpleNamespace(tem_resultado=True),)
    dados = SimpleNamespace(alunos=alunos)
    import deeptutor.edutrilha.contexto.bloco as bloco
    orig = bloco.descritores_frageis_do_grupo
    bloco.descritores_frageis_do_grupo = lambda com: [("D20", 1)]
    try:
        assert _bloco(Selecao(T9, "MT", "2"), dados=dados) == "BLOCO 9"  # P1: o mesmo montar(), com os mesmos argumentos
    finally:
        bloco.descritores_frageis_do_grupo = orig
    kw = ramo["montar"][0]
    assert kw == dict(professor_id="prof-1", turma_id=T9, componente="MT", faixa="2", frageis=["D20"],
                      mensagem="faça 8 questões", ano="9º ano")
    assert ramo["leve"] == []

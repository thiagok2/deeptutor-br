"""Prática em abas (specs/20261227-1608-pratica-em-abas-e-calendario): os anos com prática, num ponto só."""

from __future__ import annotations

from deeptutor.edutrilha.pratica import anos, repositorio


def test_anos_com_pratica_hoje_do_terceiro_ao_nono():
    assert anos.ano_tem_pratica("9º ano") and anos.ano_tem_pratica("9º Ano A") and anos.ano_tem_pratica("9")
    assert anos.ano_tem_pratica("5º ano") and anos.ano_tem_pratica("5º Ano B")  # spec 20261227-1700, tarefa 19
    assert anos.ano_tem_pratica("4º ano") and anos.ano_tem_pratica("3º ano") and anos.ano_tem_pratica("8º ano") and anos.ano_tem_pratica("7º ano") and anos.ano_tem_pratica("6º ano")  # spec 20261227-1700, tarefa 26
    assert not anos.ano_tem_pratica("1º ano") and not anos.ano_tem_pratica("2º ano") and not anos.ano_tem_pratica("") and not anos.ano_tem_pratica(None)
    assert not anos.ano_tem_pratica("19º")  # número inteiro, não prefixo
    assert repositorio.tem_pratica({"ano_escolar": "9º ano"}) and not repositorio.tem_pratica(None)


def test_um_ano_novo_na_lista_passa_a_valer(monkeypatch):
    monkeypatch.setattr(anos, "ANOS_COM_PRATICA", ("5", "7", "9"))
    assert anos.ano_tem_pratica("7º ano") and repositorio.tem_pratica({"ano_escolar": "7º Ano B"})
    assert not anos.ano_tem_pratica("8º ano")


def test_a_turma_da_home_traz_o_campo_pratica():
    from types import SimpleNamespace

    from deeptutor.edutrilha.ficha.api import _ficha_dict

    def turma(tid, ano):
        return SimpleNamespace(turma_id=tid, nome=tid, etapa="FUNDAMENTAL_II", ano_escolar=ano, escola_id="e",
                               tipo_vinculo="", faixas=[])

    ficha = SimpleNamespace(nome_exibicao="P", cargo="", especialidade="", demonstracao=False, atual=True, escolas=[],
                            turmas=[turma("t9", "9º ano"), turma("t2", "2º ano")])
    dados = _ficha_dict(ficha)
    assert [(t["id"], t["pratica"]) for t in dados["turmas"]] == [("t9", True), ("t2", False)]


def test_tipo_do_ano_spec_1700():
    # spec 20261227-1700 D1: prova (5º, 9º), leve (3º, 4º, 6º–8º), conteudo (1º, 2º); médio e vazio → None
    assert anos.tipo_do_ano("5º ano") == "prova" and anos.tipo_do_ano("9º Ano A") == "prova"
    assert [anos.tipo_do_ano(f"{n}º ano") for n in (3, 4, 6, 7, 8)] == ["leve"] * 5
    assert anos.tipo_do_ano("1º ano") == "conteudo" and anos.tipo_do_ano("2") == "conteudo"
    assert anos.tipo_do_ano("3ª série") is None and anos.tipo_do_ano("") is None and anos.tipo_do_ano(None) is None
    assert anos.tipo_do_ano("10º ano") is None

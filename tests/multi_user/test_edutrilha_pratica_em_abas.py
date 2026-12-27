"""Prática em abas (specs/20261227-1608-pratica-em-abas-e-calendario): os anos com prática, num ponto só."""

from __future__ import annotations

from deeptutor.edutrilha.pratica import anos, repositorio


def test_anos_com_pratica_hoje_so_o_nono():
    assert anos.ano_tem_pratica("9º ano") and anos.ano_tem_pratica("9º Ano A") and anos.ano_tem_pratica("9")
    assert not anos.ano_tem_pratica("7º ano") and not anos.ano_tem_pratica("") and not anos.ano_tem_pratica(None)
    assert not anos.ano_tem_pratica("19º")  # número inteiro, não prefixo
    assert repositorio.tem_pratica({"ano_escolar": "9º ano"}) and not repositorio.tem_pratica(None)


def test_um_ano_novo_na_lista_passa_a_valer(monkeypatch):
    monkeypatch.setattr(anos, "ANOS_COM_PRATICA", ("5", "9"))
    assert anos.ano_tem_pratica("5º ano") and repositorio.tem_pratica({"ano_escolar": "5º Ano B"})
    assert not anos.ano_tem_pratica("7º ano")


def test_a_turma_da_home_traz_o_campo_pratica():
    from types import SimpleNamespace

    from deeptutor.edutrilha.ficha.api import _ficha_dict

    def turma(tid, ano):
        return SimpleNamespace(turma_id=tid, nome=tid, etapa="FUNDAMENTAL_II", ano_escolar=ano, escola_id="e",
                               tipo_vinculo="", faixas=[])

    ficha = SimpleNamespace(nome_exibicao="P", cargo="", especialidade="", demonstracao=False, atual=True, escolas=[],
                            turmas=[turma("t9", "9º ano"), turma("t7", "7º ano")])
    dados = _ficha_dict(ficha)
    assert [(t["id"], t["pratica"]) for t in dados["turmas"]] == [("t9", True), ("t7", False)]

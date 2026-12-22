"""Testes do gerador da base ampla (base_ampla.py).

  PYTHONPATH=<sis2tea-backend>:. <backend>/.venv/bin/python -m pytest -q test_base_ampla.py
Os testes com banco usam o banco local (postgresql://localhost/edutrilha) e só leem.
"""
import os
import re

import pytest

import base_ampla as ba

BANCO = os.environ.get("BASE_AMPLA_BANCO", "postgresql://localhost/edutrilha")


def _rede(nome="Vazia", m=None, item=None, alunos=None):
    return {"codigo": "2799999", "nome": nome, "uf": "AL", "item": item, "m": m or {k: None for k, *_ in ba.INDICADORES},
            "alunos": alunos, "populacao": None, "a_conferir": None, "parecidos": [], "series": {}, "maior_alavanca": None}


def test_rede_sem_nenhum_dado_nao_quebra_e_diz_que_nao_se_sabe():
    """Município sem nada no banco: a ficha sai, sem 'None', sem zero inventado, e diz que não se sabe."""
    outra = _rede("Outra", m={**{k: None for k, *_ in ba.INDICADORES}, "ideb_ai": 6.0, "renda": 700.0}, alunos=1000)
    vazia = _rede()
    est = ba.Estado([vazia, outra])
    c = {"linhas": {}, "series": {}, "ideb": [], "extras": [], "porte": {}}
    texto = ba.ficha(vazia, c, {}, None, est, "22/12/2026", "Alagoas", {}, {}, {}, {})
    assert not re.search(r"\bNone\b|\bnan\b", texto)  # palavra inteira: "Financiamento" tem "nan"
    assert "não se sabe" in texto.lower()
    assert "R$ 0" not in texto and " 0%" not in texto


def test_etapa_que_a_rede_nao_tem_e_nao_se_aplica():
    r = _rede(alunos=500)
    r["series"] = {"matriculas_anos_finais_municipal": {2025: 0.0}, "matriculas_anos_iniciais_municipal": {2025: 500.0}}
    linhas = " ".join(ba.nao_se_sabe(r))
    assert "Não se aplica" in linhas and "Ideb anos finais" in linhas
    assert "Não se sabe" in linhas and "Ideb anos iniciais" in linhas


def test_ideb_antigo_de_escola_vira_historico():
    r = _rede("Teste")
    escolas = {"1": {"nome": "ESCOLA A", "ideb": {"ANOS_FINAIS": [(2017, 4.0), (2019, 4.2)], "ANOS_INICIAIS": [(2023, 5.0), (2025, 5.5)]}}}
    censo = {"1": {"nome": "ESCOLA A", "edicao": 2025, "etapas": "AI", "alunos": 100, "turmas": 5, "alunos_por_turma": 20.0, "professores": 6,
                   "inse_nivel": 3, "localizacao": "URBANA"}}
    texto = "\n".join(ba.escolas_secao(r, {}, escolas, censo))
    assert "Só histórico: no Censo de 2025 a escola não oferece mais os anos finais" in texto
    assert re.search(r"anos iniciais:\*\* 2023: 5,0 · 2025: 5,5\.$", texto, re.M)


def test_escola_fechada_vai_para_a_lista_curta():
    r = _rede("Teste")
    censo = {"1": {"nome": "ESCOLA VELHA", "edicao": 2019, "etapas": "AI", "alunos": 50, "turmas": 2, "alunos_por_turma": 25.0, "professores": 2,
                   "inse_nivel": None, "localizacao": "RURAL"}}
    texto = "\n".join(ba.escolas_secao(r, {}, {}, censo))
    assert "### " not in texto and "Escola Velha" in texto and "não aparecem no Censo" in texto


@pytest.fixture(scope="module")
def murici(tmp_path_factory):
    from app.observatorio import db
    db.configurar(BANCO)
    saida = tmp_path_factory.mktemp("base")
    import sys
    antes = sys.argv
    sys.argv = ["base_ampla", "--saida", str(saida), "--banco", BANCO]
    try:
        ba.main()
        primeira = {p: open(p, encoding="utf-8").read() for p in map(str, saida.rglob("*.md"))}
        ba.main()
        segunda = {p: open(p, encoding="utf-8").read() for p in map(str, saida.rglob("*.md"))}
    finally:
        sys.argv = antes
    return saida, primeira, segunda


def test_rodar_de_novo_nao_muda_nada(murici):
    _, primeira, segunda = murici
    assert len(primeira) == 106 and primeira == segunda


def test_numeros_de_murici_batem_com_a_api(murici):
    from app.observatorio import comparar, plano
    saida, _, _ = murici
    texto = open(saida / "municipios-al" / "2705507-murici-ficha.md", encoding="utf-8").read()
    c = comparar.do_municipio({"codigo_ibge": 2705507, "nome": "Murici", "uf": "AL"})
    assert ba.reais(c["linhas"]["gasto_por_aluno"]["valor"]) in texto
    assert ba.aviso_conferir(c["a_conferir"]) in texto  # o aviso do backend, reescrito para não soar como elogio
    assert "não é prova de qualidade" in texto
    assert "sem posição no estado até ser conferido" in texto
    assert "https://edutrilha.com.br/observatorio/municipio/2705507/plano" in texto  # links das telas do município  # resultado a conferir não ganha lugar no ranking
    assert "se destaca" not in texto or "Ideb anos iniciais, 9,2" not in texto
    p = plano.da_rede(2705507, "Murici", "AL")
    for a in p["alavancas"]:
        assert a["fala"] in texto
    for titulo in ("deficiências", "o que a rede já ganhou", "o VAAR ano a ano", "oportunidades", "cada escola da rede",
                   "perguntas que o gestor faz", "o que não se sabe"):
        assert f"## Murici: {titulo}" in texto


def test_maceio_nao_tem_aviso_e_nenhuma_ficha_tem_defeito(murici):
    saida, primeira, _ = murici
    maceio = open(saida / "municipios-al" / "2704302-maceio-ficha.md", encoding="utf-8").read()
    assert "A conferir: Ideb" not in maceio
    for caminho, texto in primeira.items():
        assert not re.search(r"\bNone\b|\bnan\b|\binf\b|\{|\}", texto), caminho
        assert "|---" not in texto, caminho  # sem tabela: o pedaço cortado perderia o cabeçalho

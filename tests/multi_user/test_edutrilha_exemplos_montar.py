"""Spec 20270101-0050 (cenário de exemplo do PME de Maceió): montador, filtros e pacote (D2, D7)."""

from __future__ import annotations

from datetime import date
from pathlib import Path
import textwrap

import pytest

from deeptutor.edutrilha.exemplos import montar, pacote, seguranca

CEN = pacote.carregar("pme_maceio")


def _material(**kw) -> pacote.Material:
    return pacote.Material(chave="x", titulo="Título do cenário", **kw)


def test_limpar_troca_titulo_tira_contexto_e_uso():
    base = textwrap.dedent(
        """\
        # Maceió (AL, IBGE 2704302): título interno

        Uso: discutir com a gestão. Contexto: Maceió, rede municipal, escola por escola.

        ## 1. Seção
        Contexto: Maceió, PME, avisos.
        - Um número (Inep).
        """
    )
    saida = montar.limpar(base, _material(), hoje=date(2027, 1, 1))
    assert saida.startswith("# Título do cenário\n\n> Material do Tutor EduTrilha")
    assert "01/01/2027" in saida
    assert "título interno" not in saida
    assert "Contexto:" not in saida
    assert "Para que serve: discutir com a gestão." in saida
    assert "- Um número (Inep)." in saida


def test_limpar_aplica_as_trocas_do_cenario():
    saida = montar.limpar("# t\nvale a norma; diga isso ao usuário.\n", _material(trocar=(("; diga isso ao usuário.", "."),)))
    assert "vale a norma." in saida and "usuário" not in saida


def test_limpar_remove_secoes_para_o_modelo():
    base = "# t\n\n## 1. Fica\ntexto\n\n## 6. Como o agente deve conduzir\nregra\n\n## 7. Fica também\nmais\n"
    saida = montar.limpar(base, _material(remover=("6. Como o agente",)))
    assert "regra" not in saida and "## 1. Fica" in saida and "## 7. Fica também" in saida


def test_limpar_troca_nome_de_arquivo_pelo_titulo():
    base = "# t\nver `pme-repertorio-de-metas.md` e `…-saeb-niveis.md`; lista em `…-infraestrutura-acessibilidade.md`.\n"
    titulos = {"pme-repertorio-de-metas.md": "Repertório", "2704302-maceio-saeb-niveis.md": "Saeb por níveis"}
    saida = montar.limpar(base, _material(), titulos=titulos)
    assert 'ver "Repertório" e "Saeb por níveis"' in saida
    assert "outro material do Tutor (infraestrutura acessibilidade)" in saida
    assert ".md" not in saida


@pytest.mark.parametrize(
    "linha, achado",
    [
        ("CPF 111.444.777-35", "CPF"),
        ("conta 11144477735", "CPF"),
        ("O saldo do PDDE na conta", "saldo junto de PDDE"),
        ("o aluno Pedro Silva faltou", "dado de aluno"),
        ("data de nascimento: 01/02/2015", "dado de aluno"),
        ("Fulana de Tal assinou", "lista de bloqueio"),
    ],
)
def test_filtros_pegam(linha, achado):
    achados = seguranca.problemas(linha, nomes_bloqueados=("Fulana de Tal",))
    assert any(achado in a for a in achados), achados


@pytest.mark.parametrize(
    "linha",
    [
        "Escola Municipal Pedro Cafe (INEP 27036260) 4,5",
        "repasse do PDDE de R$ 1,2 milhão em 2025",
        "saldo da merenda acima de 30% gera desconto",
        "Criança Alfabetizada (Inep): 48% em 2025",
        "R$ 61,7 milhões e 503 alunos",
    ],
)
def test_filtros_deixam_passar(linha):
    assert seguranca.problemas(linha) == []


def test_montar_falha_com_dado_proibido(tmp_path: Path):
    pasta = tmp_path / "exemplos"
    (pasta / "t" / "materiais").mkdir(parents=True)
    (pasta / "t" / "cenario.yaml").write_text(
        "cenario: t\nrede_ibge: '1'\nmateriais:\n  - {chave: a, titulo: A, origem: a.md}\n", encoding="utf-8"
    )
    conhecimento = tmp_path / "conhecimento"
    conhecimento.mkdir()
    (conhecimento / "a.md").write_text("# a\nCPF 111.444.777-35\n", encoding="utf-8")
    with pytest.raises(seguranca.PacoteInseguro):
        montar.montar("t", conhecimento=conhecimento, pasta=pasta)
    assert not (pasta / "t" / "materiais" / "a.md").exists()  # nada gravado pela metade


def test_pacote_aponta_para_arquivos_que_existem():
    for material in CEN.materiais:
        assert CEN.caminho_material(material).exists(), material.chave
    for pagina in CEN.paginas:
        assert CEN.caminho_pagina(pagina).exists(), pagina.chave
        if pagina.pai:
            assert CEN.pagina(pagina.pai)
    chaves = {p.chave for p in CEN.paginas}
    materiais = {m.chave for m in CEN.materiais}
    for pergunta in CEN.perguntas:
        assert pergunta.lugar in {"colecao", "pagina"}
        if pergunta.lugar == "colecao":
            assert pergunta.material in materiais
        else:
            assert pergunta.pagina in chaves and pergunta.trecho
            texto = CEN.caminho_pagina(CEN.pagina(pergunta.pagina)).read_text(encoding="utf-8")
            assert pergunta.trecho in texto, pergunta.chave


def test_cada_pagina_da_minuta_tem_fontes():
    for pagina in CEN.paginas:
        if pagina.chave == "comece-aqui":
            continue
        texto = CEN.caminho_pagina(pagina).read_text(encoding="utf-8")
        assert "Fontes:" in texto, pagina.chave


def test_pacote_passa_nos_filtros():
    assert montar.conferir(CEN) == []


def test_numero_de_perguntas_do_r3():
    colecao = [p for p in CEN.perguntas if p.lugar == "colecao"]
    paginas = [p for p in CEN.perguntas if p.lugar == "pagina"]
    assert 6 <= len(colecao) <= 8
    assert 3 <= len(paginas) <= 4

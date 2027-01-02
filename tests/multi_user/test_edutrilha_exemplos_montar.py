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
    """Versão 2 (spec 20270101-1638, D4): bases do Tutor e documentos da coleção, em duas linhas, no .md e nos blocos."""
    titulos = {m.titulo for m in CEN.materiais}
    blocos = CEN.blocos()
    for pagina in CEN.paginas:
        if pagina.chave == "comece-aqui":
            continue
        texto = CEN.caminho_pagina(pagina).read_text(encoding="utf-8")
        assert "Bases do Tutor: " in texto and "Na coleção: " in texto, pagina.chave
        linha = next(l for l in texto.splitlines() if l.startswith("Na coleção: "))
        assert all(t in titulos for t in linha[len("Na coleção: ") : -1].split("; ")), pagina.chave
        textos = ["".join(c.get("text", "") for c in b["content"]) for b in blocos[pagina.chave] if isinstance(b.get("content"), list)]
        assert linha in textos, pagina.chave


def test_pacote_passa_nos_filtros():
    assert montar.conferir(CEN) == []


def test_ocultar_cobre_as_paginas_e_mantem_a_numeracao(tmp_path):
    pymupdf = pytest.importorskip("pymupdf")
    paginas = [_TEXTO] * 3 + ["PREFEITO Fulano de Tal Beltrano SECRETÁRIA Ciclana da Silva " + _TEXTO] * 2 + [_TEXTO] * 3
    origem = _pdf(tmp_path / "pme.pdf", paginas)
    info = montar.preparar_pdf(origem, tmp_path / "saida.pdf", ocultar="4-5")
    assert info["paginas"] == 8
    with pymupdf.open(tmp_path / "saida.pdf") as doc:
        textos = [" ".join(pg.get_text().split()) for pg in doc]
    assert all("Fulano" not in t and "Ciclana" not in t for t in textos)
    assert "retirada do exemplo" in textos[3] and "retirada do exemplo" in textos[4]
    assert textos[2].startswith("O município") and textos[5].startswith("O município")


def test_o_pme_de_maceio_oculta_o_expediente():
    m = CEN.material("pme-maceio-2015")
    assert m.ocultar == "4-6" and "expediente" in m.nota


def test_numero_de_perguntas_do_r3():
    colecao = [p for p in CEN.perguntas if p.lugar == "colecao"]
    paginas = [p for p in CEN.perguntas if p.lugar == "pagina"]
    assert len(colecao) == 4  # versão 2: 4 conversas sobre os PDFs, pelo custo (spec 20270101-1638)
    assert 3 <= len(paginas) <= 4


# --- PDFs oficiais (spec 20270101-1638, D2) ---------------------------------------------------------------------


def _pdf(caminho: Path, paginas: list[str]) -> Path:
    pymupdf = pytest.importorskip("pymupdf")
    doc = pymupdf.open()
    for texto in paginas:
        pagina = doc.new_page()
        if texto:
            pagina.insert_textbox(pymupdf.Rect(40, 40, 560, 800), texto)
    doc.save(caminho)
    doc.close()
    return caminho


_TEXTO = "O município aprovará o plano municipal de educação no prazo da lei, com metas e estratégias. " * 3


def test_preparar_pdf_com_texto_passa(tmp_path):
    origem = _pdf(tmp_path / "lei.pdf", [_TEXTO] * 5)
    info = montar.preparar_pdf(origem, tmp_path / "saida" / "lei.pdf")
    assert (tmp_path / "saida" / "lei.pdf").exists()
    assert info["paginas"] == 5 and info["com_texto"] == 5 and info["comprimido"] is False


def test_preparar_pdf_escaneado_e_recusado_sem_gravar(tmp_path):
    origem = _pdf(tmp_path / "scan.pdf", [_TEXTO, "", "", "", ""])
    with pytest.raises(montar.PdfRecusado, match="1 de 5 páginas"):
        montar.preparar_pdf(origem, tmp_path / "saida" / "scan.pdf")
    assert not (tmp_path / "saida" / "scan.pdf").exists()


def test_preparar_pdf_curto_com_contracapa_passa(tmp_path):
    origem = _pdf(tmp_path / "folder.pdf", [_TEXTO, _TEXTO, ""])
    assert montar.preparar_pdf(origem, tmp_path / "folder-saida.pdf")["com_texto"] == 2


def test_preparar_pdf_recorta_as_paginas(tmp_path):
    origem = _pdf(tmp_path / "diario.pdf", [_TEXTO, _TEXTO, _TEXTO + " CPF 123.456.789-09"])
    info = montar.preparar_pdf(origem, tmp_path / "lei.pdf", paginas="1-2")  # o ato com CPF fica de fora
    assert info["paginas"] == 2


def test_preparar_pdf_grande_demais_e_recusado(tmp_path, monkeypatch):
    origem = _pdf(tmp_path / "grande.pdf", [_TEXTO] * 3)
    monkeypatch.setattr(montar, "TETO", 100)
    with pytest.raises(montar.PdfRecusado, match="teto 5 MB"):
        montar.preparar_pdf(origem, tmp_path / "grande-saida.pdf")


def test_preparar_pdf_comprime_quando_pesa(tmp_path, monkeypatch):
    origem = _pdf(tmp_path / "pesado.pdf", [_TEXTO] * 3)
    monkeypatch.setattr(montar, "COMPRIMIR_ACIMA", 10)
    chamadas = []
    original = montar._comprimir
    monkeypatch.setattr(montar, "_comprimir", lambda o, d: (chamadas.append(o), original(o, d)))
    info = montar.preparar_pdf(origem, tmp_path / "leve.pdf")
    assert chamadas == [origem]
    assert info["com_texto"] == 3  # a compressão não tira o texto


def test_preparar_pdf_barra_cpf_no_texto(tmp_path):
    origem = _pdf(tmp_path / "cpf.pdf", [_TEXTO + " CPF 123.456.789-09"] * 2)
    with pytest.raises(montar.PdfRecusado, match="CPF"):
        montar.preparar_pdf(origem, tmp_path / "cpf-saida.pdf")


def test_cenario_le_fonte_data_nota_e_original(tmp_path):
    pasta = tmp_path / "cen"
    pasta.mkdir()
    (pasta / "cenario.yaml").write_text(
        textwrap.dedent(
            """\
            cenario: cen
            rede_ibge: "2704302"
            materiais:
              - chave: guia
                titulo: Guia do MEC
                arquivo: guia.pdf
                original: Guia original.pdf
                fonte: https://exemplo.gov.br/guia.pdf
                baixado_em: "2027-01-01"
                nota: cópia hospedada por terceiros
            """
        ),
        encoding="utf-8",
    )
    material = pacote.carregar("cen", tmp_path).material("guia")
    assert material.fonte == "https://exemplo.gov.br/guia.pdf"
    assert material.baixado_em == "2027-01-01"
    assert material.nota == "cópia hospedada por terceiros"
    assert material.original == "Guia original.pdf"

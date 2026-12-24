"""Testes do gerador das páginas das fontes (design: propriedades P1 a P7).

Rodar da raiz do repositório:  .venv/bin/python -m pytest specs/20261224-0154-fontes-rastreaveis -q
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest
import yaml

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]


def carregar(nome: str, caminho: Path):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nome] = modulo
    spec.loader.exec_module(modulo)
    return modulo


gf = carregar("gerar_fontes", AQUI / "gerar_fontes.py")

ESCOLAS = """# Cidade (AL, IBGE 2704302): escolas

Uso: conversar com a gestão sobre cada unidade.

## Como ler
- **Fontes:** Censo Escolar (Inep).

## Panorama

Contexto: Cidade, panorama.

- Cinco maiores: Escola Municipal Alfa (INEP 27000001) 6,8; Escola Municipal Beta (INEP 27000002) 6,6.
- De novo: Escola Municipal Alfa (INEP 27000001) subiu.
- Já tinha link: [Siconfi](https://siconfi.tesouro.gov.br/siconfi/index.jsf).

## Escola Municipal Alfa — Cidade/AL (INEP 27000001) — anos iniciais

Ideb 6,8. A Escola Municipal Alfa (INEP 27000001) está acima dos pares.

## Regras de conduta ao responder

Não diga o nome do diretor.
"""

REGRAS = """# Regras do VAAR

Contexto: Brasil, regras.

## O VAAR em resumo

- São 7,6 bilhões no país.
"""


@pytest.fixture
def base(tmp_path, monkeypatch):
    gestor = tmp_path / "gestor"
    (gestor / "t").mkdir(parents=True)
    (gestor / "t" / "escolas.md").write_text(ESCOLAS, encoding="utf-8")
    (gestor / "t" / "regras.md").write_text(REGRAS, encoding="utf-8")
    (gestor / "bases.yaml").write_text(yaml.safe_dump({"bases": {"teste": {"pasta": "t"}}}), encoding="utf-8")
    saida = tmp_path / "geradas"
    monkeypatch.setattr(gf, "GESTOR", gestor)
    monkeypatch.setattr(gf, "SAIDA", saida)
    monkeypatch.setattr(gf, "ALERTAS", tmp_path / "alertas.md")
    monkeypatch.setattr(gf, "BASES_DO_PILOTO", ("teste",))
    monkeypatch.setattr(gf, "data_do_arquivo", lambda md: "2026-12-20")
    return gestor, saida


def anotar(gestor: Path, nome: str, **campos) -> None:
    md = gestor / "t" / f"{nome}.md"
    dados = {"arquivo": f"t/{nome}.md", "sha256": hashlib.sha256(md.read_bytes()).hexdigest(), "lido_em": "2026-12-24"}
    dados.update(campos)
    (gestor / "t" / f"{nome}.anotacao.yaml").write_text(yaml.safe_dump(dados, allow_unicode=True), encoding="utf-8")


def pagina(saida: Path, nome: str) -> dict:
    return json.loads((saida / f"{nome}.json").read_text(encoding="utf-8"))


def test_escolas_ligadas_uma_vez_por_secao_e_no_titulo(base):
    gestor, saida = base
    gf.main([])
    corpo = pagina(saida, "escolas")["corpo"]
    alfa = "https://edutrilha.com.br/observatorio/escola/27000001"
    # Panorama: Alfa e Beta ligadas uma vez; a segunda menção de Alfa fica sem link.
    panorama = corpo.split("## [Escola Municipal Alfa]")[0]
    assert panorama.count(f"({alfa})") == 1
    assert "[Escola Municipal Beta](https://edutrilha.com.br/observatorio/escola/27000002)" in panorama
    # Seção da escola: o link vai no nome, no título, e não repete no texto.
    assert f"## [Escola Municipal Alfa]({alfa}) — Cidade/AL (INEP 27000001) — anos iniciais" in corpo
    secao = corpo.split(f"## [Escola Municipal Alfa]({alfa})")[1]
    assert alfa not in secao
    assert "Ver a escola no Observatório" not in corpo
    assert pagina(saida, "escolas")["observatorio"] == "https://edutrilha.com.br/observatorio/municipio/2704302"


def test_como_ler_vira_origem_e_apresentacao_fica(base):
    _, saida = base
    gf.main([])
    p = pagina(saida, "escolas")
    assert p["origem"] == "- **Fontes:** Censo Escolar (Inep)."
    assert p["apresentacao"] == "Uso: conversar com a gestão sobre cada unidade."
    assert "## Como ler" not in p["corpo"]


def test_p2_o_que_e_escondido_nao_aparece(base):
    gestor, saida = base
    anotar(
        gestor, "escolas",
        titulo="Cidade: escolas",
        esconder=[{"linha_comeca": "Contexto: "}, {"secao": "Regras de conduta ao responder"}],
    )
    gf.main([])
    p = pagina(saida, "escolas")
    assert p["titulo"] == "Cidade: escolas"
    assert "Contexto: Cidade, panorama." not in p["corpo"]
    assert "Não diga" not in p["corpo"]
    assert "Regras de conduta" not in p["corpo"]


def test_p3_links_extra_e_oficiais_so_dentro_das_regras(base, capsys):
    gestor, saida = base
    anotar(
        gestor, "escolas",
        links_extra=[
            {"trecho": "acima dos pares", "secao": "Escola Municipal Alfa — Cidade/AL (INEP 27000001) — anos iniciais",
             "url": "https://edutrilha.com.br/observatorio/comparar/2704302/2700300"},
            {"trecho": "subiu", "secao": "Panorama", "url": "https://exemplo.com/inventado"},
            {"trecho": "não existe", "secao": "Panorama", "url": "https://edutrilha.com.br/observatorio/municipio/2704302"},
        ],
        fontes_oficiais=[{"secao": "Panorama", "links": ["ideb-resultados", "nome-inventado"]}],
    )
    gf.main([])
    corpo = pagina(saida, "escolas")["corpo"]
    assert "[acima dos pares](https://edutrilha.com.br/observatorio/comparar/2704302/2700300)" in corpo
    assert "exemplo.com" not in corpo
    assert "*Fonte oficial: [Inep: resultados do Ideb](" in corpo
    avisos = capsys.readouterr().out
    assert "fora dos formatos" in avisos and "nome fora de links-oficiais" in avisos and "trecho não encontrado" in avisos


def test_p3_conferir_recusa_link_fora_das_regras():
    p = {"arquivo": "x.md", "apresentacao": "", "origem": "", "corpo": "[x](https://exemplo.com/a)"}
    with pytest.raises(gf.ErroDaFonte):
        gf.conferir(p, "texto sem link", gf.ler_oficiais())


def test_p4_rodar_duas_vezes_da_os_mesmos_bytes(base):
    _, saida = base
    gf.main([])
    antes = {p.name: p.read_bytes() for p in saida.glob("*.json")}
    gf.main([])
    depois = {p.name: p.read_bytes() for p in saida.glob("*.json")}
    assert antes == depois and set(antes) == {"escolas.json", "regras.json", "indice.json"}


def test_p5_nao_escreve_nos_arquivos_fonte(base):
    gestor, _ = base
    antes = {p: p.read_bytes() for p in gestor.rglob("*")if p.is_file()}
    gf.main([])
    gf.main(["--situacao"])
    assert {p: p.read_bytes() for p in gestor.rglob("*") if p.is_file()} == antes


def test_p7_cpf_falha_a_geracao():
    for cpf in ("123.456.789-01", "12345678901"):
        p = {"arquivo": "x.md", "apresentacao": "", "origem": "", "corpo": f"Diretor {cpf}"}
        with pytest.raises(gf.ErroDaFonte):
            gf.conferir(p, "", {})
    # INEP (8 dígitos), IBGE (7) e valores com ponto não são CPF.
    ok = {"arquivo": "x.md", "apresentacao": "", "origem": "", "corpo": "INEP 27000001, IBGE 2704302, R$ 7.600.000.000"}
    gf.conferir(ok, "", {})


def test_situacao_e_anotacao_velha(base, capsys):
    gestor, saida = base
    anotar(gestor, "escolas")
    gf.main(["--situacao"])
    saida_situacao = capsys.readouterr().out
    assert "ok              t/escolas.md" in saida_situacao
    assert "sem anotação    t/regras.md" in saida_situacao
    # O .md mudou depois da leitura: anotação velha, e a página leva o aviso.
    (gestor / "t" / "escolas.md").write_text(ESCOLAS + "\nNova linha.\n", encoding="utf-8")
    gf.main([])
    assert pagina(saida, "escolas")["situacao"] == "anotação velha"
    assert pagina(saida, "regras")["situacao"] == "sem anotação"


def test_esconder_so_nas_secoes_mantem_a_apresentacao(base):
    gestor, saida = base
    anotar(gestor, "regras", esconder=[{"linha_comeca": "Contexto: ", "onde": "secoes"}])
    (gestor / "t" / "regras.md").write_text(REGRAS + "\n## Outra\n\nContexto: repetido.\n\n- Item.\n", encoding="utf-8")
    gf.main([])
    p = pagina(saida, "regras")
    assert p["apresentacao"] == "Contexto: Brasil, regras."
    assert "Contexto: repetido." not in p["corpo"]


def test_alertas_vao_para_a_lista_e_nao_para_a_pagina(base):
    gestor, saida = base
    anotar(gestor, "regras", alertas=[{"trecho": "São 7,6 bilhões no país.", "nota": "conferir o total de 2026"}])
    gf.main([])
    assert "conferir o total" in gf.ALERTAS.read_text(encoding="utf-8")
    assert "conferir o total" not in json.dumps(pagina(saida, "regras"), ensure_ascii=False)


def test_indice_lista_os_arquivos_com_titulo(base):
    _, saida = base
    gf.main([])
    indice = json.loads((saida / "indice.json").read_text(encoding="utf-8"))
    assert indice == {"escolas.md": "Cidade (AL, IBGE 2704302): escolas", "regras.md": "Regras do VAAR"}


def test_p1_publicacao_nunca_leva_anotacao(tmp_path, monkeypatch):
    """A publicação real das bases, com anotações presentes, só leva .md (design D1)."""
    pb = carregar("publicar_bases", RAIZ / "specs" / "20261220-1500-parceiros-gestor" / "publicar_bases.py")
    gestor = tmp_path / "gestor"
    shutil.copytree(RAIZ / "conhecimento" / "gestor", gestor)
    for pasta in ("maceio", "comum", "financiamento", "municipios-al"):
        alvo = next((gestor / pasta).glob("*.md"))
        (gestor / pasta / f"{alvo.stem}.anotacao.yaml").write_text("alertas: []\n", encoding="utf-8")
    monkeypatch.setattr(pb, "GESTOR", gestor)
    monkeypatch.setattr(pb, "RAIZ", tmp_path)
    saida = tmp_path / "publicado"
    monkeypatch.setattr(sys, "argv", ["publicar_bases.py", str(saida)])
    pb.main()
    publicados = [p for p in saida.rglob("*") if p.is_file()]
    assert publicados, "a publicação não gerou nada"
    assert all(p.suffix == ".md" for p in publicados)


def test_link_da_escola_da_ficha_vai_para_o_titulo():
    url = "https://edutrilha.com.br/observatorio/escola/27227090"
    texto = f"### Escola Municipal Padre Brandao Lima (Maceió, Inep 27227090)\n- **No Observatório:** [página da escola]({url}).\n- **Perfil:** 729 alunos."
    assert gf.link_no_titulo(texto) == (
        f"### [Escola Municipal Padre Brandao Lima]({url}) (Maceió, Inep 27227090)\n- **Perfil:** 729 alunos."
    )
    # Título que não é seguido só do link fica como está.
    outro = "## Escolas\n- **No Observatório:** veja as telas."
    assert gf.link_no_titulo(outro) == outro

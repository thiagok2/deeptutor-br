"""Fontes com link oficial na ficha (spec 20261224-1100, D4 e R2.3).

Os endereços vêm de `links-oficiais.yaml` (spec 20261224-0154), conferidos um a um. `FONTE_LINK` liga o rótulo que a ficha
escreve depois de "Fonte:" a uma chave da lista. Rótulo sem chave fica sem link: nada de endereço inventado.
"""
from __future__ import annotations

import os
import re

import yaml

LISTA = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "20261224-0154-fontes-rastreaveis", "links-oficiais.yaml"))

FONTE_LINK = {
    "Inep, Ideb": "ideb-resultados",
    "Saeb/Inep": "saeb-resultados",
    "Inep, resultados do Saeb": "saeb-resultados",
    "Inep, microdados do Saeb": "saeb-microdados",
    "Inep, indicadores educacionais": "indicadores-educacionais",
    "Inep, taxas de rendimento": "taxas-de-rendimento",
    "Inep, taxas de transição": "taxas-de-transicao",
    "Inep, Sinopse Estatística da Educação Básica": "sinopse-educacao-basica",
    "Inep, indicadores do VAAR": "vaar-indicadores",
    "Censo Escolar": "censo-escolar-resultados",
    "Censo Escolar e IBGE": "censo-escolar-resultados",
    "Siope": "siope",
    "FNDE": "fundeb",
    "FNDE, liberações": "fnde-liberacoes",
    "Siconfi": "siconfi",
    "Tesouro/Siconfi": "siconfi",
    "Todos pela Educação": "todos-pela-educacao",
    "Siconfi, Matriz de Saldos Contábeis": "siconfi-msc",
    "FNDE, PDDE Info": "pdde-info",
    "Portal da Transparência de Maceió": "maceio-transparencia-contratos",
    "Sefaz-AL, Índices de Participação dos Municípios no ICMS": "sefaz-al-ipm-icms",
}


def carregar_lista(caminho: str = LISTA) -> dict[str, str]:
    """Chave -> endereço, achatando as seções da lista."""
    with open(caminho, encoding="utf-8") as f:
        dados = yaml.safe_load(f)
    return {chave: item["url"] for secao in dados.values() for chave, item in (secao or {}).items()}


_URLS: dict[str, str] | None = None


def url(rotulo: str) -> str | None:
    global _URLS
    if _URLS is None:
        _URLS = carregar_lista()
    chave = FONTE_LINK.get(rotulo)
    return _URLS.get(chave) if chave else None


def com_link(rotulo: str) -> str:
    u = url(rotulo)
    return f"[{rotulo}]({u})" if u else rotulo


# "Fonte: <rótulo>." ou "Fonte: <rótulo>;" ou no fim da linha; o rótulo não pode já ser link.
_FONTE = re.compile(r"(Fonte: )([^\[\]\n.;]+?)(?=[.;]\s|[.;]?$)", re.M)


def linkar(texto: str) -> str:
    """Troca cada "Fonte: <rótulo>" mapeado por "Fonte: [rótulo](endereço)". O resto do texto não muda."""
    return _FONTE.sub(lambda m: m.group(1) + (com_link(m.group(2)) if url(m.group(2)) else m.group(2)), texto)


# Quem produz o dado e de onde o EduTrilha tirou, por rótulo que a ficha escreve depois de "Fonte:" (spec 20261224-1254,
# R13: "são coisas diferentes"). Vai uma vez, numa seção no fim da ficha, e não em cada linha. Rótulo novo sem entrada aqui
# faz o teste falhar.
PREFEITURA_TESOURO = "a prefeitura, que declara as suas contas ao Tesouro Nacional"
PREFEITURA_SIOPE = "a prefeitura, que declara os gastos com educação ao FNDE"
INEP_CENSO = "as próprias escolas, que respondem ao Censo Escolar do Inep"
ORIGEM_ROTULO: dict[str, tuple[str, str]] = {
    "Inep, Ideb": ("Inep, com a nota do Saeb e a aprovação do Censo Escolar", "planilhas de resultados do Ideb no portal do Inep"),
    "Saeb/Inep": ("Inep, com a prova do Saeb aplicada nas escolas", "resultados do Saeb no portal do Inep"),
    "Inep, resultados do Saeb": ("Inep, com a prova do Saeb aplicada nas escolas", "planilhas de resultados do Saeb no portal do Inep"),
    "Inep, microdados do Saeb": ("Inep, com a prova e os questionários do Saeb", "microdados do Saeb no portal do Inep; as somas por município são do EduTrilha"),
    "Inep": ("Inep", "portal do Inep (planilhas e microdados)"),
    "Inep, indicadores educacionais": ("Inep, com o Censo Escolar e os questionários do Saeb", "planilhas de indicadores educacionais no portal do Inep"),
    "Inep, taxas de rendimento": ("Inep, com a situação final de cada aluno informada pelas escolas", "planilhas de taxas de rendimento no portal do Inep"),
    "Inep, taxas de transição": ("Inep, com o Censo Escolar de dois anos seguidos", "planilhas de taxas de transição no portal do Inep"),
    "Inep, Sinopse Estatística da Educação Básica": ("Inep, com o Censo Escolar", "arquivos da Sinopse Estatística no portal do Inep"),
    "Inep, indicadores do VAAR": ("Inep e FNDE (MEC), que conferem as condições do VAAR", "planilhas dos indicadores do VAAR no portal do Inep"),
    "Indicador Criança Alfabetizada/Inep": ("Inep, com a avaliação de alfabetização do 2º ano", "resultados publicados pelo Inep"),
    "Censo Escolar": (INEP_CENSO, "microdados e resultados do Censo Escolar no portal do Inep"),
    "Censo Escolar e IBGE": (f"{INEP_CENSO}; e o IBGE (população)", "portal do Inep e Sidra do IBGE; a divisão é conta do EduTrilha"),
    "Censo Escolar, IBGE e Inep": (f"{INEP_CENSO}; o IBGE; o Inep", "portal do Inep e Sidra do IBGE"),
    "Censo Demográfico 2022, IBGE": ("IBGE, com o Censo Demográfico 2022", "Sidra do IBGE (API de agregados)"),
    "Censo IBGE": ("IBGE, com o Censo Demográfico 2022", "Sidra do IBGE (API de agregados)"),
    "IBGE": ("IBGE", "Sidra do IBGE (API de agregados)"),
    "Siope": (PREFEITURA_SIOPE, "dados abertos do SIOPE (FNDE)"),
    "FNDE": ("FNDE e Tesouro Nacional, que repassam o Fundeb e os programas; e a prefeitura, que declara o que recebeu", "páginas e planilhas do FNDE e Siconfi"),
    "FNDE, liberações": ("FNDE, que paga os programas federais da educação", "consulta pública de liberações do FNDE"),
    "FNDE, PDDE Info": ("FNDE, com a prestação de contas das escolas e da prefeitura", "PDDE Info, consulta do FNDE por escola"),
    "PNCP, Portal Nacional de Contratações Públicas": ("A prefeitura, que publica as suas compras e o resultado no portal federal",
                                                       "PNCP, consulta de contratações e resultados"),
    "Siconfi": (PREFEITURA_TESOURO, "Siconfi (Tesouro Nacional), balanço anual DCA"),
    "Tesouro/Siconfi": (PREFEITURA_TESOURO, "Siconfi (Tesouro Nacional), balanço anual DCA"),
    "Tesouro Nacional": (PREFEITURA_TESOURO, "Siconfi (Tesouro Nacional)"),
    "Tesouro e IBGE": (f"{PREFEITURA_TESOURO}; e o IBGE (população)", "Siconfi e Sidra do IBGE; a divisão é conta do EduTrilha"),
    "Siconfi, Matriz de Saldos Contábeis": (PREFEITURA_TESOURO, "API do Siconfi, Matriz de Saldos Contábeis de dezembro"),
    "Sefaz-AL, Índices de Participação dos Municípios no ICMS": ("Sefaz-AL, com a nota da educação calculada pela Seduc e pela Seplag de Alagoas",
                                                                 "portaria da Sefaz-AL no Diário Oficial de Alagoas (Anexo II); o valor em reais é estimativa do EduTrilha"),
    "Todos pela Educação": ("Todos pela Educação, que define o corte de aprendizado adequado", "publicações do Todos pela Educação"),
    "RAIS": ("Ministério do Trabalho, com o que os empregadores declaram", "cópia da RAIS na base de dados do NEES (Ufal)"),
    "MDS": ("Ministério do Desenvolvimento Social (Cadastro Único, Bolsa Família, BPC)", "VIS DATA do MDS"),
    "MDS e MEC": ("Ministério do Desenvolvimento Social e Ministério da Educação", "VIS DATA do MDS e dados do MEC"),
    "estimativa EduTrilha pela regra do VAAR": ("EduTrilha, pela regra do VAAR, com dados do Inep e do FNDE", "conta do EduTrilha"),
    "Portal da Transparência de Maceió": ("Prefeitura de Maceió, que publica os contratos", "Portal da Transparência da Prefeitura de Maceió"),
    "Diário Oficial de Maceió (Querido Diário)": ("Prefeitura de Maceió, no Diário Oficial", "Querido Diário (Open Knowledge Brasil)"),
}

_ROTULO = re.compile(r"Fonte: (?:\[([^\]]+)\]\([^)]*\)|([^\[\]\n.;]+?)(?=[.;]\s|[.;]?$))", re.M)


def rotulos(texto: str) -> list[str]:
    """Os rótulos de fonte citados no texto, na ordem da primeira vez."""
    vistos: list[str] = []
    for m in _ROTULO.finditer(texto):
        r = (m.group(1) or m.group(2) or "").strip()
        if r and r not in vistos:
            vistos.append(r)
    return vistos


def secao_origens(texto: str, titulo: str) -> list[str]:
    """Seção do fim da ficha: para cada fonte citada, quem produz o dado e de onde o EduTrilha tirou, com o link."""
    linhas = []
    for r in rotulos(texto):
        if r not in ORIGEM_ROTULO:
            continue
        produz, extraido = ORIGEM_ROTULO[r]
        linhas.append(f"- **{r}:** quem produz o dado: {produz}. De onde o EduTrilha tirou: {extraido}."
                      + (f" Link: {u}" if (u := url(r)) else ""))
    if not linhas:
        return []
    return [f"## {titulo}", "Quem produz o dado e de onde o EduTrilha tirou são coisas diferentes. Exemplo: o Fundeb recebido é "
            "declarado pela prefeitura ao Tesouro Nacional e tirado do Siconfi.", *linhas, ""]

"""Montador: das bases em ``conhecimento/`` aos materiais do pacote (spec 20270101-0050, D2).

Roda no repositório, nunca em produção (a imagem não leva ``conhecimento/``)::

    python -m deeptutor.edutrilha.exemplos.montar pme_maceio

Cada base vira uma cópia legível: o título do cenário no lugar do título da base, um cabeçalho com a origem e a data,
sem as linhas "Contexto:" (repetem o recorte para a busca) e com "Uso:" trocado por "Para que serve:". Ao fim, os
filtros de segurança olham os materiais e a minuta; se algum pegar, o montador falha e não deixa o pacote pela metade.
"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import re
import sys

from deeptutor.edutrilha.exemplos import pacote, seguranca

CONHECIMENTO = Path(__file__).resolve().parents[3] / "conhecimento"

_CONTEXTO_LINHA = re.compile(r"^Contexto: .*\n?", re.MULTILINE)
_CONTEXTO_NO_FIM = re.compile(r"(?<=[.)])[ \t]+Contexto: [^\n]*$", re.MULTILINE)
_USO = re.compile(r"^Uso: ", re.MULTILINE)
_TITULO = re.compile(r"\A\s*# [^\n]*\n")
_ARQUIVO = re.compile(r"`([^`\s]*\.md)`")


def _trocar_arquivos(texto: str, titulos: dict[str, str]) -> str:
    """Nome de arquivo da base (`…-saeb-niveis.md`) → título do material da coleção, ou "outro material do Tutor"."""

    return _ARQUIVO.sub(lambda m: titulo_do_arquivo(m.group(1), titulos), texto)


def titulo_do_arquivo(nome: str, titulos: dict[str, str]) -> str:
    """Um nome de arquivo da base → ``"título"`` do material da coleção, ou "outro material do Tutor (…)"."""
    nome = nome.rsplit("/", 1)[-1].lstrip("…").lstrip("-")
    for arquivo, titulo in titulos.items():
        if arquivo.endswith(nome):
            return f'"{titulo}"'
    legivel = re.sub(r"^(\d{7}-[a-z]+-|[A-Z]{2}-)", "", nome[:-3]).replace("-", " ")
    return f"outro material do Tutor ({legivel})"


def _sem_secoes(texto: str, titulos: tuple[str, ...]) -> str:
    """Tira as seções ``## `` cujo título começa por um dos ``titulos`` (até a próxima ``## `` ou o fim)."""
    if not titulos:
        return texto
    saida: list[str] = []
    pulando = False
    for linha in texto.split("\n"):
        if linha.startswith("## "):
            pulando = any(linha[3:].startswith(t) for t in titulos)
        if not pulando:
            saida.append(linha)
    return "\n".join(saida)


def limpar(
    texto: str, material: pacote.Material, *, hoje: date | None = None, titulos: dict[str, str] | None = None
) -> str:
    """Base → material legível (ver a docstring do módulo). ``titulos``: arquivo da base → título no cenário."""
    texto = _sem_secoes(texto, material.remover)
    for de, para in material.trocar:
        texto = texto.replace(de, para)
    texto = _trocar_arquivos(texto, titulos or {})
    texto = _CONTEXTO_NO_FIM.sub("", texto)
    texto = _CONTEXTO_LINHA.sub("", texto)
    texto = _USO.sub("Para que serve: ", texto)
    texto = _TITULO.sub("", texto, count=1)
    dia = (hoje or date.today()).strftime("%d/%m/%Y")
    cabecalho = (
        f"# {material.titulo}\n\n"
        f"> Material do Tutor EduTrilha, copiado das bases de dados do Tutor em {dia}. Os números trazem a fonte "
        "no próprio texto. É material de trabalho: confira nos sistemas oficiais antes de publicar.\n\n"
    )
    corpo = re.sub(r"\n{3,}", "\n\n", texto).strip()
    return cabecalho + corpo + "\n"


def conferir(cen: pacote.Cenario) -> list[str]:
    """Filtros de segurança em todo o texto do pacote: materiais ``.md``, páginas da minuta e conversas."""
    achados: list[str] = []
    arquivos = [cen.caminho_material(m) for m in cen.materiais if cen.caminho_material(m).suffix == ".md"]
    arquivos += [cen.caminho_pagina(p) for p in cen.paginas]
    arquivos += [cen.caminho_conversas]
    for arquivo in arquivos:
        if not arquivo.exists():
            continue
        for achado in seguranca.problemas(
            arquivo.read_text(encoding="utf-8"), nomes_bloqueados=cen.nomes_bloqueados
        ):
            achados.append(f"{arquivo.relative_to(cen.pasta)}: {achado}")
    return achados


def montar(nome: str, *, conhecimento: Path = CONHECIMENTO, pasta: Path | None = None) -> list[Path]:
    """Gera ``materiais/*.md`` a partir das bases e confere o pacote inteiro. Devolve os arquivos gravados."""
    cen = pacote.carregar(nome, pasta)
    prontos: dict[Path, str] = {}
    titulos = {Path(m.origem).name: m.titulo for m in cen.materiais if m.origem}
    for material in cen.materiais:
        if not material.origem:
            continue  # arquivo baixado (a lei): fica como está
        origem = conhecimento / material.origem
        prontos[cen.caminho_material(material)] = limpar(origem.read_text(encoding="utf-8"), material, titulos=titulos)
    achados = [
        f"materiais/{destino.name}: {achado}"
        for destino, texto in prontos.items()
        for achado in seguranca.problemas(texto, nomes_bloqueados=cen.nomes_bloqueados)
    ]
    if achados:
        raise seguranca.PacoteInseguro("\n".join(achados))
    for destino, texto in prontos.items():
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
    achados = conferir(cen)
    if achados:
        raise seguranca.PacoteInseguro("\n".join(achados))
    return list(prontos)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("cenario")
    args = parser.parse_args(argv)
    try:
        gravados = montar(args.cenario)
    except seguranca.PacoteInseguro as exc:
        print(f"O pacote não passou nos filtros:\n{exc}", file=sys.stderr)
        return 1
    for caminho in gravados:
        print(f"ok  {caminho.name}  {caminho.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

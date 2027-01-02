"""Montador: das bases em ``conhecimento/`` aos materiais do pacote (spec 20270101-0050, D2).

Roda no repositório, nunca em produção (a imagem não leva ``conhecimento/``)::

    python -m deeptutor.edutrilha.exemplos.montar pme_maceio [--pdfs <pasta com os PDFs originais>]

Cada base vira uma cópia legível: o título do cenário no lugar do título da base, um cabeçalho com a origem e a data,
sem as linhas "Contexto:" (repetem o recorte para a busca) e com "Uso:" trocado por "Para que serve:". Ao fim, os
filtros de segurança olham os materiais e a minuta; se algum pegar, o montador falha e não deixa o pacote pela metade.

PDFs oficiais (spec 20270101-1638, D2): com ``--pdfs``, cada material com ``original`` é lido da pasta, comprimido
quando pesa e conferido (texto extraível, tamanho, filtros) antes de ir para ``materiais/``.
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


# --- PDFs oficiais (spec 20270101-1638, D2) ---------------------------------------------------------------------

COMPRIMIR_ACIMA = 1024 * 1024
SEGUNDA_PASSADA_ACIMA = 3 * 1024 * 1024  # ainda pesado depois da primeira: imagens a 100 dpi
TETO = 5 * 1024 * 1024
FRACAO_COM_TEXTO = 0.8
_MIN_CARACTERES = 50  # página com menos que isso conta como sem texto (capa, imagem)


class PdfRecusado(Exception):
    """O PDF não serve para a coleção: escaneado, grande demais ou barrado pelos filtros."""


def _texto_das_paginas(caminho: Path) -> list[str]:
    import pymupdf

    with pymupdf.open(caminho) as doc:
        return [pagina.get_text() for pagina in doc]


def _comprimir(origem: Path, destino: Path) -> None:
    import pymupdf

    for limiar, alvo, qualidade in ((160, 130, 70), (120, 100, 60)):
        with pymupdf.open(origem) as doc:
            doc.rewrite_images(dpi_threshold=limiar, dpi_target=alvo, quality=qualidade)
            doc.save(destino, garbage=4, deflate=True, clean=True)
        if destino.stat().st_size <= SEGUNDA_PASSADA_ACIMA:
            return


def _recortar(origem: Path, destino: Path, paginas: str) -> None:
    """Só as páginas ``"a-b"`` (contadas de 1) do original."""
    import pymupdf

    with pymupdf.open(origem) as doc:
        doc.select(_intervalo(paginas))
        doc.save(destino, garbage=4, deflate=True)


AVISO_OCULTA = (
    "Página retirada do exemplo do Tutor EduTrilha: o expediente traz nomes de pessoas. "
    "O documento completo está na fonte indicada na coleção."
)


def _intervalo(paginas: str) -> list[int]:
    """``"4-6"`` ou ``"4"`` → índices de 0 (páginas 4, 5 e 6)."""
    inicio, _, fim = paginas.partition("-")
    return list(range(int(inicio) - 1, int(fim or inicio)))


def _ocultar(origem: Path, destino: Path, paginas: str) -> None:
    """Apaga o conteúdo das páginas (texto e imagens) e escreve o aviso; a contagem de páginas não muda."""
    import pymupdf

    with pymupdf.open(origem) as doc:
        for i in _intervalo(paginas):
            pagina = doc[i]
            pagina.add_redact_annot(pagina.rect, fill=(1, 1, 1))
            pagina.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_REMOVE)
            caixa = pymupdf.Rect(pagina.rect.x0 + 60, pagina.rect.y0 + 120, pagina.rect.x1 - 60, pagina.rect.y1 - 120)
            pagina.insert_textbox(caixa, AVISO_OCULTA, fontsize=13, fontname="helv", align=pymupdf.TEXT_ALIGN_CENTER)
        # Sem deflate de imagens e fontes o arquivo quase dobra (3 → 5,4 MB no PME de Maceió).
        doc.save(destino, garbage=4, deflate=True, deflate_images=True, deflate_fonts=True, use_objstms=1)


def preparar_pdf(origem: Path, destino: Path, *, paginas: str = "", ocultar: str = "") -> dict[str, object]:
    """Copia o PDF para ``destino`` (recortado em ``paginas``, comprimido se passar de 1 MB) e confere.

    Recusa sem gravar nada.
    """
    import shutil
    import tempfile

    with tempfile.TemporaryDirectory() as pasta:
        provisorio = Path(pasta) / destino.name
        if paginas:
            recorte = Path(pasta) / f"recorte-{origem.name}"
            _recortar(origem, recorte, paginas)
            origem = recorte
        comprimido = origem.stat().st_size > COMPRIMIR_ACIMA
        if comprimido:
            _comprimir(origem, provisorio)
            if provisorio.stat().st_size >= origem.stat().st_size:
                shutil.copyfile(origem, provisorio)
                comprimido = False
        else:
            shutil.copyfile(origem, provisorio)
        if ocultar:
            # Depois da compressão: cobrir antes muda as imagens e a compressão rende menos.
            oculto = Path(pasta) / f"oculto-{destino.name}"
            _ocultar(provisorio, oculto, ocultar)
            shutil.move(oculto, provisorio)
        tamanho = provisorio.stat().st_size
        if tamanho > TETO:
            raise PdfRecusado(f"{origem.name}: {tamanho / 1e6:.1f} MB depois da compressão (teto 5 MB)")
        paginas = _texto_das_paginas(provisorio)
        com_texto = sum(1 for t in paginas if len(t.strip()) >= _MIN_CARACTERES)
        # Uma página sem texto (capa, contracapa) sempre pode; o resto segue a fração.
        if not paginas or (len(paginas) - com_texto > 1 and com_texto / len(paginas) < FRACAO_COM_TEXTO):
            raise PdfRecusado(f"{origem.name}: só {com_texto} de {len(paginas)} páginas com texto (escaneado?)")
        # Nomes de autoridades dos documentos oficiais ficam; a lista de bloqueio vale para o que nós escrevemos.
        achados = [f"p. {n}: {a}" for n, t in enumerate(paginas, 1) for a in seguranca.problemas(t)]
        if achados:
            raise PdfRecusado(f"{origem.name}: " + "; ".join(achados[:5]))
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(provisorio, destino)
    return {"paginas": len(paginas), "com_texto": com_texto, "bytes": tamanho, "comprimido": comprimido}


def preparar_pdfs(cen: pacote.Cenario, pasta_pdfs: Path) -> list[tuple[Path, dict[str, object]]]:
    """Todos os materiais com ``original``: da pasta de origem para ``materiais/``."""
    feitos = []
    for material in cen.materiais:
        if not material.original:
            continue
        destino = cen.caminho_material(material)
        feitos.append(
            (destino, preparar_pdf(pasta_pdfs / material.original, destino, paginas=material.paginas, ocultar=material.ocultar))
        )
    return feitos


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
    parser.add_argument("--pdfs", type=Path, help="pasta com os PDFs originais (campo original do cenario.yaml)")
    args = parser.parse_args(argv)
    if args.pdfs:
        try:
            for destino, info in preparar_pdfs(pacote.carregar(args.cenario), args.pdfs):
                print(
                    f"pdf {destino.name}  {int(info['bytes']) // 1024} KB  {info['com_texto']}/{info['paginas']} p."
                    + ("  (comprimido)" if info["comprimido"] else "")
                )
        except PdfRecusado as exc:
            print(f"PDF recusado: {exc}", file=sys.stderr)
            return 1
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

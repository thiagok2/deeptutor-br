"""Monta um livro do professor a partir de arquivos .md, sem IA (spec 20270102-1141-livros-do-5ano-e-livretos).

Uso (na raiz do deeptutor-br):
    .venv/bin/python livros/scripts/montar_livro.py livros/5ano/lp-serie             # confere e mostra o plano
    .venv/bin/python livros/scripts/montar_livro.py livros/5ano/lp-serie --aplicar   # grava no espaço do admin

A pasta tem ``livro.yaml`` e um .md por capítulo. No capítulo:

- ``# Título`` é o nome do capítulo; o texto até o primeiro ``##`` é a abertura;
- cada ``## Título`` abre uma seção;
- ``> **Atenção:** …`` (ou **Dica:**, **Para guardar:**, **Resumo:**) vira destaque; outras citações são texto comum;
- um bloco ``svg`` ou ``mermaid`` vira figura;
- ``{{comum: nome}}`` inclui ``livros/comuns/nome.md``.

O id do livro fica em ``livro.yaml`` e não muda: montar de novo troca só o texto, e capa, ficha e publicação ficam. Livro
sem a marca deste script é recusado.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import hashlib
from pathlib import Path
import re
import sys
from typing import Any

import yaml

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

COMUNS = RAIZ / "livros" / "comuns"
MARCA = "edutrilha_livro_texto"
TOLERANCIA = 0.20
DESTAQUES = {
    "Atenção": "common_pitfall",
    "Dica": "tip",
    "Para guardar": "key_idea",
    "Resumo": "summary",
}
ESTACOES = ("Insuficiente", "Básico", "Proficiente", "Avançado")
NIVEIS = ("Precisa de apoio", "No caminho", "Avançando")
EXIGIDO_POR_DESCRITOR = ("**Erro mais comum", "**Atividade", "*Adaptação:*", *(f"**{e}" for e in ESTACOES))


@dataclass
class Capitulo:
    chave: str
    titulo: str
    blocos: list[tuple[str, dict[str, Any]]] = field(default_factory=list)
    texto: str = ""


@dataclass
class Livro:
    pasta: Path
    dados: dict[str, Any]
    capitulos: list[Capitulo]

    @property
    def palavras(self) -> int:
        return sum(contar_palavras(c.texto) for c in self.capitulos)


def contar_palavras(texto: str) -> int:
    """O que o professor lê: sem o código das figuras nem os sinais do Markdown."""
    sem_codigo = re.sub(r"```.*?```", " ", texto, flags=re.S)
    return len(re.findall(r"\w+(?:[-.,]\w+)*", sem_codigo))


# ── Ler ─────────────────────────────────────────────────────────────────────


def incluir_comuns(texto: str, comuns: Path) -> str:
    def trocar(m: re.Match[str]) -> str:
        caminho = comuns / f"{m.group(1)}.md"
        if not caminho.is_file():
            raise ValueError(f"parte comum não encontrada: {m.group(1)}")
        return caminho.read_text(encoding="utf-8").strip()

    return re.sub(r"^\{\{comum:\s*([\w-]+)\s*\}\}$", trocar, texto, flags=re.M)


def _quebras(texto: str) -> str:
    """Mantém as linhas das citações (falas, cartazes, quadros); o Markdown juntaria tudo num parágrafo só."""
    texto = re.sub(r"(?<=\d) (?=\d{3}\b)", "\u00a0", texto)  # 7 290 não se parte no fim da linha
    return re.sub(r"^(> ?\S.*?) *\n(?=> ?\S)", r"\1  \n", texto, flags=re.M)


def _partes(texto: str) -> list[tuple[str, dict[str, Any]]]:
    """Separa figuras e destaques do texto corrido, na ordem em que aparecem."""
    nomes = "|".join(DESTAQUES)
    destaque = re.compile(rf"^> \*\*(?P<rotulo>{nomes}):\*\* (?P<corpo>.*(?:\n>.*)*)", re.M)
    figura = re.compile(r"^```(svg|mermaid)\n(.*?)\n```$", re.M | re.S)
    saida: list[tuple[str, dict[str, Any]]] = []

    def corrido(trecho: str) -> None:
        pos = 0
        for m in destaque.finditer(trecho):
            if trecho[pos : m.start()].strip():
                saida.append(("texto", {"content": _quebras(trecho[pos : m.start()].strip())}))
            corpo = re.sub(r"^> ?", "", m.group("corpo"), flags=re.M).strip()
            corpo = corpo[:1].upper() + corpo[1:]
            rotulo = m.group("rotulo")
            saida.append(("destaque", {"variant": DESTAQUES[rotulo], "label": rotulo, "body": corpo}))
            pos = m.end()
        if trecho[pos:].strip():
            saida.append(("texto", {"content": _quebras(trecho[pos:].strip())}))

    pos = 0
    for m in figura.finditer(texto):
        corrido(texto[pos : m.start()])
        saida.append(
            (
                "figura",
                {
                    "render_type": m.group(1),
                    "code": {"language": m.group(1), "content": m.group(2)},
                    "description": "",
                    "chart_type": "",
                },
            )
        )
        pos = m.end()
    corrido(texto[pos:])
    return saida


def ler_capitulo(chave: str, bruto: str) -> Capitulo:
    m = re.match(r"\s*# (.+)\n", bruto)
    if not m:
        raise ValueError(f"{chave}: falta o título (# …) na primeira linha")
    corpo = bruto[m.end() :]
    cap = Capitulo(chave, m.group(1).strip(), texto=corpo)
    for trecho in re.split(r"^(?=## )", corpo, flags=re.M):
        if not trecho.strip():
            continue
        secao = trecho.startswith("## ")
        for tipo, payload in _partes(trecho):
            if tipo == "texto" and secao and payload["content"].startswith("## "):
                titulo = payload["content"].splitlines()[0][3:].strip()
                # O leitor desenha a seção a partir do corpo; o título vai um degrau abaixo, como no LP 9º.
                payload = {
                    "format": "section",
                    "intro": "",
                    "subsections": [{"heading": titulo, "role": "core", "body": "#" + payload["content"]}],
                    "key_takeaway": "",
                }
                tipo = "secao"
            cap.blocos.append((tipo, payload))
    return cap


def ler_livro(pasta: Path, comuns: Path | None = None) -> Livro:
    dados = yaml.safe_load((pasta / "livro.yaml").read_text(encoding="utf-8"))
    capitulos = []
    for nome in dados["capitulos"]:
        bruto = (pasta / f"{nome}.md").read_text(encoding="utf-8")
        capitulos.append(ler_capitulo(nome, incluir_comuns(bruto, comuns or COMUNS)))
    return Livro(pasta, dados, capitulos)


# ── Conferir (D5) ───────────────────────────────────────────────────────────


def habilidades_da_base(pastas: list[str]) -> set[str]:
    achadas: set[str] = set()
    for p in pastas:
        for arq in (RAIZ / "especialistas" / "base" / p).glob("*.md"):
            achadas |= set(re.findall(r"\bE[FI]\d{2}[A-Z]{2}\d{2}\b", arq.read_text(encoding="utf-8")))
    return achadas


def conferir(livro: Livro, habilidades: set[str] | None = None) -> list[str]:
    """Problemas que impedem a montagem; lista vazia quando está tudo certo."""
    d = livro.dados
    problemas: list[str] = []
    todo = "\n".join(f"# {c.titulo}\n{c.texto}" for c in livro.capitulos)

    alvo = int(d["palavras"])
    if abs(livro.palavras - alvo) > alvo * TOLERANCIA:
        problemas.append(f"tamanho: {livro.palavras} palavras, fora de {alvo} ± {TOLERANCIA:.0%}")

    ano = str(d["ano"])
    for outro in re.findall(r"\b(\d)º ano\b", todo):
        if outro == "9" and ano != "9º":
            problemas.append("sobra do 9º ano no texto")
            break
    for padrao, nome in ((r"\{\{", "marca {{"), (r"\b[\w-]+\.md\b", "nome de arquivo"), (r"\bDESDP\b", "sigla interna")):
        if re.search(padrao, todo):
            problemas.append(f"{nome} no texto")
    if d.get("preliminar", True) and "versão preliminar" not in todo.lower():
        problemas.append("falta o aviso de versão preliminar")

    descritores = list(d.get("descritores") or [])
    for desc in descritores:
        secoes = re.findall(rf"^## {desc}:.*?(?=^## |\Z)", todo, re.M | re.S)
        if len(secoes) != 1:
            problemas.append(f"{desc}: {len(secoes)} seções (esperada 1)")
            continue
        for item in EXIGIDO_POR_DESCRITOR:
            if item not in secoes[0]:
                problemas.append(f"{desc}: falta {item.strip('*')}")
    if descritores:
        for citado in sorted(set(re.findall(r"\bD\d+\b", todo)) - set(descritores)):
            problemas.append(f"descritor de outra matriz: {citado}")

    if habilidades is None:
        habilidades = habilidades_da_base(list(d.get("bases") or []))
    for h in sorted(set(re.findall(r"\bE[FI]\d{2}[A-Z]{2}\d{2}\b", todo)) - habilidades):
        problemas.append(f"habilidade fora da base: {h}")

    if not descritores and re.search(r"\bestaç(?:ão|ões)\b", todo, re.I):
        problemas.append("estações em livro sem descritores")
    if d["tipo"] == "livreto" and ano in ("3º", "4º", "6º", "7º", "8º"):
        problemas += [f"falta o nível {n}" for n in NIVEIS if n not in todo]
    elif any(f"**{n}" in todo for n in NIVEIS):
        problemas.append("os 3 níveis só valem do 3º ao 8º, menos no 5º")
    return problemas


# ── Gravar (D2) ─────────────────────────────────────────────────────────────


def _acervo():
    from deeptutor.book.storage import BookStorage
    from deeptutor.multi_user.paths import get_admin_path_service

    return BookStorage(path_service=get_admin_path_service())


def _id(prefixo: str, *partes: str) -> str:
    """Id estável: o progresso de leitura continua valendo quando o livro é montado de novo."""
    return f"{prefixo}_{hashlib.sha256('/'.join(partes).encode()).hexdigest()[:10]}"


def gravar(livro: Livro, acervo: Any = None) -> str:
    from deeptutor.book.models import (
        Block,
        BlockStatus,
        BlockType,
        Book,
        BookStatus,
        Chapter,
        ContentType,
        Page,
        PageStatus,
        Spine,
    )

    acervo = acervo or _acervo()
    d = livro.dados
    book_id = str(d["id"])
    if not re.fullmatch(r"bk_[a-z0-9]{6,40}", book_id):
        raise ValueError(f"id inválido em livro.yaml: {book_id}")
    marca = str(d["marca"])
    existente = acervo.load_book(book_id) if acervo.book_exists(book_id) else None
    if acervo.book_exists(book_id) and (existente is None or (existente.metadata or {}).get(MARCA) != marca):
        raise ValueError(f"{book_id} existe e não foi montado por este script a partir de {marca}")

    book = existente or Book(id=book_id, title=d["titulo"], language="pt")
    book.title, book.description = d["titulo"], d["descricao"]
    book.status = BookStatus.READY
    metadata = dict(book.metadata or {})
    metadata.update({MARCA: marca, "lazy_compile": False})
    # A ficha só nasce aqui; depois disso, o que foi mudado pela tela fica.
    metadata.setdefault("edutrilha_ficha", {"tipo": d["tipo"], "componente": d["componente"], "ano": d["ano"]})
    book.metadata = metadata

    tipos = {
        "texto": BlockType.TEXT,
        "secao": BlockType.SECTION,
        "destaque": BlockType.CALLOUT,
        "figura": BlockType.FIGURE,
    }
    capitulos, paginas = [], []
    for i, cap in enumerate(livro.capitulos):
        ch = Chapter(
            id=_id("ch", book_id, cap.chave), title=cap.titulo, content_type=ContentType.THEORY, order=i
        )
        pg = Page(
            id=_id("pg", book_id, cap.chave),
            book_id=book_id,
            chapter_id=ch.id,
            title=cap.titulo,
            content_type=ContentType.THEORY,
            status=PageStatus.READY,
            order=i,
            blocks=[
                Block(
                    id=_id("bl", book_id, cap.chave, str(n)),
                    type=tipos[tipo],
                    status=BlockStatus.READY,
                    payload=payload,
                    metadata={MARCA: True},
                )
                for n, (tipo, payload) in enumerate(cap.blocos)
            ],
        )
        ch.page_ids.append(pg.id)
        capitulos.append(ch)
        paginas.append(pg)

    book.page_count, book.chapter_count = len(paginas), len(capitulos)
    acervo.ensure_book_root(book_id)
    acervo.save_book(book)
    acervo.save_spine(Spine(book_id=book_id, chapters=capitulos))
    novas = {p.id for p in paginas}
    for velha in acervo.list_pages(book_id):
        if velha.id not in novas:
            acervo.delete_page(book_id, velha.id)
    for p in paginas:
        acervo.save_page(p)
    return book_id


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("pasta", type=Path)
    p.add_argument("--aplicar", action="store_true", help="grava; sem isto, só confere")
    args = p.parse_args(argv)
    livro = ler_livro(args.pasta)
    print(f"{livro.dados['titulo']} ({livro.dados['id']}): {livro.palavras} palavras")
    for c in livro.capitulos:
        figuras = sum(1 for t, _ in c.blocos if t == "figura")
        print(f"  {contar_palavras(c.texto):>6}  {len(c.blocos):>3} blocos, {figuras} figura(s)  {c.titulo}")
    problemas = conferir(livro)
    for x in problemas:
        print("PROBLEMA:", x)
    if problemas:
        return 1
    if args.aplicar:
        print("gravado:", gravar(livro))
    else:
        print("conferido; nada gravado (use --aplicar)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Gera as páginas das fontes do parceiro do gestor (spec 20261224-0154-fontes-rastreaveis, design D3 a D6).

Uso (da raiz do repositório):
    .venv/bin/python specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py             # gera as páginas
    .venv/bin/python specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py --situacao  # só diz o que falta (R5.1)

Lê cada arquivo-fonte do escopo (as bases do parceiro de Maceió, pelo bases.yaml) e a sua anotação
(`<nome>.anotacao.yaml`, ao lado do .md, escrita pela leitura crítica). Não chama IA e não escreve em conhecimento/.
Grava em web/features/edutrilha/fontes/geradas/ um JSON por arquivo e o indice.json, e nesta pasta o alertas.md.
A saída não depende da hora da execução: rodar de novo sem mudança gera os mesmos bytes (P4).
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
GESTOR = RAIZ / "conhecimento" / "gestor"
SAIDA = RAIZ / "web" / "features" / "edutrilha" / "fontes" / "geradas"
LINKS_OFICIAIS = AQUI / "links-oficiais.yaml"
ALERTAS = AQUI / "alertas.md"

# Piloto: as bases do parceiro de Maceió (bases.yaml: maceio, comum, ficha-maceio).
BASES_DO_PILOTO = ("maceio", "comum", "ficha-maceio")

OBSERVATORIO = "https://edutrilha.com.br/observatorio"
# Formatos do Observatório que uma anotação pode usar (design D5 e "links_extra").
FORMATO_OBSERVATORIO = re.compile(
    r"^https://edutrilha\.com\.br/observatorio/("
    r"escola/\d{8}"
    r"|municipio/\d{7}(/(rede|plano|financiamento|demografia))?"
    r"|comparar/\d{7}/\d{7}"
    r"|uf/\d{2}(/plano-municipal)?"
    r")$"
)
INEP_NO_TITULO = re.compile(r"\(INEP (\d{8})\)")
ESCOLA_COM_INEP = re.compile(r"([A-ZÀ-Ý][^:;,()\[\]\n]*?) \(INEP (\d{8})\)")
IBGE = re.compile(r"IBGE (\d{7})")
LINK_MD = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
URL_SOLTA = re.compile(r"https?://[^\s)>\]\"'`]+")
# P7: CPF formatado (000.000.000-00) ou onze dígitos seguidos.
CPF = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b|(?<![\d.,])\d{11}(?![\d.,])")


class ErroDaFonte(Exception):
    """Algo que não pode ir para a página (link inventado, dado de pessoa)."""


# ---------------------------------------------------------------- escopo


def arquivos_do_escopo() -> list[Path]:
    manifesto = yaml.safe_load((GESTOR / "bases.yaml").read_text(encoding="utf-8"))
    fora = set(manifesto.get("fora_da_busca") or [])
    achados: set[Path] = set()
    for chave in BASES_DO_PILOTO:
        base = manifesto["bases"][chave]
        pastas = base.get("pastas") or [base["pasta"]]
        for pasta in pastas:
            achados.update((GESTOR / pasta).glob(base.get("padrao", "*.md")))
        achados.update(GESTOR / extra for extra in base.get("extras") or [])
    return sorted(p for p in achados if p.name not in fora)


def caminho_da_anotacao(md: Path) -> Path:
    return md.with_name(md.stem + ".anotacao.yaml")


def sha256(md: Path) -> str:
    return hashlib.sha256(md.read_bytes()).hexdigest()


def situacao(md: Path) -> str:
    anot = caminho_da_anotacao(md)
    if not anot.exists():
        return "sem anotação"
    dados = yaml.safe_load(anot.read_text(encoding="utf-8")) or {}
    return "ok" if dados.get("sha256") == sha256(md) else "anotação velha"


# ---------------------------------------------------------------- texto


def secoes(linhas: list[str]) -> list[tuple[str | None, list[str]]]:
    """Divide em blocos por título ##: [(titulo_ou_None, linhas)]. O título fica na primeira linha do bloco."""
    blocos: list[tuple[str | None, list[str]]] = [(None, [])]
    for linha in linhas:
        if linha.startswith("## "):
            blocos.append((linha[3:].strip(), [linha]))
        else:
            blocos[-1][1].append(linha)
    return blocos


def esconder(texto: str, regras: list[dict]) -> str:
    linhas = texto.split("\n")
    # `onde: secoes` vale só dentro das seções ##: a apresentação abaixo do título fica (ex.: o primeiro "Contexto:").
    em_tudo = [r["linha_comeca"] for r in regras if r.get("linha_comeca") and r.get("onde", "tudo") == "tudo"]
    nas_secoes = [r["linha_comeca"] for r in regras if r.get("linha_comeca") and r.get("onde") == "secoes"]
    secoes_fora = {r["secao"] for r in regras if r.get("secao")}
    saida: list[str] = []
    for titulo, bloco in secoes(linhas):
        if titulo in secoes_fora:
            continue
        prefixos = em_tudo + (nas_secoes if titulo is not None else [])
        saida.extend(l for l in bloco if not any(l.startswith(p) for p in prefixos))
    return "\n".join(saida)


def ligar_escolas(texto: str) -> str:
    """D5: "Nome (INEP n)" vira link no nome, na primeira vez que a escola aparece em cada seção ##; numa seção que é
    de uma escola (código no título), o link vai uma vez logo abaixo do título."""
    saida: list[str] = []
    vistas: set[str] = set()
    for linha in texto.split("\n"):
        if linha.startswith("## "):
            vistas = set()
            # Seção de uma escola (o código está no título): o link vai logo abaixo do título.
            escola = INEP_NO_TITULO.search(linha)
            if escola:
                vistas.add(escola.group(1))
                saida += [linha, "", f"[Ver a escola no Observatório]({OBSERVATORIO}/escola/{escola.group(1)})"]
                continue
        if linha.startswith("#"):
            saida.append(linha)
            continue

        def trocar(m: re.Match[str]) -> str:
            nome, codigo = m.group(1), m.group(2)
            if codigo in vistas:
                return m.group(0)
            vistas.add(codigo)
            return f"[{nome}]({OBSERVATORIO}/escola/{codigo}) (INEP {codigo})"

        saida.append(ESCOLA_COM_INEP.sub(trocar, linha))
    return "\n".join(saida)


LINHA_SO_DA_ESCOLA = re.compile(
    r"^\s*(?:-\s*\*\*No Observatório:\*\*\s*)?\[(?:Ver a escola no Observatório|página da escola)\]"
    r"\((https://edutrilha\.com\.br/observatorio/escola/\d{8})\)\.?\s*$"
)
NOME_NO_TITULO = re.compile(r"^(#{2,6} )(.+?)( — | \(|$)")


def link_no_titulo(texto: str) -> str:
    """Pedido de 24/12: a linha só com o link da escola logo abaixo do título ("Ver a escola no Observatório",
    "No Observatório: página da escola") sai, e o nome da escola no título vira o link."""
    linhas = texto.split("\n")
    saida: list[str] = []
    i = 0
    while i < len(linhas):
        linha = linhas[i]
        if linha.startswith("##") and "](" not in linha:
            j = i + 1
            while j < len(linhas) and not linhas[j].strip():
                j += 1
            m = LINHA_SO_DA_ESCOLA.match(linhas[j]) if j < len(linhas) else None
            nome = NOME_NO_TITULO.match(linha)
            if m and nome:
                saida.append(f"{nome.group(1)}[{nome.group(2)}]({m.group(1)}){linha[nome.end(2):]}")
                i = j + 1
                continue
        saida.append(linha)
        i += 1
    return "\n".join(saida)


def aplicar_links_extra(texto: str, itens: list[dict], avisos: list[str]) -> str:
    for item in itens:
        url, trecho, secao = item.get("url", ""), item.get("trecho", ""), item.get("secao")
        if not FORMATO_OBSERVATORIO.match(url):
            avisos.append(f"link fora dos formatos do Observatório, ignorado: {url}")
            continue
        blocos = secoes(texto.split("\n"))
        feito = False
        for i, (titulo, bloco) in enumerate(blocos):
            if secao is not None and titulo != secao:
                continue
            corpo = "\n".join(bloco)
            if trecho and trecho in corpo:
                blocos[i] = (titulo, corpo.replace(trecho, f"[{trecho}]({url})", 1).split("\n"))
                feito = True
                break
        if feito:
            texto = "\n".join(l for _, b in blocos for l in b)
        else:
            avisos.append(f"trecho não encontrado, link ignorado: {trecho!r} (seção {secao!r})")
    return texto


def aplicar_fontes_oficiais(texto: str, itens: list[dict], oficiais: dict, avisos: list[str]) -> str:
    por_secao: dict[str, list[str]] = {}
    for item in itens:
        nomes = []
        for nome in item.get("links") or []:
            if nome in oficiais:
                nomes.append(nome)
            else:
                avisos.append(f"nome fora de links-oficiais.yaml, ignorado: {nome}")
        if nomes:
            por_secao.setdefault(item["secao"], []).extend(nomes)
    blocos = secoes(texto.split("\n"))
    titulos = {t for t, _ in blocos}
    for secao in por_secao:
        if secao not in titulos:
            avisos.append(f"seção não encontrada para fonte oficial: {secao!r}")
    novos = []
    for titulo, bloco in blocos:
        if titulo in por_secao:
            while bloco and not bloco[-1].strip():
                bloco = bloco[:-1]
            ligacoes = " · ".join(f"[{oficiais[n]['nome']}]({oficiais[n]['url']})" for n in por_secao[titulo])
            bloco = bloco + ["", f"*Fonte oficial: {ligacoes}*", ""]
        novos.append((titulo, bloco))
    return "\n".join(l for _, b in novos for l in b)


def separar_titulo_e_origem(texto: str) -> tuple[str, str, str, str]:
    """(título do .md, apresentação, "Como ler", resto). A apresentação é o primeiro parágrafo abaixo do título."""
    linhas = texto.split("\n")
    titulo = ""
    if linhas and linhas[0].startswith("# "):
        titulo = linhas[0][2:].strip()
        linhas = linhas[1:]
    blocos = secoes(linhas)
    cabeca = "\n".join(blocos[0][1]).strip()
    apresentacao = cabeca.split("\n\n")[0].strip() if cabeca else ""
    sobra_cabeca = cabeca[len(apresentacao):].strip()
    origem, resto = "", []
    for t, bloco in blocos[1:]:
        if t and t.lower() == "como ler" and not origem:
            origem = "\n".join(bloco[1:]).strip()
        else:
            resto.append("\n".join(bloco))
    corpo = "\n".join(([sobra_cabeca, ""] if sobra_cabeca else []) + resto).strip()
    return titulo, apresentacao, origem, corpo


def urls_de(texto: str) -> set[str]:
    return {m.group(2) for m in LINK_MD.finditer(texto)} | set(URL_SOLTA.findall(LINK_MD.sub("", texto)))


def conferir(pagina: dict, original: str, oficiais: dict) -> None:
    """P3 (nenhum link inventado) e P7 (sem CPF). Falha a geração em vez de publicar algo errado."""
    permitidas = urls_de(original) | {o["url"] for o in oficiais.values()}
    for campo in ("apresentacao", "origem", "corpo"):
        for url in urls_de(pagina[campo]):
            url_limpa = url.rstrip(".,;:")
            if url_limpa not in permitidas and not FORMATO_OBSERVATORIO.match(url_limpa):
                raise ErroDaFonte(f"{pagina['arquivo']}: link fora das regras: {url}")
        if CPF.search(pagina[campo]):
            raise ErroDaFonte(f"{pagina['arquivo']}: parece haver um CPF em {campo}")


# ---------------------------------------------------------------- página


def data_do_arquivo(md: Path) -> str | None:
    try:
        saida = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(md)],
            cwd=RAIZ, capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    return saida or None


def ler_oficiais() -> dict[str, dict]:
    grupos = yaml.safe_load(LINKS_OFICIAIS.read_text(encoding="utf-8")) or {}
    return {nome: dados for grupo in grupos.values() for nome, dados in (grupo or {}).items()}


def gerar_pagina(md: Path, oficiais: dict, avisos: list[str]) -> tuple[dict, list[dict]]:
    original = md.read_text(encoding="utf-8")
    anot_path = caminho_da_anotacao(md)
    anot = yaml.safe_load(anot_path.read_text(encoding="utf-8")) if anot_path.exists() else {}
    anot = anot or {}
    estado = situacao(md)

    texto = esconder(original, anot.get("esconder") or [])
    texto = ligar_escolas(texto)
    texto = aplicar_links_extra(texto, anot.get("links_extra") or [], avisos)
    texto = aplicar_fontes_oficiais(texto, anot.get("fontes_oficiais") or [], oficiais, avisos)
    texto = link_no_titulo(texto)
    titulo_md, apresentacao, origem, corpo = separar_titulo_e_origem(texto)

    ibge = IBGE.search(titulo_md + "\n" + apresentacao)
    pagina = {
        "arquivo": md.name,
        "titulo": anot.get("titulo") or titulo_md or md.stem,
        "titulo_original": titulo_md,
        "apresentacao": apresentacao,
        "origem": origem,
        "corpo": corpo,
        "observatorio": f"{OBSERVATORIO}/municipio/{ibge.group(1)}" if ibge else None,
        "atualizado_em": data_do_arquivo(md),
        "situacao": estado,
    }
    conferir(pagina, original, oficiais)
    alertas = [{"arquivo": md.name, **a} for a in anot.get("alertas") or []]
    return pagina, alertas


def gravar_json(caminho: Path, dados) -> None:
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def escrever_alertas(alertas: list[dict]) -> None:
    linhas = [
        "# Alertas da leitura crítica",
        "",
        "> Gerado por `gerar_fontes.py` a partir das anotações. Para o Thiago decidir; esta spec não corrige números (R1.4).",
        "",
    ]
    if not alertas:
        linhas.append("Nenhum alerta.")
    atual = None
    for a in alertas:
        if a["arquivo"] != atual:
            atual = a["arquivo"]
            linhas += ["", f"## {atual}", ""]
        linhas.append(f"- «{a.get('trecho', '')}»: {a.get('nota', '')}")
    ALERTAS.write_text("\n".join(linhas).rstrip() + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    arquivos = arquivos_do_escopo()
    if "--situacao" in argv:
        contagem: dict[str, int] = {}
        for md in arquivos:
            s = situacao(md)
            contagem[s] = contagem.get(s, 0) + 1
            print(f"{s:15} {md.relative_to(GESTOR)}")
        print("\n" + " · ".join(f"{k}: {v}" for k, v in sorted(contagem.items())))
        return 0

    oficiais = ler_oficiais()
    SAIDA.mkdir(parents=True, exist_ok=True)
    indice: dict[str, str] = {}
    todos_alertas: list[dict] = []
    for md in arquivos:
        avisos: list[str] = []
        pagina, alertas = gerar_pagina(md, oficiais, avisos)
        gravar_json(SAIDA / f"{md.stem}.json", pagina)
        indice[md.name] = pagina["titulo"]
        todos_alertas += alertas
        for aviso in avisos:
            print(f"aviso  {md.name}: {aviso}")
        if pagina["situacao"] != "ok":
            print(f"{pagina['situacao']:15} {md.name}")
    # Páginas de arquivos que saíram do escopo não ficam para trás.
    for velho in SAIDA.glob("*.json"):
        if velho.name != "indice.json" and f"{velho.stem}.md" not in indice:
            velho.unlink()
    gravar_json(SAIDA / "indice.json", indice)
    escrever_alertas(todos_alertas)
    destino = SAIDA.relative_to(RAIZ) if SAIDA.is_relative_to(RAIZ) else SAIDA
    print(f"\n{len(indice)} páginas em {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Baixa o texto atualizado das normas federais (Câmara dos Deputados, Legislação Informatizada) e extrai
só os artigos que tocam a escola, literais, para a base nacional do parceiro de normas (spec 20261226-2234, D2).

O Planalto recusa conexão automática; a Câmara publica o mesmo texto consolidado ("normaatualizada").

Uso:
  python3 baixar_normas.py --cache /caminho/cache --saida conhecimento/normas/nacional [--so eca,ldb]
  python3 baixar_normas.py --cache ... --mostrar eca 53 56     # imprime artigos, para conferir

A linha "Na escola" de cada artigo vem de na_escola.py (escrita à mão, conferida contra o texto).
"""
import argparse
import datetime as dt
import html
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from na_escola import NORMAS  # noqa: E402

CAMARA = "https://www2.camara.leg.br/legin/fed/"

INICIO_PARAGRAFO = re.compile(
    r"^(Art\. ?\d|§ ?\d|Parágrafo único|[IVXLC]+ ?[-–]|[a-z]\) |TÍTULO|CAPÍTULO|Seção|Subseção|Pena)"
)
ARTIGO = re.compile(r"^Art\. ?((?:\d\.)?\d+)\s*[º°o]?\s*(-[A-Z])?\.?\s")
CABECALHO = re.compile(r"^(TÍTULO|CAPÍTULO|Seção|Subseção|LIVRO|PARTE)\b")


def baixar(caminho_url, cache):
    nome = os.path.join(cache, caminho_url.rsplit("/", 1)[-1])
    if not os.path.exists(nome):
        # norma sem alteração não tem "texto atualizado": a Câmara só publica a "norma"
        for url in (caminho_url, caminho_url.replace("-normaatualizada-", "-norma-")):
            req = urllib.request.Request(CAMARA + url, headers={"User-Agent": "Mozilla/5.0"})
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    dados = r.read()
                break
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
        else:
            raise SystemExit(f"não achei {caminho_url}")
        # a página "norma" só aponta para a publicação original (lei nunca alterada: o original é o vigente)
        m = re.search(rb'href="([^"]*publicacaooriginal[^"]*)"', dados)
        if not re.search(rb"Art\.\s*1", dados) and m:
            orig = caminho_url.rsplit("/", 1)[0] + "/" + m.group(1).decode().rsplit("/", 1)[-1]
            req = urllib.request.Request(CAMARA + orig, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=90) as r:
                dados = r.read()
        open(nome, "wb").write(dados)
    b = open(nome, "rb").read()
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("latin-1")


def limpar(t):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", t, flags=re.S | re.I)
    t = re.sub(r"<br\s*/?>|</p>|</div>|</h\d>", "\n", t, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub(r"(Art\.|§)\s+(\d)", r"\1 \2", t)  # "Art.\n196." quebrado no HTML da CF
    t = re.sub(r"[ \t\xa0]+", " ", t)
    linhas = [l.strip() for l in t.split("\n") if l.strip()]
    pars = []
    for l in linhas:
        if not pars or INICIO_PARAGRAFO.match(l):
            pars.append(l)
        else:
            pars[-1] += " " + l
    return pars


def artigos(pars):
    """dict chave ('53', '53-A', '1634') -> lista de parágrafos do artigo."""
    out, atual = {}, None
    for p in pars:
        m = ARTIGO.match(p)
        if m:
            chave = m.group(1).replace(".", "") + (m.group(2) or "")
            atual = chave if chave not in out else None  # 1ª ocorrência (evita citações de outras leis)
            if atual:
                out[atual] = [p]
            continue
        if CABECALHO.match(p):
            atual = None
            continue
        if atual:
            out[atual].append(p)
    return out


def recortar(paragrafos, incisos):
    """Só o caput e os incisos pedidos (ex.: CF art. 5º, LV)."""
    out = [paragrafos[0]]
    for p in paragrafos[1:]:
        m = re.match(r"^([IVXLC]+) ?[-–]", p)
        if m and m.group(1) in incisos:
            out.append(p)
    return out


def gerar(chave, norma, cache, saida, hoje):
    pars = limpar(baixar(norma["url"], cache))
    arts = artigos(pars)
    linhas = [
        f"# {norma['titulo']}",
        "",
        f"Fonte: {CAMARA}{norma['url']} (texto atualizado da Câmara dos Deputados; mesmo texto do Planalto) · "
        f"consultado em {hoje} · situação: {norma.get('situacao', 'em vigor')}",
        "",
        norma["resumo"],
        "",
        "Só entram os artigos que tocam a escola. O texto de cada artigo é o oficial, sem resumo; "
        "a linha \"Na escola\" é orientação prática, não faz parte da lei.",
        "",
    ]
    faltando = []
    for item in norma["artigos"]:
        num, incisos = (item.split(":") + [""])[:2]
        if num not in arts:
            faltando.append(num)
            continue
        texto = arts[num]
        if incisos:
            texto = recortar(texto, incisos.split(","))
        titulo = norma["sigla"] + ", art. " + num + (" (" + incisos + ")" if incisos else "")
        linhas += [f"## {titulo}", ""] + [t + "\n" for t in texto]
        dica = norma["na_escola"].get(item) or norma["na_escola"].get(num)
        if dica:
            linhas += [f"Na escola: {dica}", ""]
    os.makedirs(saida, exist_ok=True)
    arq = os.path.join(saida, norma["arquivo"])
    open(arq, "w", encoding="utf-8").write("\n".join(linhas).rstrip() + "\n")
    return arq, faltando


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--saida", default="conhecimento/normas/nacional")
    ap.add_argument("--so", default="")
    ap.add_argument("--mostrar", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    if a.mostrar:
        n = NORMAS[a.mostrar[0]]
        arts = artigos(limpar(baixar(n["url"], a.cache)))
        for num in a.mostrar[1:]:
            print(f"===== art. {num}")
            print("\n".join(arts.get(num, ["(não achado)"])))
        return
    hoje = dt.date.today().isoformat()
    for chave, norma in NORMAS.items():
        if a.so and chave not in a.so.split(","):
            continue
        for tentativa in range(4):
            try:
                arq, faltando = gerar(chave, norma, a.cache, a.saida, hoje)
                break
            except (urllib.error.URLError, OSError) as e:
                print(f"{chave}: {e}; nova tentativa", file=sys.stderr)
                time.sleep(15)
        else:
            print(f"{chave}: FALHOU"); continue
        print(f"{arq}: ok" + (f"  FALTANDO {faltando}" if faltando else ""))


if __name__ == "__main__":
    main()

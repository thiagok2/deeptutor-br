#!/usr/bin/env python3
"""Liberações do FNDE às prefeituras de Alagoas e à Seduc, por parcela (consulta pública "Liberação de Recursos").

Uso: python3 -I fnde_liberacoes_carga.py PASTA CODIGOS.txt [ano_ini ano_fim]   (CODIGOS: ibge7,tipo por linha; tipo = campo p_tp_entidade,
ou o CNPJ com 14 dígitos: fundo municipal de educação, Seduc e prefeituras que o site não acha pelo código)
Guarda o HTML de cada consulta em PASTA/html (já baixado é pulado) e gera PASTA/liberacoes.csv: ibge, tipo, cnpj, entidade, bloco, data, valor, parcela, programa.
Quatro consultas por vez, para não pesar no site.
"""
import csv, html, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

URL = "https://www.fnde.gov.br/pls/simad/internet_fnde.liberacoes_result_pc"
MES = {m: i + 1 for i, m in enumerate("JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split())}


def parse(t):
    out, ent, cnpj, bl = [], None, None, None
    for tr in re.findall(r"(?is)<tr[^>]*>(.*?)(?=<tr|</table|$)", re.sub(r"(?is)<script.*?</script>", "", t)):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() for x in re.findall(r"(?is)<t[dh][^>]*>(.*?)(?=<t[dh]|$)", tr)]
        c = [x for x in c if x]; j = " ".join(c)
        m = re.search(r"Entidade\.*:\s*([\d./-]+) - (.+?)(?: Munic|$)", j)
        if m:
            cnpj, ent = m.groups()
        elif len(c) >= 5 and (d := re.match(r"(\d\d)/([A-Z]{3})/(\d{4})$", c[0])):
            out.append([cnpj, ent, bl, f"{d[3]}-{MES[d[2]]:02d}-{d[1]}", float(c[2].replace(".", "").replace(",", ".")), c[3], c[4]])
        elif len(c) == 1 and "Data" not in j and "Total" not in j:
            bl = c[0]
    return out


def baixar(a):
    pasta, ibge, tipo, ano = a
    f = f"{pasta}/html/{ibge}_{tipo}_{ano}.html"
    if not os.path.exists(f):
        r = subprocess.run(["curl", "-sSf", "--retry", "3", "-m", "60", "-A", "Mozilla/5.0", "-o", f + ".tmp", "--data",
                            f"p_ano={ano}&p_verifica=sigef&p_programa=&p_uf=AL&" + (f"p_cgc={tipo}&p_municipio=&p_tp_entidade=" if len(tipo) == 14 else f"p_cgc=&p_municipio={ibge[:6]}&p_tp_entidade={tipo}"), URL], capture_output=True, text=True)
        if r.returncode:
            return a, None
        os.replace(f + ".tmp", f)
    return a, parse(open(f, encoding="latin-1").read())


if __name__ == "__main__":
    pasta = sys.argv[1]; os.makedirs(f"{pasta}/html", exist_ok=True)
    y0, y1 = (int(x) for x in (sys.argv[3:5] or (2019, 2026)))
    ents = [l.strip().split(",") for l in open(sys.argv[2]) if l.strip()]
    falhas = 0
    with open(f"{pasta}/liberacoes.csv", "w", newline="", encoding="utf-8") as fo, ThreadPoolExecutor(4) as ex:
        w = csv.writer(fo)
        for (_, ibge, tipo, ano), L in ex.map(baixar, [(pasta, i, t, y) for i, t in ents for y in range(y0, y1 + 1)]):
            if L is None:
                falhas += 1; print("FALHOU", ibge, tipo, ano); continue
            if not L:
                print("vazio", ibge, tipo, ano)
            w.writerows([ibge, tipo, *l] for l in L)
    print("falhas", falhas)

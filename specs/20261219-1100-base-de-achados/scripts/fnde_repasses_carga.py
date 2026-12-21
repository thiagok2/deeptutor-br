#!/usr/bin/env python3
"""Repasses do FNDE por município (Portal da Transparência, arquivo mensal de transferências): baixa, filtra e agrega em CSV.

Uso: python3 -I fnde_repasses_carga.py PASTA_TRABALHO [AAAAMM_inicial AAAAMM_final]
Saída por mês, em PASTA_TRABALHO/mes/: al_AAAAMM.csv (Alagoas, por favorecido) e br_AAAAMM.csv (Brasil, por município e ação).
Pessoa física fica de fora. O zip é apagado depois de lido; mês já processado é pulado.
"""
import csv, io, os, subprocess, sys, zipfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

URL = "https://dadosabertos-download.cgu.gov.br/PortalDaTransparencia/saida/transferencias/{}_Transferencias.zip"
FNDE = "26298"


def mes(arg):
    pasta, m = arg
    fim = f"{pasta}/mes/br_{m}.csv"
    if os.path.exists(fim):
        return m, "já feito"
    z = f"{pasta}/{m}.zip"
    r = subprocess.run(["curl", "-sSf", "--retry", "4", "--retry-delay", "5", "-m", "400", "-A", "Mozilla/5.0", "-o", z, URL.format(m)], capture_output=True, text=True)
    if r.returncode:
        return m, "FALHOU " + r.stderr.strip()[:120]
    al, br, n = defaultdict(float), defaultdict(float), 0
    with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as f:
        for x in csv.DictReader(io.TextIOWrapper(f, encoding="latin-1"), delimiter=";"):
            if x["CÓDIGO ÓRGÃO SIAFI"] != FNDE or "sica" in x["TIPO FAVORECIDO"]:  # pessoa física
                continue
            v = float(x["VALOR TRANSFERIDO"].replace(".", "").replace(",", ".")); n += 1
            k = (x["UF"], x["NOME MUNICÍPIO"], x["TIPO FAVORECIDO"], x["AÇÃO"], x["NOME AÇÃO"])
            br[k] += v
            if x["UF"] == "AL":
                al[k + (x["NOME PLANO ORÇAMENTÁRIO"], x["CÓDIGO FAVORECIDO"], x["NOME FAVORECIDO"])] += v
    for nome, d in (("al", al), ("br", br)):
        with open(f"{pasta}/mes/{nome}_{m}.tmp", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerows([m[:4], m[4:], *k, f"{v:.2f}"] for k, v in d.items())
        os.replace(f"{pasta}/mes/{nome}_{m}.tmp", f"{pasta}/mes/{nome}_{m}.csv")
    os.remove(z)
    return m, f"{n} linhas do FNDE"


if __name__ == "__main__":
    pasta = sys.argv[1]; a, b = (sys.argv[2:4] + ["201901", "202611"])[:2] if len(sys.argv) > 3 else ("201901", "202611")
    os.makedirs(f"{pasta}/mes", exist_ok=True)
    ms = [f"{y}{k:02d}" for y in range(int(a[:4]), int(b[:4]) + 1) for k in range(1, 13) if a <= f"{y}{k:02d}" <= b]
    with ProcessPoolExecutor(8) as ex:
        for m, t in ex.map(mes, [(pasta, m) for m in ms]):
            print(m, t, flush=True)

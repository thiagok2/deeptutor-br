#!/usr/bin/env python3
"""Carga (banco de desenvolvimento): MUNIC (IBGE), IDHM e Gini (Atlas, via Ipeadata) e renda do Censo 2022 (SIDRA).

Uso: munic_idhm_carga.py PASTA   (PASTA/x/AAAA.xlsx com as bases da MUNIC 2021, 2023 e 2025; o resto é baixado da API)
MUNIC: https://ftp.ibge.gov.br/Perfil_Municipios/AAAA/Base_de_Dados/
Tabelas: staging.ibge_munic (AL e capitais do Nordeste), staging.ipea_adh (AL, UFs e Brasil), staging.ibge_renda_2022.
"""
import csv, io, json, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import openpyxl

CAP = {"2111300", "2211001", "2304400", "2507507", "2611606", "2408102", "2927408", "2800308"}
BLOCOS = {2021: ["Educação"], 2023: ["Primeira Infância"], 2025: ["Recursos para gestão", "Recursos humanos", "Legislação e instr planejamento", "Articulação interinstitucional"]}
SERIES = ["ADH_IDHM", "ADH_IDHM_E", "ADH_IDHM_L", "ADH_IDHM_R", "ADH_GINI"]


def get(url):
    for t in range(3):
        try:
            return json.load(urllib.request.urlopen(url, timeout=60))
        except Exception as e:
            erro = e
    raise erro


def munic(pasta, ano):
    wb = openpyxl.load_workbook(Path(pasta) / "x" / f"{ano}.xlsx", read_only=True)
    out = []
    for b in BLOCOS[ano]:
        it = wb[b].iter_rows(values_only=True)
        cab = [str(c).strip().upper() if c else None for c in next(it)]
        for r in it:
            c = str(r[0]).strip().split(".")[0]
            if c.startswith("27") and len(c) == 7 or c in CAP:
                out += [(ano, b, int(c), v, str(x).strip()) for v, x in zip(cab[1:], r[1:]) if v and v[0] == "M" and x is not None and v != "MUN"]
    return out


def adh(s):
    v = get(f"http://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{s}')")["value"]
    return [(s, int(x["VALDATA"][:4]), x["NIVNOME"], int(x["TERCODIGO"] or 0), x["VALVALOR"]) for x in v
            if x["VALVALOR"] is not None and (x["NIVNOME"] != "Municípios" or x["TERCODIGO"].startswith("27") or x["TERCODIGO"] in CAP)]


def sidra(tab, var, cls, loc):
    u = f"https://servicodados.ibge.gov.br/api/v3/agregados/{tab}/periodos/2022/variaveis/{var}?localidades={urllib.parse.quote(loc)}" + (f"&classificacao={urllib.parse.quote(cls)}" if cls else "")
    out = []
    for v in get(u):
        for res in v["resultados"]:
            cat = " / ".join(n for c in res["classificacoes"] for n in c["categoria"].values() if n != "Total") or "Total"
            for s in res["series"]:
                x = s["serie"]["2022"]
                out.append((tab, int(v["id"]), cat, s["localidade"]["nivel"]["id"], int(s["localidade"]["id"]), "" if x in ("...", "..", "-", "X") else x))
    return out


def copiar(tab, cols, linhas):
    b = io.StringIO()
    csv.writer(b).writerows(linhas)
    subprocess.run(["psql", "-d", "edutrilha", "-q", "-v", "ON_ERROR_STOP=1", "-c", f"drop table if exists {tab}; create table {tab} ({cols})"], check=True)
    subprocess.run(["psql", "-d", "edutrilha", "-q", "-v", "ON_ERROR_STOP=1", "-c", f"\\copy {tab} from stdin csv"], input=b.getvalue(), text=True, check=True)
    print(tab, len(linhas))


if __name__ == "__main__":
    L = "N1[all]|N3[all]|N6[N3[27]]"
    jobs = [(10295, "13431|13534", "2[6794]|86[95251]|58[95253,33269,6744,118282,114535]", L),
            (10296, "13604|1013604", "2[6794]|86[95251]|386[9680,9681,9682,9683,9684,9685,9686,9687,9688,9689,9690,9692]", L),
            (10301, "13418", "", "N1[all]|N3[all]")]
    with ThreadPoolExecutor(4) as ex:
        a, s = ex.map(adh, SERIES), ex.map(lambda j: sidra(*j), jobs)
        m = [x for y in BLOCOS for x in munic(sys.argv[1], y)]
        a, s = [x for y in a for x in y], [x for y in s for x in y]
    copiar("staging.ibge_munic", "ano int, bloco text, codigo_ibge int, variavel text, resposta text", m)
    copiar("staging.ipea_adh", "serie text, ano int, nivel text, codigo int, valor numeric", a)
    copiar("staging.ibge_renda_2022", "tabela int, variavel int, categoria text, nivel text, codigo int, valor numeric", s)

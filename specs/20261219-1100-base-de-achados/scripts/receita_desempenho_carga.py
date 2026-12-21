#!/usr/bin/env python3
"""Extrai de PDF oficial as receitas ligadas a desempenho e grava CSV (a carga no banco é por \\copy).

Uso: python3 -I receita_desempenho_carga.py PASTA_PDFS PASTA_LIBS SAIDA_DIR
PDFs esperados (Diário Oficial de Alagoas, https://diario.imprensaoficial.al.gov.br/apinova/api/editions/viewPdf/<id>):
  d50285 (IQEAL aplicação 2025), d50929 (2026), d51679 (2027): portarias conjuntas Seplag/Seduc
  d51949 (IPM definitivo 2026, republicação de 28/10/2026), d52039 (IPM preliminar 2027, Portaria Sefaz 2.099/2026)
  port11 (Portaria Interministerial MEC/MF 11/2026: VAAF, VAAT e VAAR por ente)
"""
import csv, re, sys, unicodedata
pasta, libs, saida = sys.argv[1:4]
sys.path.insert(0, libs)
from pypdf import PdfReader


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z]", "", s)


def texto(arq, paginas=None):
    r = PdfReader(f"{pasta}/{arq}.pdf")
    ps = [r.pages[p - 1] for p in paginas] if paginas else r.pages
    return "\n".join((p.extract_text() or "").encode("utf-8", "ignore").decode() for p in ps)


def num(s):
    return float(s.replace(".", "").replace(",", "."))


COD = {norm(l["nome"]): int(l["codigo_ibge"]) for l in csv.DictReader(open(f"{saida}/municipios_al.csv", encoding="utf-8"))}
ALIAS = {"SAOBRAZ": "SAOBRAS", "SAOJOSEDALAGE": "SAOJOSEDALAJE", "MAJORIZIDORO": "MAJORISIDORO", "SAOLUIZDOQUITUNDE": "SAOLUISDOQUITUNDE", "SAOLUISDOQUITUNDE": "SAOLUIZDOQUITUNDE", "OLHODAGUADASFLORES": "OLHODAGUADASFLORES"}


def codigo(nome):
    n = norm(nome)
    if n in COD:
        return COD[n]
    if ALIAS.get(n) in COD:
        return COD[ALIAS[n]]
    return None


saidas, faltas = [], []
# IQEAL
for arq, pags, ano in (("d50285", (81, 82), 2025), ("d50929", (84,), 2026), ("d51679", (54, 55), 2027)):
    t = texto(arq, pags)
    achou = {}
    for m in re.finditer(r"(?m)^\s*([A-ZÁÂÃÇÉÊÍÓÔÕÚ][A-ZÁÂÃÇÉÊÍÓÔÕÚ'’ \-]+?)\s+([01],\d{3,4})\s*$", t):
        c = codigo(m[1])
        if c:
            achou[c] = num(m[2])
        else:
            faltas.append((ano, m[1]))
    print("IQEAL", ano, len(achou), "soma", round(sum(achou.values()), 4))
    saidas += [(c, ano, v) for c, v in achou.items()]
with open(f"{saida}/iqeal.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["codigo_ibge", "ano_aplicacao", "iqeal"]); w.writerows(sorted(saidas))

# IPM: nome (pode quebrar em linhas) seguido só de números
ipm = []
for arq, ano, sit in (("d51949", 2026, "definitivo"), ("d52039", 2027, "preliminar")):
    t = texto(arq)
    i = max(t.find("ANEXO II"), 0) if arq == "d52039" else t.find("(18%)")
    t = re.sub(r"\s+", " ", t[i:])
    ach = {}
    for m in re.finditer(r"([A-Z][A-Z' ]{3,40}?) ((?:\d[\d.]*,\d+ ){11,16}\d[\d.]*,\d+)", t):
        nums = [num(x) for x in m[2].split()]
        nome = m[1].strip(); c = None
        partes = nome.split()
        for k in range(len(partes)):
            c = codigo(" ".join(partes[k:]))
            if c: break
        if not c:
            faltas.append((ano, nome)); continue
        # posição: ... área, ind_area(5%), iqeal, ind_iqeal(18%), iguais, ...
        for k in range(5, len(nums) - 2):
            if abs(nums[k + 2] - 0.098) < 1e-6 and nums[k] < 1.0001 and nums[k + 1] < 1:
                # em 2026 há colunas de decisão judicial e abatimento que o PDF às vezes corta: só aceita final coerente
                parcial = nums[4] + nums[6] + nums[8] + nums[k + 1] + nums[k + 2]
                final = nums[-1] if abs(nums[-1] - parcial) < 0.6 and nums[-1] > 0.8 * parcial else ""
                ach[c] = (c, ano, sit, nums[4], nums[k], nums[k + 1], final); break
    print("IPM", ano, len(ach), "soma ind_iqeal", round(sum(x[5] for x in ach.values()), 3), "soma final", round(sum(x[6] or 0 for x in ach.values()), 3))
    print("  faltam:", [n for n, c in COD.items() if c not in ach])
    ipm += ach.values()
with open(f"{saida}/ipm.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["codigo_ibge", "ano_aplicacao", "situacao", "ind_valor_adicionado", "iqeal", "ind_iqeal", "ipm_final"]); w.writerows(sorted(ipm))

# Fundeb (Brasil inteiro)
t = texto("port11")
a3, a4, a5, a6, a7 = (t.find("ANEXO " + x + "\n") for x in ("III", "IV", "V", "VI", "VII"))
print("anexos", a3, a4, a5, a6, a7)
linhas = []
def colapsa(b): return re.sub(r"\s+", " ", b)
vaaf = {int(m[1]): num(m[2].split(" .")[-1]) for m in re.finditer(r"\.(\d{7}|\d{2}) \.0,\d+((?: \.[\d.]+,\d{2}){14})", colapsa(t[a3:a4]))}
vaat = {}
for m in re.finditer(r"\.(\d{7}|\d{2}) \.([\d.]+,\d{2}) \.([\d.]+,\d{2}) \.(-|[\d.]+,\d{1,2}) \.([\d,]+)%", colapsa(t[a4:a5])):
    vaat[int(m[1])] = (num(m[2]), num(m[3]), 0.0 if m[4] == "-" else num(m[4]), num(m[5]))
vaar = {int(m[1]): num(m[3]) for m in re.finditer(r"\.(\d{7}|\d{2}) \.(0,\d+) \.([\d.]+,\d{1,2})(?= |$)", colapsa(t[a6:a7]))}
print("VAAF", len(vaaf), round(sum(vaaf.values()) / 1e9, 3), "VAAT", len(vaat), round(sum(x[2] for x in vaat.values()) / 1e9, 3), "VAAR", len(vaar), round(sum(vaar.values()) / 1e9, 3))
with open(f"{saida}/fundeb2026.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["codigo_ibge", "ano_referencia", "vaaf", "vaat_antes", "vaat_depois", "vaat", "vaat_infantil_percentual", "vaar"])
    for c in sorted(set(vaaf) | set(vaat) | set(vaar)):
        v = vaat.get(c, ("", "", "", ""))
        w.writerow([c, 2026, vaaf.get(c, ""), v[0], v[1], v[2], v[3], vaar.get(c, "")])
print("nomes sem código:", faltas[:40], len(faltas))

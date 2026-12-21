#!/usr/bin/env python3
"""Gera prototipo.html (rascunho da tela) com dados reais do banco local. Só leitura. Uso: python3 gerar_prototipo.py"""
import json, sys
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "20261219-1100-base-de-achados/scripts"))
import fnde_repasses as fn
from gastos_educacao import PISO
from financiamento_potencial import q

CID = {2705507: "Murici", 2704302: "Maceió", 2706307: "Palmeira dos Índios", 2700300: "Arapiraca"}
ids = ",".join(map(str, CID)); D = {str(c): {"nome": n, "f": {}, "r": {}, "i": {}} for c, n in CID.items()}
for r in q(f"select codigo_ibge c, ano a, indicador i, valor v from staging.v_financas_educacao where codigo_ibge in ({ids})"):
    D[r["c"]]["f"].setdefault(r["i"], {})[r["a"]] = float(r["v"])
V = fn.carregar()["V"]
for c in CID:
    for k, n in (("merenda", "Merenda"), ("se", "Salário-educação"), ("pnate", "Transporte")):
        D[str(c)]["r"][n] = {a: float(V[c, a, k]) for a in range(2019, 2026) if V[c, a, k]}
for r in q(f"select * from (select codigo_ibge c, ano_aplicacao a, iqeal v, 100*iqeal/sum(iqeal) over (partition by ano_aplicacao) p from staging.seplag_iqeal) x where c in ({ids})"):
    D[r["c"]]["i"][r["a"]] = float(r["v"]); D[r["c"]].setdefault("p", {})[r["a"]] = float(r["p"])
# Siope, recurso Despesas_Siope, 2024, período 6, pasta "Administração Geral", liquidado (consulta em 21/12/2026). Soma 245,7 milhões, igual à da visão.
D["2704302"]["adm"] = {"ano": 2024, "itens": [["Empresas contratadas (serviços)", 93.5], ["Salários e encargos", 72.4], ["Mão de obra terceirizada", 33.9], ["Pagamento de dívida", 19.9], ["Serviços de pessoas físicas", 7.9], ["Outros", 18.1]]}
t = (AQUI / "prototipo.modelo.html").read_text()
(AQUI / "prototipo.html").write_text(t.replace("/*DADOS*/", json.dumps(D, ensure_ascii=False)).replace("/*PISO*/", str(PISO)))

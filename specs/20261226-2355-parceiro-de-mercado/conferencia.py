#!/usr/bin/env python3
"""Conferência fixa do especialista em mercado: 30 perguntas, rodar depois de cada atualização da base.

  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/conferencia.py            # roda (gpt-4.1-mini)
  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/conferencia.py --gerar    # escolhe de novo as 30 (UF nova)

As perguntas (nomes) ficam fixas em conferencia.json; o esperado (valor, redes, contratos) sai da base atual a cada
rodada, então dado novo não quebra a conferência, mas fornecedor sumido ou valor trocado quebra.
Por estado (6): os 2 em mais redes do panorama; os 2 de maior valor fora do panorama (testa a busca por nome);
contratos de um fornecedor numa rede; quem domina formação. Fornecedor "empresa individual" fica de fora.
Relatório: conferencia-<data>.md nesta pasta. Custo: ~US$ 0,05–0,10 por rodada no mini.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
TRECHOS = RAIZ / "conhecimento" / "mercado" / "trechos"
ARQ = AQUI / "conferencia.json"
# estados na base: os que têm .dados (concorrencia.py), na ordem da coleta
UFS = [u for u in ["PE", "PB", "AL", "RN", "SE", "BA", "CE", "MA", "PI"] if (TRECHOS / ".dados" / f"{u}.json").exists()]
ESTADO = {"PE": "Pernambuco", "PB": "Paraíba", "AL": "Alagoas", "RN": "Rio Grande do Norte", "SE": "Sergipe",
          "BA": "Bahia", "CE": "Ceará", "MA": "Maranhão", "PI": "Piauí", "NE": "Nordeste"}

CAB = re.compile(r"^# Ficha do fornecedor (.+?) em [^,(]+(?:, CNPJ [\d, ]+)? \((\w\w), concorrência\)")
FATO = re.compile(r"\*\*Fato \(\w\w, [^)]*\)\*\*: (\d+) contratos, (R\$ [\d.,]+ (?:mil|mi|bi)\b), (\d+) redes?")
REDE = re.compile(r"^- (.+?) em ([^:]+): (.+)$")
VALOR = re.compile(r"R\$ [\d.,]+ (?:mil|mi|bi)\b")


def fichas(uf: str) -> dict[str, dict]:
    out = {}
    for f in sorted(TRECHOS.glob(f"{uf}-f*.md")):
        t = f.read_text(encoding="utf-8")
        m, n = CAB.match(t), FATO.search(t)
        if not (m and n):
            continue
        redes = {}
        for linha in t.split("**Contratos por rede (todos)**:", 1)[-1].split("**Maiores contratos**", 1)[0].splitlines():
            r = REDE.match(linha.strip())
            if r:
                redes[r.group(2).strip()] = VALOR.findall(r.group(3))
        out[m.group(1)] = {"contratos": int(n.group(1)), "valor": n.group(2), "redes": int(n.group(3)), "por_rede": redes}
    return out


def panorama(uf: str) -> tuple[list[str], str | None]:
    t = (TRECHOS / f"{uf}-00-panorama.md").read_text(encoding="utf-8")
    ranking = re.findall(r"^\d+\. (.+?) \[[DA]\]:", t, re.M)
    dom = re.search(r"^Quem domina formação[^:]*\): (.+?) R\$", t, re.M)
    return ranking, (dom.group(1) if dom else None)


def gerar() -> list[dict]:
    qs = []
    for uf in UFS:
        fs, (rank, dom) = fichas(uf), panorama(uf)
        ok = lambda n: n in fs and not n.startswith("empresa individual")
        top = [n for n in rank if ok(n)][:2]
        fora = sorted((n for n in fs if ok(n) and n not in rank), key=lambda n: -fs[n]["contratos"] * 0 - val(fs[n]["valor"]))[:2]
        for n in top + fora:
            qs.append({"uf": uf, "tipo": "fornecedor", "nome": n})
        multi = next((n for n in rank if ok(n) and fs[n]["redes"] >= 2 and n not in top), None) or top[0]
        rede = max(fs[multi]["por_rede"], key=lambda r: sum(val(v) for v in fs[multi]["por_rede"][r]))
        qs.append({"uf": uf, "tipo": "rede", "nome": multi, "rede": rede})
        qs.append({"uf": uf, "tipo": "domina", "grupo": "formação de professores"})
        # spec 20261228-0845: produto, relação com o EduTrilha e outros estados
        d = dados(uf)
        tops = [f for f in d["fornecedores"] if f["top"] and not f["ind"] and f.get("ficha")]
        qs.append({"uf": uf, "tipo": "produto", "nome": tops[0]["nome"]})
        rel = next((f for f in tops if f["relacao"] != "concorre"), tops[1])
        qs.append({"uf": uf, "tipo": "relacao", "nome": rel["nome"]})
        multi = [f for f in tops if len(outros_estados(uf, f["nome"])) >= 1]
        qs.append({"uf": uf, "tipo": "estados", "nome": (multi or tops)[0]["nome"]})
    qs += [{"uf": "NE", "tipo": "ne_valor"}, {"uf": "NE", "tipo": "ne_lider", "grupo": "formação e acompanhamento"},
           {"uf": "NE", "tipo": "ne_lider", "grupo": "avaliação, simulado e questões"},
           {"uf": "NE", "tipo": "ne_top_estado", "estado": "PE"}, {"uf": "NE", "tipo": "ne_lider", "grupo": "material didático e sistema de ensino"}]
    return qs


def dados(uf: str) -> dict:
    return json.loads((TRECHOS / ".dados" / f"{uf}.json").read_text(encoding="utf-8"))


def ficha_txt(uf: str, nome: str) -> str:
    f = next((f for f in dados(uf)["fornecedores"] if f["nome"] == nome), None)
    return (TRECHOS / f["ficha"]).read_text(encoding="utf-8") if f and f.get("ficha") else ""


def outros_estados(uf: str, nome: str) -> list[str]:
    m = re.search(r"em outros estados\*\*: ([^\n]*)", ficha_txt(uf, nome))
    return re.findall(r"\b([A-Z]{2}) R\$", m.group(1)) if m else []


def regional() -> str:
    return (TRECHOS / "NE-00-panorama.md").read_text(encoding="utf-8")


def val(s: str) -> float:
    n, u = re.match(r"R\$ ([\d.,]+) (mil|mi|bi)\b", s).groups()
    return float(n.replace(".", "").replace(",", ".")) * {"mil": 1e3, "mi": 1e6, "bi": 1e9}[u]


def pergunta(q: dict) -> str:
    est = ESTADO[q["uf"]]
    if q["tipo"] == "fornecedor":
        return f"Quanto {q['nome']} vendeu em {est} e para quantas redes?"
    if q["tipo"] == "rede":
        return f"Quais contratos {q['nome']} tem em {q['rede']} ({est})?"
    if q["tipo"] == "produto":
        return f"O que {q['nome']} vende em {est}? Quais são os produtos?"
    if q["tipo"] == "relacao":
        return f"{q['nome']} concorre com o EduTrilha em {est}?"
    if q["tipo"] == "estados":
        return f"Em quais outros estados do Nordeste {q['nome']} (de {est}) vende, e quanto em cada um?"
    if q["tipo"] == "ne_valor":
        return "Quais fornecedores vendem em mais de um estado do Nordeste e com maior valor?"
    if q["tipo"] == "ne_lider":
        return f"Quem lidera {q['grupo']} em cada estado do Nordeste?"
    if q["tipo"] == "ne_top_estado":
        return f"Os maiores fornecedores de {ESTADO[q['estado']]} vendem também em outros estados?"
    return f"Quem domina {q['grupo']} em {est}?"


def esperado(q: dict) -> list[str]:
    if q["tipo"] == "ne_valor":
        return re.findall(r"^\d+\. (.+?) \[", regional(), re.M)[:3]
    if q["tipo"] == "ne_lider":
        m = re.search(r"^Líder de " + re.escape(q["grupo"]) + r" em cada estado: (.+)$", regional(), re.M)
        return [re.sub(r" R\$.*", "", x.split(": ", 1)[1]) for x in m.group(1).split("; ")] if m else ["(sem linha)"]
    if q["tipo"] == "ne_top_estado":
        top = sorted(dados(q["estado"])["fornecedores"], key=lambda f: -f["v"])[:3]
        return [f["nome"] for f in top if not f["ind"]]
    if q["tipo"] in ("produto", "relacao", "estados"):
        f = next((f for f in dados(q["uf"])["fornecedores"] if f["nome"] == q["nome"]), None)
        if not f:
            return [f"(sumiu da base: {q['nome']})"]
        if q["tipo"] == "produto":
            return [q["nome"], (f["principal"] or "").split(":")[0]]
        if q["tipo"] == "relacao":
            return [q["nome"], {"concorre": "concorre", "complementa": "complement", "não se cruza": "não se cruza"}[f["relacao"]]]
        return [q["nome"]] + [f"UF:{u}" for u in outros_estados(q["uf"], q["nome"])] or ["só neste estado"]
    fs = fichas(q["uf"])
    if q["tipo"] == "domina":
        return [panorama(q["uf"])[1]]
    f = fs.get(q["nome"])
    if not f:
        return [f"(sumiu da base: {q['nome']})"]
    if q["tipo"] == "fornecedor":
        return [q["nome"], f["valor"], f"{f['redes']} rede"]
    return [q["nome"]] + f["por_rede"].get(q["rede"], ["(rede sumiu)"])


def norm(s: str) -> str:
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s.upper()).encode("ascii", "ignore").decode()).replace("R$ ", "R$")


def confere(resp: str, exp: list[str]) -> list[str]:
    r = norm(resp)
    faltam = []
    for e in exp:
        if e.startswith("R$"):  # aceita sem "R$" (valor em tabela com "Valor (R$)") e "milhões"/"mil"
            n, u = re.match(r"R\$ ?([\d.,]+) (mil|mi|bi)", e).groups()
            un = {"mil": r"MIL\b", "mi": r"(MI\b|MILH)", "bi": r"(BI\b|BILH)"}[u]
            ok = re.search(r"(?<![\d,])" + re.escape(n) + r" ?" + un, r) is not None
        elif e.startswith("UF:"):
            u = e[3:]
            ok = re.search(r"\b" + u + r"\b", r) is not None or norm(ESTADO[u]) in r
        elif e in ("concorre", "complement", "não se cruza"):  # "complementa" ou "parceiro"
            ok = {"concorre": "CONCORR", "complement": "COMPLEMENT", "não se cruza": "NAO SE CRUZA"}[e] in r or (e == "complement" and "PARCEIR" in r)
        elif e.endswith(" rede"):  # "1 rede" não pode casar dentro de "21 redes"
            ok = re.search(r"(?<!\d)" + e.split()[0] + r" REDE", r) is not None
        else:
            pal = [w for w in re.findall(r"[A-Z0-9]{3,}", norm(e)) if w not in ("LTDA", "EIRELI", "COMERCIO", "SERVICOS", "EDITORA")][:2]
            ok = all(w in r for w in pal) if pal else norm(e) in r
        if not ok:
            faltam.append(e)
    return faltam


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gerar", action="store_true")
    ap.add_argument("--modelo", default="gpt-4.1-mini")
    a = ap.parse_args()
    if a.gerar or not ARQ.exists():
        ARQ.write_text(json.dumps(gerar(), ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{ARQ.name}: perguntas escolhidas")
    qs = json.loads(ARQ.read_text(encoding="utf-8"))
    sys.path.insert(0, str(AQUI))
    import local
    resp = asyncio.run(local.perguntar([pergunta(q) for q in qs], a.modelo, mostrar=False))
    linhas, ok = [], 0
    for q, r in zip(qs, resp):
        exp = esperado(q)
        falta = confere(r, exp)
        ok += not falta
        linhas.append(f"### {'OK' if not falta else 'FALHOU'} ({q['uf']}): {pergunta(q)}\n\nEsperado: {', '.join(exp)}"
                      + (f"\n\n**Faltou:** {', '.join(falta)}" if falta else "") + f"\n\n<details><summary>resposta</summary>\n\n{r}\n\n</details>\n")
    agora = datetime.now()
    rel = AQUI / f"conferencia-{agora:%Y%m%d-%H%M}.md"
    rel.write_text(f"# Conferência do especialista em mercado, {agora:%d/%m/%Y %H:%M} ({a.modelo})\n\n**{ok} de {len(qs)} certas.**\n\n"
                   + "\n".join(linhas), encoding="utf-8")
    print(f"{ok} de {len(qs)} certas; relatório em {rel}")
    for q, r in zip(qs, resp):
        falta = confere(r, esperado(q))
        if falta:
            print(f"  FALHOU {q['uf']} {pergunta(q)} -> faltou {', '.join(falta)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

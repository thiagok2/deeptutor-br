#!/usr/bin/env python3
"""Entre estados (spec 20261228-0845, R5): o mesmo fornecedor em vários estados e os líderes de cada estado lado a lado.

Lê `conhecimento/mercado/trechos/.dados/<UF>.json` (gravados por `concorrencia.py --uf UF`) e escreve:
- `trechos/NE-00-panorama.md` (vai fixo na alma, junto dos panoramas dos estados);
- `trechos/NE-01-…` em diante (trechos da base): presentes em 2+ estados, líderes lado a lado, líderes por tipo;
- a linha "**Em outros estados**" em cada ficha `trechos/<UF>-fNNN.md` (troca a linha se já existir).

Mesma identidade de `concorrencia.py`: raiz do CNPJ ou nome normalizado; empresa individual nunca cruza estado (é uma
pessoa, e o número dela só vale dentro do estado). Rodar depois de todos os `concorrencia.py`.

Uso:  python regional.py
"""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import re
import sys
import unicodedata

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
TRECHOS = RAIZ / "conhecimento" / "mercado" / "trechos"
DADOS = TRECHOS / ".dados"
ORDEM = ["PE", "PB", "AL", "RN", "SE", "BA", "CE", "MA", "PI"]
CONCORRE = ["formação e acompanhamento", "material didático e sistema de ensino", "avaliação, simulado e questões",
            "plataforma e conteúdo digital", "programa pedagógico (projetos, kits)"]
CURTO = {"formação e acompanhamento": "formação", "material didático e sistema de ensino": "material didático",
         "avaliação, simulado e questões": "avaliação", "plataforma e conteúdo digital": "plataforma",
         "programa pedagógico (projetos, kits)": "programa/kits"}


def reais(v: float) -> str:
    if v >= 1e9:
        return f"R$ {v / 1e9:.1f} bi".replace(".", ",")
    if v >= 1e6:
        return f"R$ {v / 1e6:.1f} mi".replace(".", ",")
    if v >= 1e3:
        return f"R$ {v / 1e3:.0f} mil"
    return f"R$ {v:.0f}"


def main() -> int:
    ufs = [u for u in ORDEM if (DADOS / f"{u}.json").exists()]
    est = {u: json.loads((DADOS / f"{u}.json").read_text(encoding="utf-8")) for u in ufs}
    nome_uf = {u: est[u]["estado"] for u in ufs}

    # união por raiz de CNPJ e nome normalizado, entre estados
    pai: dict[str, str] = {}
    def raiz(x):
        while pai.setdefault(x, x) != x:
            pai[x] = pai[pai[x]]; x = pai[x]
        return x
    regs = []
    for u in ufs:
        for f in est[u]["fornecedores"]:
            if f["ind"]:
                ks = [f"i:{u}:{f['nome']}"]
            else:
                ks = [f"c:{r}" for r in f["raizes"]] + [f"n:{n}" for n in f["norm"] if len(n) >= 6]
            if not ks:
                ks = [f"x:{u}:{f['nome']}"]
            for k in ks[1:]:
                pai[raiz(k)] = raiz(ks[0])
            regs.append((u, f, ks[0]))
    grupos: dict[str, dict] = {}
    for u, f, k in regs:
        g = grupos.setdefault(raiz(k), {"por_uf": defaultdict(list)})
        g["por_uf"][u].append(f)
    empresas = []
    for g in grupos.values():
        por = {u: {"v": sum(f["v"] for f in fs), "redes": sum(f["redes"] for f in fs), "fs": fs} for u, fs in g["por_uf"].items()}
        principal = max((f for fs in g["por_uf"].values() for f in fs), key=lambda f: f["v"])
        grupos_tot = defaultdict(float)
        for fs in g["por_uf"].values():
            for f in fs:
                for t, v in f["grupos"].items():
                    grupos_tot[t] += v
        empresas.append({"nome": principal["nome"], "ind": principal["ind"], "por": por, "v": sum(p["v"] for p in por.values()),
                         "redes": sum(p["redes"] for p in por.values()), "grupos": grupos_tot,
                         "relacao": principal["relacao"]})
    for e in empresas:
        for p in e["por"].values():
            for f in p["fs"]:
                f["_emp"] = e

    def linha_estados(e, menos=None) -> str:
        return "; ".join(f"{u} {reais(p['v'])} em {p['redes']} {'rede' if p['redes'] == 1 else 'redes'}"
                         for u, p in sorted(e["por"].items(), key=lambda kv: -kv[1]["v"]) if u != menos)

    def divide(e) -> str:
        tot = e["v"] or 1
        return ", ".join(f"{CURTO.get(t, t)} {round(100 * v / tot)}%" for t, v in sorted(e["grupos"].items(), key=lambda kv: -kv[1])[:2])

    varios = sorted((e for e in empresas if len(e["por"]) >= 2), key=lambda e: -e["v"])
    lista_ufs = ", ".join(f"{nome_uf[u]} ({u})" for u in ufs)
    fonte = (f"\nFonte: PNCP 2023–2026, valor homologado ou contratado, redes municipais e secretarias estaduais. Estados na base: "
             f"{lista_ufs}. Mesmo fornecedor = mesma raiz de CNPJ ou mesmo nome; empresa individual não é cruzada entre estados. "
             "Ficha de cada fornecedor em cada estado: <UF>-fNNN.md.\n")

    for velho in TRECHOS.glob("NE-*.md"):
        velho.unlink()

    # panorama regional (fixo na alma)
    pan = [f"### Nordeste: fornecedores em vários estados e líderes de cada estado, PNCP 2023–2026 (estados na base: {', '.join(ufs)})",
           f"{len(varios)} fornecedores venderam para redes de 2 estados ou mais. Os 10 maiores em valor entre eles:"]
    pan += [f"{i}. {e['nome']} [{e['relacao']}]: {len(e['por'])} estados, {reais(e['v'])} ({linha_estados(e)})"
            for i, e in enumerate(sorted(varios, key=lambda e: -e["v"])[:10], 1)]
    pan.append("Presentes em mais estados (contando redes): " + "; ".join(
        f"{e['nome']} {len(e['por'])} estados e {e['redes']} redes, {reais(e['v'])}" for e in sorted(varios, key=lambda e: (-len(e["por"]), -e["redes"]))[:5]) + ".")
    for t in CONCORRE:
        partes = []
        for u in ufs:
            lid = est[u]["lideres_tipo"].get(t) or []
            if lid:
                partes.append(f"{u}: {lid[0][0]} {reais(lid[0][1])}")
        if partes:
            pan.append(f"Líder de {t} em cada estado: " + "; ".join(partes) + ".")
    (TRECHOS / "NE-00-panorama.md").write_text("\n".join(pan) + "\n", encoding="utf-8")

    n = 1
    # presentes em 2+ estados, 10 por trecho
    for k in range(0, len(varios), 10):
        parte = varios[k:k + 10]
        L = [f"# Fornecedores presentes em vários estados do Nordeste ({k + 1} a {k + len(parte)} de {len(varios)})\n"]
        for i, e in enumerate(parte, k + 1):
            L.append(f"{i}. **{e['nome']}** ({e['relacao']} com o EduTrilha; {divide(e)}): {len(e['por'])} estados, {reais(e['v'])} no total. "
                     f"Por estado: {linha_estados(e)}.")
        (TRECHOS / f"NE-{n:02d}-presentes-em-varios-estados-{k // 10 + 1}.md").write_text("\n".join(L) + "\n" + fonte, encoding="utf-8")
        n += 1

    curta = "Fonte: PNCP 2023–2026, valor homologado ou contratado. Ficha de cada fornecedor: <UF>-fNNN.md.\n"
    # os 5 maiores de cada estado e onde mais aparecem: um trecho por estado (achado 28/12: com 6 estados, um trecho só
    # passava de 5 KB e o índice o picotava)
    for u in ufs:
        top5 = sorted(est[u]["fornecedores"], key=lambda f: -f["v"])[:5]
        L = [f"# Os 5 maiores fornecedores de {nome_uf[u]} ({u}) e se vendem também em outros estados do Nordeste\n"]
        for i, f in enumerate(top5, 1):
            outros = linha_estados(f["_emp"], menos=u) if not f["ind"] else ""
            L.append(f"{i}. {f['nome']} em {nome_uf[u]}: {reais(f['v'])}, {f['redes']} {'rede' if f['redes'] == 1 else 'redes'} ({f['relacao']}); "
                     + (f"também em: {outros}" if outros else "não aparece nos outros estados da base"))
        (TRECHOS / f"NE-{n:02d}-cinco-maiores-de-{u.lower()}-e-outros-estados.md").write_text("\n".join(L) + "\n\n" + curta, encoding="utf-8")
        n += 1

    # líderes por tipo de solução, estado a estado. Achado 28/12 (BA): com 6 estados o trecho passou de um pedaço do índice
    # (512 tokens) e o modelo só via os 3 primeiros. Agora: um trecho curto só com o líder de cada estado (cabe com 9 estados)
    # e os 3 maiores em trechos de 3 estados.
    for t in CONCORRE:
        idx = {u: {f["nome"]: f for f in est[u]["fornecedores"]} for u in ufs}
        slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", CURTO[t].lower()).encode("ascii", "ignore").decode()).strip("-")
        com = [u for u in ufs if est[u]["lideres_tipo"].get(t)]
        L = [f"# Líder de {t} em cada estado do Nordeste ({len(com)} estados: {', '.join(com)})\n"]
        for u in com:
            nome, v = est[u]["lideres_tipo"][t][0]
            L.append(f"- {nome_uf[u]} ({u}): {nome} {reais(v)}")
        (TRECHOS / f"NE-{n:02d}-lider-de-{slug}-em-cada-estado.md").write_text("\n".join(L) + "\n\n" + curta, encoding="utf-8")
        n += 1
        for k in range(0, len(com), 3):
            grupo = com[k:k + 3]
            L = [f"# Os 3 maiores de {t} por estado do Nordeste: {', '.join(nome_uf[u] for u in grupo)}\n"]
            for u in grupo:
                itens = []
                for nome, v in est[u]["lideres_tipo"][t][:3]:
                    f = idx[u].get(nome)
                    outros = [x for x in f["_emp"]["por"] if x != u] if f and not f["ind"] else []
                    itens.append(f"{nome} {reais(v)}" + (f" (também em {', '.join(outros)})" if outros else ""))
                L.append(f"- {nome_uf[u]} ({u}), {t}: " + "; ".join(itens) + ".")
            (TRECHOS / f"NE-{n:02d}-tres-maiores-de-{slug}-{'-'.join(grupo).lower()}.md").write_text("\n".join(L) + "\n\n" + curta, encoding="utf-8")
            n += 1

    # linha "Em outros estados" em cada ficha
    trocadas = 0
    for u in ufs:
        for f in est[u]["fornecedores"]:
            if not f.get("ficha"):
                continue
            arq = TRECHOS / f["ficha"]
            if not arq.exists():
                continue
            outros = "" if f["ind"] else linha_estados(f["_emp"], menos=u)
            linha = (f"**{f['nome']} em outros estados**: " + (outros + "." if outros else
                     f"só em {nome_uf[u]} entre os estados da base ({', '.join(ufs)}).")
                     + (" (empresa individual: não é cruzada entre estados)" if f["ind"] else ""))
            txt = arq.read_text(encoding="utf-8")
            txt = re.sub(r"\n\*\*[^\n]* em outros estados\*\*: [^\n]*\n", "\n", txt)
            # logo depois de "Clientes"
            txt = re.sub(r"(\*\*Clientes \(\d+\)\*\*: [^\n]*\n)", lambda m: m.group(1) + "\n" + linha + "\n", txt, count=1)
            arq.write_text(txt, encoding="utf-8")
            trocadas += 1
    print(f"{len(ufs)} estados; {len(varios)} fornecedores em 2+ estados; {n - 1} trechos NE + panorama; {trocadas} fichas com 'em outros estados'")
    return 0


if __name__ == "__main__":
    sys.exit(main())

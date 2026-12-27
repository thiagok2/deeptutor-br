#!/usr/bin/env python3
"""Concorrência por estado, para o especialista em mercado: `conhecimento/mercado/<UF>-concorrencia.md`.

Por que existe (Thiago, 27/12: "conhecer essas soluções e concorrências... não pode ser superficial"): a tabela larga de
concorrentes de `<UF>.md` vira trechos picados na busca e o parceiro respondia com um fornecedor só. Aqui cada coisa é
um trecho curto que se explica sozinho: rankings em lista, concorrência por tipo de solução e uma ficha por concorrente
(sempre com o nome do estado), para a busca achar e o parceiro montar ranking e comparação.

Mesmo filtro e mesma regra de pessoa física de `especialista_mercado.py` (importado, não copiado).

Uso:  <venv do sis2tea-backend>/bin/python concorrencia.py --uf PE
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import date
import json
import os
from pathlib import Path
import statistics
import sys

import psycopg2
from psycopg2.extras import RealDictCursor

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ / "specs" / "20261225-1800-mercado-pe-se-pb-rn" / "scripts")]
import especialista_mercado as em  # noqa: E402

DIRETOS = set(em.CONCORRE)
TOP_RANKING = 30
TOP_TIPO = 10
# como a equipe pergunta (sinônimos no título do trecho, para a busca achar)
SINONIMOS = {
    "formação e acompanhamento": "formação de professores, formação continuada, assessoria pedagógica, mentoria, cursos e alfabetização",
    "material didático e sistema de ensino": "livro didático, apostila, sistema de ensino, editoras",
    "avaliação, simulado e questões": "avaliação externa, simulado, banco de questões, avaliação diagnóstica",
    "plataforma e conteúdo digital": "plataforma digital, conteúdo digital, licença, aplicativo",
    "programa pedagógico (projetos, kits)": "projetos pedagógicos, kits pedagógicos, programas socioemocionais, paradidáticos",
    "software de gestão escolar": "sistema de gestão escolar, matrícula, diário eletrônico",
    "robótica e equipamento": "robótica educacional, kits de robótica, laboratório maker",
}


def modalidade_curta(c) -> str:
    m = (c.get("modalidade") or "").lower()
    if "inexig" in m:
        return "inexigibilidade"
    if "dispensa" in m:
        return "dispensa"
    if "preg" in m:
        return "pregão"
    if "concorr" in m:
        return "concorrência"
    return m or "outra"


def perfil(f) -> str:
    direto = sum(v for g, v in f["grupos"].items() if g in DIRETOS)
    princ = ", ".join(g for g, _ in sorted(f["grupos"].items(), key=lambda kv: -kv[1])[:2])
    if direto >= 0.5 * f["v"]:
        return f"concorrente direto do EduTrilha; o que mais vende: {princ}"
    return f"distribuidor ou fornecedor adjacente; o que mais vende: {princ}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--uf", required=True)
    a = ap.parse_args()
    sigla = a.uf.upper()
    arq = next(x for x in (em.FONTES / f"compras_educacao_{sigla}_v2.jsonl", em.FONTES / f"compras_educacao_{sigla}.jsonl") if x.exists())
    compras = [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()]
    if compras and "esfera" not in compras[0]:
        raise SystemExit(f"{arq.name} é do coletor antigo (sem esfera): esperar a coleta nova")
    destino = os.environ.get("DESTINO", "postgresql://thiagooliveira@localhost:5432/edutrilha")
    if "localhost" not in destino:
        raise SystemExit("só banco local")
    with psycopg2.connect(destino) as con, con.cursor(cursor_factory=RealDictCursor) as cur:
        d = em.carregar_banco(cur, sigla)
    em.gerar(d, compras, sigla, arq)  # anota filtro, grupo, pub e quem em cada compra (o texto não é usado aqui)
    mat = d["mat"]
    estado = d["estado"]
    ok = [c for c in compras if c.get("filtro") == "ok" and c.get("ano") in em.ANOS and c.get("pub") and c["pub"] != "pessoa física"]

    forn: dict[str, dict] = {}
    for c in ok:
        k = (c.get("cnpj") or "")[:8] or c["pub"]
        f = forn.setdefault(k, {"nome": c["pub"], "cnpj": c.get("cnpj"), "ind": c["pub"] == "empresa individual", "v": 0.0,
                                "cs": [], "redes": defaultdict(float), "grupos": defaultdict(float), "mod": Counter(), "anos": set()})
        f["v"] += c["valor"]; f["cs"].append(c); f["redes"][c["quem"]] += c["valor"]; f["grupos"][c["grupo"]] += c["valor"]
        f["mod"][modalidade_curta(c)] += c["valor"]; f["anos"].add(c["ano"])
    # Cada CNPJ de pessoa já é um fornecedor à parte; o número (por valor, dentro da UF) evita que pareçam um só.
    for i, f in enumerate(sorted((f for f in forn.values() if f["ind"]), key=lambda f: -f["v"]), 1):
        f["nome"] = f"empresa individual {sigla}-{i}"

    def rotulo(f) -> str:
        return f["nome"] if f["ind"] else f"{f['nome']} (CNPJ {f['cnpj']})"

    def vende(f, n=3) -> str:
        return "; ".join(f"{g} {em.reais(v)}" for g, v in sorted(f["grupos"].items(), key=lambda kv: -kv[1])[:n])

    CURTO = {"material didático e sistema de ensino": "material didático", "programa pedagógico (projetos, kits)": "programa/kits",
             "avaliação, simulado e questões": "avaliação", "plataforma e conteúdo digital": "plataforma",
             "formação e acompanhamento": "formação", "material escolar (consumo)": "material de consumo",
             "software de gestão escolar": "software de gestão", "robótica e equipamento": "robótica"}

    def curto(f, n=2) -> str:
        return ", ".join(f"{CURTO.get(g, g)} {em.pct(v, f['v'])}" for g, v in sorted(f["grupos"].items(), key=lambda kv: -kv[1])[:n])

    def nome_curto(f) -> str:
        return f["nome"]

    def blocos(titulo, itens, linha):
        for ini in range(0, len(itens), 10):
            parte = itens[ini:ini + 10]
            w(f"### {titulo} ({ini + 1} a {ini + len(parte)})\n")
            for i, f in enumerate(parte, ini + 1):
                w(f"{i}. {linha(f)}")
            w("")

    def por_aluno(c):
        m = mat.get(c["codigo_ibge"], (0, None))[1] if c.get("esfera") == "municipal" else None
        return c["valor"] / m if m else None

    P: list[str] = []
    w = P.append
    varios = sorted((f for f in forn.values() if len(f["redes"]) >= 2), key=lambda f: (-len(f["redes"]), -f["v"]))
    diretos = [f for f in forn.values() if sum(v for g, v in f["grupos"].items() if g in DIRETOS) >= 0.5 * f["v"]]
    # o 1º trecho da busca é o começo do arquivo: ele já traz o top 10 inteiro (a introdução longa vai para o fim)
    w(f"# Concorrência em {estado} ({sigla}): fornecedores de educação das redes, PNCP {em.ANOS[0]}–{em.ANOS[-1]}\n")
    sd_pct = lambda f: em.pct(f["mod"]["inexigibilidade"] + f["mod"]["dispensa"], f["v"])
    w(f"## Ranking em {estado}: fornecedores presentes em mais redes\n")
    blocos(f"Mais redes em {estado}", varios[:TOP_RANKING],
           lambda f: f"**{nome_curto(f)}** [{'D' if f in diretos else 'A'}]: {len(f['redes'])} redes, {em.reais(f['v'])} ({curto(f)})")
    w(f"Ordem: número de redes de {estado} atendidas, depois valor. [D] = concorrente direto do EduTrilha; [A] = distribuidor ou "
      "adjacente. Entre parênteses, a divisão do que vende. Detalhe de cada um: seção Ficha.\n")
    w(f"## Ranking em {estado}: concorrentes diretos do EduTrilha presentes em mais redes\n")
    w("Só quem vende sobretudo formação, material didático, avaliação, plataforma ou programa pedagógico. Sem disputa = inexigibilidade ou dispensa.\n")
    blocos(f"Concorrentes diretos em {estado}", sorted(diretos, key=lambda f: (-len(f["redes"]), -f["v"]))[:TOP_RANKING],
           lambda f: f"**{nome_curto(f)}**: {len(f['redes'])} {'rede' if len(f['redes']) == 1 else 'redes'}, {em.reais(f['v'])} ({curto(f)}), sem disputa {sd_pct(f)}")
    w(f"## Ranking em {estado}: fornecedores que mais venderam em valor\n")
    blocos(f"Maior valor em {estado}", sorted(forn.values(), key=lambda f: -f["v"])[:TOP_RANKING],
           lambda f: f"**{nome_curto(f)}**: {em.reais(f['v'])}, {len(f['redes'])} {'rede' if len(f['redes']) == 1 else 'redes'} ({curto(f)}), sem disputa {sd_pct(f)}")

    w(f"## Concorrência por tipo de solução em {estado}\n")
    fichas = {id(f) for f in varios[:TOP_RANKING]} | {id(f) for f in diretos if len(f["redes"]) >= 2}
    for g in em.CONCORRE + ["software de gestão escolar", "robótica e equipamento"]:
        cs = [c for c in ok if c["grupo"] == g]
        if not cs:
            continue
        tot = sum(c["valor"] for c in cs)
        fg = sorted(((f, f["grupos"].get(g, 0)) for f in forn.values() if f["grupos"].get(g)), key=lambda x: -x[1])
        top3 = sum(v for _, v in fg[:3])
        pa = [x for x in (por_aluno(c) for c in cs) if x]
        sd = sum(c["valor"] for c in cs if modalidade_curta(c) in ("inexigibilidade", "dispensa"))
        w(f"### {g} em {estado} ({SINONIMOS.get(g, g)}): quem domina é " + ", ".join(nome_curto(f) for f, _ in fg[:3]) + "\n")
        for i, (f, v) in enumerate(fg[:TOP_TIPO], 1):
            redes_g = sorted({c["quem"] for c in f["cs"] if c["grupo"] == g})
            w(f"{i}. **{nome_curto(f)}**: {em.reais(v)}, {len(redes_g)} {'rede' if len(redes_g) == 1 else 'redes'}, sem disputa {sd_pct(f)}")
            if g in DIRETOS and i <= 5:
                fichas.add(id(f))
        w(f"\n**Fato ({sigla}, {g})**: {em.reais(tot)} em {len(cs)} contratos, {len({c['quem'] for c in cs})} redes compradoras, "
          f"{len(fg)} fornecedores; os 3 maiores têm {em.pct(top3, tot)}; sem disputa (inexigibilidade ou dispensa) {em.pct(sd, tot)}"
          + (f"; R$ por aluno da rede por contrato: mediana {em.reais(statistics.median(pa))}" if pa else "") + ".\n")
        w("")

    w(f"## Ficha de cada concorrente em {estado}\n")
    w("Quem aparece nos rankings acima: o que vende, para quem, como vende e exemplos de contrato.\n")
    for f in sorted((f for f in forn.values() if id(f) in fichas), key=lambda f: (-len(f["redes"]), -f["v"])):
        w(f"### {f['nome']} em {estado}" + ("" if f["ind"] else f", CNPJ {f['cnpj']}") + "\n")
        redes = sorted(f["redes"].items(), key=lambda kv: -kv[1])
        mods = "; ".join(f"{m} {em.pct(v, f['v'])}" for m, v in f["mod"].most_common())
        ata = sum(1 for c in f["cs"] if c.get("ata_de_registro"))
        pa = [x for x in (por_aluno(c) for c in f["cs"]) if x]
        w(f"**Perfil**: {perfil(f)}.\n")
        w(f"**Fato ({sigla}, {min(f['anos'])}–{max(f['anos'])})**: {len(f['cs'])} contratos, {em.reais(f['v'])}, {len(redes)} "
          f"{'rede' if len(redes) == 1 else 'redes'}. Vende: {vende(f, 6)}. Como vende: {mods}; {ata} por ata de registro de preço"
          + (f"; R$ por aluno da rede por contrato: mediana {em.reais(statistics.median(pa))}" if pa else "") + ".\n")
        w(f"**Clientes ({len(redes)})**: " + ", ".join(f"{r} {em.reais(v)}" for r, v in redes) + ".\n")
        w("**Maiores contratos**:\n")
        for c in sorted(f["cs"], key=lambda c: -c["valor"])[:4]:
            w(f"- {c['quem']}, {c['ano']}, {em.reais(c['valor'])}, {modalidade_curta(c)}: {em.item_principal(c)}. "
              f"Objeto: {em.limpar_objeto(c, 200)}")
        w("")

    w(f"## Sobre esta página ({estado})\n")
    w(f"> Base interna da equipe do EduTrilha. Fonte: PNCP, compras de educação de {em.ANOS[0]} a {em.ANOS[-1]} (valor homologado ou "
      f"contratado, não o pago), mesmo filtro de [{sigla}.md]({sigla}.md). Contratos um a um: [{sigla}-contratos.md]({sigla}-contratos.md). "
      f"Gerado em {date.today():%d/%m/%Y} por `specs/20261226-2355-parceiro-de-mercado/concorrencia.py --uf {sigla}`.\n")
    w(f"**Fato ({sigla})**: {len(forn)} fornecedores venderam educação às redes de {estado}; {len(varios)} venderam para 2 redes ou mais; "
      f"{len(diretos)} têm a maior parte das vendas em formação, material didático, avaliação, plataforma ou programa pedagógico "
      "(concorrência direta do EduTrilha).\n")

    # Rankings e tipos de solução viram arquivos pequenos (um trecho cada, em trechos/): no arquivo grande eles caíam em
    # trechos misturados e perdiam a busca para as 153 fichas. O arquivo grande fica com as fichas e o "sobre".
    texto = "\n".join(P)
    corte = texto.index(f"## Ficha de cada concorrente em {estado}")
    topo, resto = texto[:corte], texto[corte:]
    pasta_t = em.SAIDA / "trechos"
    pasta_t.mkdir(exist_ok=True)
    for velho_arq in pasta_t.glob(f"{sigla}-*.md"):
        velho_arq.unlink()
    import re as _re
    partes = [s for s in _re.split(r"\n(?=### )", topo) if s.startswith("### ")]
    legenda = (f"\nFonte: PNCP {em.ANOS[0]}–{em.ANOS[-1]}, valor homologado ou contratado (não o pago), redes municipais e secretaria estadual de "
               f"{estado}. [D] = concorrente direto do EduTrilha; [A] = distribuidor ou adjacente. Sem disputa = inexigibilidade ou dispensa. "
               f"Ficha de cada fornecedor: {sigla}-concorrencia.md; contrato a contrato: {sigla}-contratos.md.\n")
    for n, s in enumerate(partes, 1):
        titulo = s.splitlines()[0][4:]
        slug = _re.sub(r"[^a-z0-9]+", "-", titulo.lower().encode("ascii", "ignore").decode())[:60].strip("-")
        corpo = s.split("\n", 1)[1].split("\n## ")[0].strip()
        (pasta_t / f"{sigla}-{n:02d}-{slug}.md").write_text(f"# {titulo} ({sigla}, concorrência)\n\n{corpo}\n{legenda}", encoding="utf-8")
    # panorama fixo (vai junto da alma: sempre à vista do parceiro, sem depender da busca)
    pan = [f"### {estado} ({sigla}): panorama da concorrência, PNCP {em.ANOS[0]}–{em.ANOS[-1]}",
           f"{len(forn)} fornecedores; {len(varios)} em 2 redes ou mais. Presentes em mais redes:"]
    pan += [f"{i}. {nome_curto(f)} [{'D' if f in diretos else 'A'}]: {len(f['redes'])} redes, {em.reais(f['v'])} ({curto(f)})"
            for i, f in enumerate(varios[:10], 1)]
    for g in em.CONCORRE:
        fg = sorted(((f, f["grupos"].get(g, 0)) for f in forn.values() if f["grupos"].get(g)), key=lambda x: -x[1])
        tot = sum(c["valor"] for c in ok if c["grupo"] == g)
        if not fg:
            continue
        pan.append(f"Quem domina {g} ({SINONIMOS.get(g, g)}; total {em.reais(tot)}): " + "; ".join(
            f"{nome_curto(f)} {em.reais(v)} em {len({c['quem'] for c in f['cs'] if c['grupo'] == g})} rede(s), sem disputa {sd_pct(f)}"
            for f, v in fg[:5]) + ".")
    (pasta_t / f"{sigla}-00-panorama.md").write_text("\n".join(pan) + "\n", encoding="utf-8")
    # fichas: uma por arquivo (no arquivo único, a ficha de um fornecedor caía no trecho do título do vizinho)
    corte_sobre = resto.index(f"## Sobre esta página ({estado})")
    fichas_txt, sobre = resto[:corte_sobre], resto[corte_sobre:]
    nf = 0
    for s in _re.split(r"\n(?=### )", fichas_txt):
        if not s.startswith("### "):
            continue
        nf += 1
        titulo = s.splitlines()[0][4:]
        corpo = s.split("\n", 1)[1].strip()
        (pasta_t / f"{sigla}-f{nf:03d}.md").write_text(f"# Ficha do fornecedor {titulo} ({sigla}, concorrência)\n\n{corpo}\n", encoding="utf-8")
    saida = em.SAIDA / f"{sigla}-concorrencia.md"
    saida.write_text(f"# Concorrência em {estado} ({sigla})\n\nRankings, quem domina cada tipo de solução e a ficha de cada fornecedor: "
                     f"arquivos trechos/{sigla}-*.md (um trecho por arquivo).\n\n" + sobre, encoding="utf-8")
    print(f"{len(partes)} trechos e {nf} fichas em {pasta_t}")
    print(f"{saida} ({len(P)} linhas, {saida.stat().st_size // 1024} KB, {len(fichas)} fichas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

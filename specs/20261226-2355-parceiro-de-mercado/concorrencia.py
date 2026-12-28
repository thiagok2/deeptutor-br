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
import re
import unicodedata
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


# ---------------------------------------------------------------- spec 20261228-0845 (mercado em profundidade)
TOP_VALOR, TOP_REDES = 15, 10
# Oferta do EduTrilha (R4): os tipos de CONCORRE; o que só o EduTrilha tem, com o padrão que mostraria o mesmo num produto deles.
SO_EDUTRILHA = [
    ("tutor de IA para o professor", r"intelig[êe]ncia artificial|\bIA\b|tutor (virtual|digital|inteligente)|chatbot"),
    ("dados da própria rede (Ideb, VAAR, ICMS educacional, finanças) no Observatório", r"observat[óo]rio|painel de (dados|indicadores|gest)|indicadores educacionais|business intelligence|\bBI\b"),
    ("banco de questões no formato do Saeb", r"banco de quest|simulado|saeb|avalia[çc][ãa]o (diagn|extern|da aprend)"),
    ("acompanhamento com resultado medido (avaliação antes e depois)", r"avalia[çc][ãa]o (diagn|extern|da aprend|de impacto)|monitoramento de (resultado|aprendiz)"),
]
COMPLEMENTA = {"robótica e equipamento", "software de gestão escolar", "cursos para alunos (profissionalizante, preparatório)"}
# Região metropolitana de Maceió (Lei Complementar estadual 18/1998 e alterações): "rede vizinha" de onde o EduTrilha está.
RM_MACEIO = {"Maceió", "Rio Largo", "Marechal Deodoro", "Pilar", "Satuba", "Santa Luzia do Norte", "Coqueiro Seco",
             "Barra de São Miguel", "Barra de Santo Antônio", "Paripueira", "Messias", "Atalaia", "Murici"}
STOP = set("de da do das dos e em para a o as os com por no na nos nas ao aos um uma servico servicos contratacao empresa "
           "especializada prestacao fornecimento aquisicao municipio municipal secretaria rede ensino educacao".split())


def amparo_curto(c) -> str:
    """Base legal da compra, em palavras (R3): por que não houve disputa, ou qual disputa houve."""
    a = c.get("amparo") or ""
    m = re.search(r"Art\.?\s*(\d+)[º°]?\s*,?\s*(caput|[IVXL]+)?\s*,?\s*([a-z])?\b", a)
    if not m:
        return modalidade_curta(c)
    art, inc, al = m.group(1), m.group(2) or "", m.group(3) or ""
    if art == "74":
        return {"I": "inexigibilidade: fornecedor exclusivo", "II": "inexigibilidade: setor artístico",
                "IV": "inexigibilidade: credenciamento", "V": "inexigibilidade: imóvel"}.get(inc) or (
            {"c": "inexigibilidade: notória especialização em assessoria ou consultoria",
             "f": "inexigibilidade: notória especialização em treinamento e aperfeiçoamento",
             "a": "inexigibilidade: notória especialização em estudo técnico ou projeto"}.get(al, "inexigibilidade: notória especialização")
            if inc == "III" else "inexigibilidade (sem inciso)")
    if art == "75":
        return {"I": "dispensa por valor (obra ou engenharia)", "II": "dispensa por valor (compra ou serviço)"}.get(inc, f"dispensa (art. 75, {inc})")
    if art == "28":
        return {"I": "pregão", "II": "concorrência"}.get(inc, "licitação")
    return modalidade_curta(c)


def _sem_pessoa(t: str) -> str:
    """Tira nome de autor e de pessoa do texto do item (a descrição livre traz autor de livro)."""
    t = em.limpar_objeto({"objeto": t}, 10_000)
    t = re.sub(r"\b(?i:" + "|".join(sorted(em.PRENOMES, key=len, reverse=True)) + r")(\s+(?:(?i:d[aeo]s?|e)\s+)?[A-ZÀ-Ú][A-ZÀ-Úa-zà-ú]+){1,4}",
               "[nome]", t)
    # resto de nome depois do [autor] ("[autor]. de Souza")
    t = re.sub(r"\[autor\]\.?\s*((?i:d[aeo]s?|e)\s+)?([A-ZÀ-Ú][a-zà-ú]+\b\s*)+", "[autor] ", t)
    return t


def _tokens(t: str) -> set[str]:
    n = unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()
    return {w for w in re.findall(r"[a-z]{4,}", n) if w not in STOP}


BUROCRACIA = re.compile(r"^(o objeto (do presente instrumento|deste termo|desta contrata[çc][ãa]o) [ée] (a )?)?"
                        r"((contrata[çc][ãa]o|aquisi[çc][ãa]o|presta[çc][ãa]o|fornecimento|registro de pre[çc]os?)( de| da| do| para)?\s+)*"
                        r"((empresa|institui[çc][ãa]o|pessoa jur[íi]dica)\s+)?(especializada\s+)?((em|para|na|no|de)\s+)?"
                        r"((presta[çc][ãa]o|execu[çc][ãa]o)( de| da| do)?\s+)?(servi[çc]os?\s+)?(t[ée]cnicos?\s+)?(especializados?\s+)?(educacionais\s+)?"
                        r"((de|da|do|destinados? [àa]|para|em)\s+)?", re.I)


# Antes do filtro de equipamento (o laboratório maker traz "equipamento" na descrição) e da lista geral de produtos.
PRODUTOS_ANTES = [
    ("formação de professores", r"capacita[çc][ãa]o de pessoal|gest[ãa]o da aprendizagem|forma[çc][ãa]o de formadores|forma[çc][ãa]o continuada"),
    ("robótica e laboratório maker", r"rob[óo]tic|ambiente tecnol[óo]gico|laborat[óo]rio (maker|de (ci[êe]ncias|inova|tecnolog|educa))|\bmaker\b|educa[çc][ãa]o cient[íi]fica"),
]


def descricao_curta(t: str, n=120) -> str:
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"^.{0,60}?especifica[çc][ãa]o:\s*", "", t, flags=re.I) if re.search(r"especifica[çc][ãa]o:", t[:80], re.I) else t
    t = BUROCRACIA.sub("", t).strip(" .,:;-")
    letras = [ch for ch in t if ch.isalpha()]
    if letras and sum(ch.isupper() for ch in letras) > 0.7 * len(letras):
        t = t.capitalize()
    t = t[:1].upper() + t[1:]
    return t[:n] + ("…" if len(t) > n else "")


def produtos(f, n=6) -> list[dict]:
    """O que o fornecedor vende (R2): itens dos contratos agrupados pelo tipo de produto, com até 3 descrições do PNCP de exemplo."""
    itens = []
    for c in f["cs"]:
        its = [i for i in c.get("itens") or [] if i.get("descricao")]
        if not its:
            its = [{"descricao": c.get("objeto") or "", "quantidade": 1, "valor_unitario": c["valor"], "valor": c["valor"], "unidade": "contrato"}]
        for i in its:
            v = i.get("valor") or (i.get("quantidade") or 0) * (i.get("valor_unitario") or 0)
            desc = i["descricao"]
            tipo = (next((nm for nm, p in PRODUTOS_ANTES if re.search(p, desc, re.I)), None)
                    or ("equipamento ou consumo" if em.NAO_PRODUTO.search(desc) else None)
                    or next((nm for nm, p in em.PRODUTOS if re.search(p, desc, re.I)), None) or c["grupo"].split(" (")[0])
            un = em.unidade_de(i.get("unidade")) if i.get("unidade") != "contrato" else "contrato"
            itens.append({"tipo": tipo, "desc": desc, "v": v or 0.0, "vu": i.get("valor_unitario"),
                          "un": "item" if un == "outra" else un, "rede": c["quem"], "ano": c["ano"]})
    por_tipo: dict[str, list] = defaultdict(list)
    for it in itens:
        por_tipo[it["tipo"]].append(it)
    saida = []
    for tipo, its in por_tipo.items():
        livro = tipo == "livro paradidático e literatura"
        exemplos, vistos = [], []
        for it in sorted(its, key=lambda x: -x["v"]):
            if livro or len(exemplos) >= 3:
                break
            d = descricao_curta(_sem_pessoa(it["desc"]))
            tk = _tokens(d)
            if any(len(tk & o) / max(1, len(tk | o)) >= 0.5 for o in vistos):
                continue
            vistos.append(tk)
            exemplos.append(f"{d} ({it['rede']}, {it['ano']}, {em.reais(it['v'])})")
        uns = Counter(i["un"] for i in its)
        un = uns.most_common(1)[0][0]
        vus = [i["vu"] for i in its if i.get("vu") and i["un"] == un]
        saida.append({"tipo": tipo, "v": sum(i["v"] for i in its), "redes": sorted({i["rede"] for i in its}),
                      "anos": sorted({i["ano"] for i in its}), "un": un, "vu": (min(vus), max(vus)) if vus else None,
                      "n": len(its), "exemplos": exemplos,
                      "rotulo": exemplos[0].rsplit(" (", 1)[0] if exemplos else tipo})
    saida.sort(key=lambda p: -p["v"])
    return saida[:n]


def principal_curto(prods) -> str:
    if not prods:
        return "não informado"
    p = prods[0]
    if p["rotulo"] == p["tipo"]:
        return p["tipo"]
    pal = p["rotulo"].split()
    return f"{p['tipo']}: " + " ".join(pal[:8]).rstrip(",;:.") + ("…" if len(pal) > 8 else "")


def relacao(f) -> str:
    direto = sum(v for g, v in f["grupos"].items() if g in DIRETOS)
    if direto >= 0.5 * f["v"]:
        return "concorre"
    princ = max(f["grupos"].items(), key=lambda kv: kv[1])[0]
    return "complementa" if princ in COMPLEMENTA else "não se cruza"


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
        cur.execute("select uf, municipio, esfera from identidade.redes where ativa and deleted_at is null")
        redes_edutrilha = [r for r in cur.fetchall()]
    em.gerar(d, compras, sigla, arq)  # anota filtro, grupo, pub e quem em cada compra (o texto não é usado aqui)
    mat = d["mat"]
    estado = d["estado"]
    ok = [c for c in compras if c.get("filtro") == "ok" and c.get("ano") in em.ANOS and c.get("pub") and c["pub"] != "pessoa física"]

    # Une CNPJ (raiz) e nome: mesmo CNPJ com nomes diferentes ou mesmo nome com CNPJs diferentes viram um fornecedor só.
    pai: dict[str, str] = {}
    def raiz(x):
        while pai.setdefault(x, x) != x:
            pai[x] = pai[pai[x]]; x = pai[x]
        return x
    def nomenorm(n):
        return re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFKD", n.upper()).encode("ascii", "ignore").decode())
    def chaves(c):
        r = (c.get("cnpj") or "")[:8]
        if c["pub"] == "empresa individual":
            return ["c:" + (r or "sem")]
        return [x for x in (r and "c:" + r, "n:" + nomenorm(c["pub"])) if x]
    for c in ok:
        ks = chaves(c)
        for x in ks[1:]:
            pai[raiz(x)] = raiz(ks[0])
    def chave(c):
        return raiz(chaves(c)[0])

    forn: dict[str, dict] = {}
    for c in ok:
        # Mesmo nome com CNPJs diferentes (Learning Set em AL: 2 CNPJs) é o mesmo fornecedor para o mercado; pessoa fica por CNPJ.
        k = chave(c)
        f = forn.setdefault(k, {"nome": c["pub"], "cnpj": c.get("cnpj"), "cnpjs": set(), "ind": c["pub"] == "empresa individual", "v": 0.0,
                                "cs": [], "redes": defaultdict(float), "grupos": defaultdict(float), "mod": Counter(), "anos": set()})
        if c.get("cnpj"): f["cnpjs"].add(c["cnpj"])
        f["cnpj"] = ", ".join(sorted(f["cnpjs"])) or f["cnpj"]
        f["v"] += c["valor"]; f["cs"].append(c); f["redes"][c["quem"]] += c["valor"]; f["grupos"][c["grupo"]] += c["valor"]
        f["mod"][modalidade_curta(c)] += c["valor"]; f["anos"].add(c["ano"])
    # Cada CNPJ de pessoa já é um fornecedor à parte; o número (por valor, dentro da UF) evita que pareçam um só.
    for i, f in enumerate(sorted((f for f in forn.values() if f["ind"]), key=lambda f: -f["v"]), 1):
        f["nome"] = f"empresa individual {sigla}-{i}"

    # R3: compras com mais de um vencedor (mesmo controle, outro CNPJ)
    vencedores: dict[str, set] = defaultdict(set)
    for c in compras:
        if c.get("controle"):
            vencedores[c["controle"]].add((c.get("cnpj") or "")[:8] or c.get("fornecedor"))
    # R1–R4: os que mais vendem = 15 maiores por valor + 10 em mais redes
    por_valor = sorted(forn.values(), key=lambda f: -f["v"])
    por_redes = sorted(forn.values(), key=lambda f: (-len(f["redes"]), -f["v"]))
    top = {id(f): f for f in por_valor[:TOP_VALOR] + por_redes[:TOP_REDES]}
    for f in forn.values():
        f["top"] = id(f) in top
        f["prods"] = produtos(f) if f["top"] else []
    ed_aqui = [r for r in redes_edutrilha if r["uf"] == sigla]

    def onde_edutrilha(f) -> str:
        if not ed_aqui:
            return f"o EduTrilha ainda não tem rede em {estado}"
        partes = []
        for r in ed_aqui:
            if r["esfera"] == "ESTADUAL":
                partes.append("vende para a Secretaria estadual, onde o EduTrilha está" if "Secretaria estadual" in f["redes"]
                              else "não vende para a Secretaria estadual, onde o EduTrilha está")
                continue
            mun = r["municipio"]
            if mun in f["redes"]:
                partes.append(f"vende em {mun}, onde o EduTrilha está ({em.reais(f['redes'][mun])})")
            else:
                viz = sorted(x for x in f["redes"] if x in RM_MACEIO) if mun == "Maceió" else []
                partes.append(f"não vende em {mun}" + (f"; vende na região metropolitana: {', '.join(viz)}" if viz else ""))
        return "; ".join(partes)

    def secoes_top(f):
        """Produtos, como entra nas redes e relação com o EduTrilha (R2–R4): só para os que mais vendem."""
        nm = f"{f['nome']} em {estado}"
        w("")
        w(f"**Produtos de {nm}**. Total de {nm}: {em.reais(f['v'])} em {len(f['redes'])} {'rede' if len(f['redes']) == 1 else 'redes'} "
          f"(este é o número para \"quanto vendeu\"). Abaixo, a divisão por produto pelos itens dos contratos no PNCP; a soma dos "
          "itens não é o total (itens sem valor ou sem descrição ficam de fora):\n")
        if not f["prods"]:
            w(f"- {nm}: não informado (contratos sem itens descritos).")
        for p in f["prods"]:
            faixa = ("" if not p["vu"] else f"; preço unitário {em.reais(p['vu'][0])}" +
                     (f" a {em.reais(p['vu'][1])}" if p["vu"][1] != p["vu"][0] else "") + f" por {p['un']}")
            anos = f"{p['anos'][0]}–{p['anos'][-1]}" if len(p["anos"]) > 1 else str(p["anos"][0])
            w(f"- {nm}, produto **{p['tipo']}**: {em.reais(p['v'])}, {len(p['redes'])} {'rede' if len(p['redes']) == 1 else 'redes'} "
              f"({', '.join(p['redes'][:6])}{'…' if len(p['redes']) > 6 else ''}), {anos}, {p['n']} {'item' if p['n'] == 1 else 'itens'}{faixa}."
              + (f" Como o PNCP descreve: {'; '.join(p['exemplos'])}." if p["exemplos"] else " Títulos de livros não listados (trazem nome de autor)."))
        w("")
        amp = Counter()
        for c in f["cs"]:
            amp[amparo_curto(c)] += c["valor"]
        recompra = sorted(r for r in f["redes"] if len({c["ano"] for c in f["cs"] if c["quem"] == r}) >= 2)
        ata = sum(1 for c in f["cs"] if c.get("ata_de_registro"))
        multi = sum(1 for c in f["cs"] if len(vencedores.get(c.get("controle"), ())) > 1)
        w(f"**Como {nm} entra nas redes**: " + "; ".join(f"{k} {em.pct(v, f['v'])}" for k, v in amp.most_common(5))
          + f". Recontrataram em outro ano: {', '.join(recompra) if recompra else 'nenhuma rede'}. "
          f"Por ata de registro de preço: {ata} de {len(f['cs'])} contratos. Compras com mais de um vencedor: {multi}.\n")
        rel = relacao(f)
        sobre = [(g, v) for g, v in sorted(f["grupos"].items(), key=lambda kv: -kv[1]) if g in DIRETOS]
        fora_ed = [(g, v) for g, v in sorted(f["grupos"].items(), key=lambda kv: -kv[1]) if g not in DIRETOS]
        texto_prod = " ".join(" ".join(p["exemplos"]) for p in f["prods"]) + " " + " ".join(c.get("objeto") or "" for c in f["cs"])
        so_ed = [nome for nome, pad in SO_EDUTRILHA if not re.search(pad, texto_prod, re.I)]
        tem_ja = [nome for nome, pad in SO_EDUTRILHA if re.search(pad, texto_prod, re.I)]
        w(f"**Relação de {nm} com o EduTrilha (leitura)**: {rel}. "
          + (f"Sobrepõe-se à oferta do EduTrilha em: {', '.join(f'{g} {em.reais(v)}' for g, v in sobre)}. " if sobre else "Não vende o que o EduTrilha oferece. ")
          + (f"Vende fora da oferta do EduTrilha: {', '.join(f'{g} {em.reais(v)}' for g, v in fora_ed)}. " if fora_ed else "")
          + (f"Os contratos dele não mostram: {'; '.join(so_ed)} (o que o EduTrilha tem). " if so_ed else "")
          + (f"Os contratos dele mencionam algo parecido com: {'; '.join(tem_ja)}. " if tem_ja else "")
          + f"Presença: {onde_edutrilha(f)}."
          + (" Pode ser parceiro (complemento), não concorrente." if rel == "complementa" else "") + "\n")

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
    # Ficha para todo fornecedor relevante: ranking, direto em 2+ redes ou venda de R$ 500 mil ou mais (citado pelo nome, tem de achar).
    fichas = set(top) | {id(f) for f in varios[:TOP_RANKING]} | {id(f) for f in diretos if len(f["redes"]) >= 2} | {id(f) for f in forn.values() if f["v"] >= 500_000}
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

    ordem_fichas: list[dict] = []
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
        if f["top"]:  # logo depois dos clientes: a busca acha o produto no começo da ficha (conferência 28/12)
            secoes_top(f)
            w("")
        # Todos os contratos, curtos, por rede (pergunta "quais contratos em X" sem depender do contratos.md).
        w("**Contratos por rede (todos)**:\n")
        for rede in sorted(f["redes"], key=lambda r: -f["redes"][r])[:25]:
            cs_r = sorted((c for c in f["cs"] if c["quem"] == rede), key=lambda c: (c["ano"], -c["valor"]))
            w(f"- {nome_curto(f)} em {rede}: " + "; ".join(f"{c['ano']} {em.reais(c['valor'])} {c['grupo'].split(' (')[0]}, {modalidade_curta(c)}" for c in cs_r[:8])
              + (f"; e mais {len(cs_r) - 8}" if len(cs_r) > 8 else ""))
        w("")
        w("**Maiores contratos**:\n")
        for c in sorted(f["cs"], key=lambda c: -c["valor"])[:4]:
            w(f"- {c['quem']}, {c['ano']}, {em.reais(c['valor'])}, {modalidade_curta(c)}: {em.item_principal(c)}. "
              f"Objeto: {em.limpar_objeto(c, 200)}")
        w("")
        ordem_fichas.append(f)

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
    assert nf == len(ordem_fichas), (nf, len(ordem_fichas))
    arq_ficha = {id(f): f"{sigla}-f{i:03d}.md" for i, f in enumerate(ordem_fichas, 1)}

    # R1: tabela-resumo dos que mais vendem, 8 linhas por trecho (cabeçalho repetido)
    tops = sorted(top.values(), key=lambda f: -f["v"])
    cab = ["Fornecedor", "Redes", "Valor 2023–26", "O que vende (produto principal)", "Como vende", "R$/aluno (mediana)", "Relação com o EduTrilha"]
    leg = (f"\nOs que mais vendem em {estado} ({sigla}): os {TOP_VALOR} maiores por valor e os {TOP_REDES} presentes em mais redes. Fonte: PNCP "
           f"{em.ANOS[0]}–{em.ANOS[-1]}, valor homologado ou contratado. Relação: concorre = a maior parte das vendas é o que o EduTrilha "
           "oferece (formação, material didático, avaliação e questões, plataforma, programa pedagógico); complementa = vende sobretudo "
           "robótica, software de gestão ou cursos para alunos; não se cruza = distribuidor ou outra área. Detalhe (produtos, como entra, "
           f"relação): ficha de cada fornecedor ({sigla}-fNNN.md).\n")
    for k in range(0, len(tops), 8):
        linhas = []
        for f in tops[k:k + 8]:
            pa = [x for x in (por_aluno(c) for c in f["cs"]) if x]
            m, mv = f["mod"].most_common(1)[0]
            linhas.append([f"{f['nome']} ({sigla})", str(len(f["redes"])), em.reais(f["v"]), principal_curto(f["prods"]).replace("|", "/"),
                           f"{m} {em.pct(mv, f['v'])}", em.reais(statistics.median(pa)) if pa else "—", relacao(f)])
        (pasta_t / f"{sigla}-00b-os-que-mais-vendem-{k // 8 + 1}.md").write_text(
            f"# Os que mais vendem em {estado} ({sigla}): tabela-resumo, parte {k // 8 + 1}\n\n" + em.tabela(cab, linhas) + "\n" + leg, encoding="utf-8")

    # R4: o EduTrilha e os líderes do estado
    L = [f"# O EduTrilha e os líderes de {estado} ({sigla})\n",
         f"Onde o EduTrilha está: {', '.join((r['municipio'] or 'Secretaria estadual') + '/' + r['uf'] for r in redes_edutrilha) or 'nenhuma rede'}. "
         "Leitura a partir dos contratos do PNCP; não é avaliação dos produtos.\n"]
    for rel_ in ("concorre", "complementa", "não se cruza"):
        grupo = [f for f in tops if relacao(f) == rel_]
        if not grupo:
            continue
        L.append(f"**{rel_.capitalize()} ({len(grupo)})**:\n")
        for f in grupo:
            L.append(f"- {f['nome']} em {estado}: {em.reais(f['v'])} em {len(f['redes'])} {'rede' if len(f['redes']) == 1 else 'redes'}; {principal_curto(f['prods'])}; {onde_edutrilha(f)}.")
        L.append("")
    (pasta_t / f"{sigla}-17-edutrilha-e-os-lideres.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # R5: dados para o regional.py (fora da base: pasta oculta, não é .md)
    dados = em.SAIDA / "trechos" / ".dados"
    dados.mkdir(exist_ok=True)
    pos_pan = {id(f): i for i, f in enumerate(varios[:10], 1)}
    lideres_tipo = {}
    for g in em.CONCORRE + sorted(COMPLEMENTA):
        fg = sorted(((f, f["grupos"].get(g, 0)) for f in forn.values() if f["grupos"].get(g)), key=lambda x: -x[1])
        lideres_tipo[g] = [[f["nome"], v] for f, v in fg[:5]]
    (dados / f"{sigla}.json").write_text(json.dumps({
        "uf": sigla, "estado": estado, "gerado": date.today().isoformat(), "lideres_tipo": lideres_tipo,
        "fornecedores": [{"nome": f["nome"], "ind": f["ind"], "raizes": sorted({x[:8] for x in f["cnpjs"]}),
                          "norm": [re.sub(r"[^A-Z0-9]", "", unicodedata.normalize("NFKD", n.upper()).encode("ascii", "ignore").decode())
                                   for n in sorted({c["pub"] for c in f["cs"]})],
                          "v": f["v"], "redes": len(f["redes"]), "grupos": dict(f["grupos"]), "top": f["top"],
                          "panorama": pos_pan.get(id(f)), "relacao": relacao(f), "principal": principal_curto(f["prods"]) if f["top"] else None,
                          "ficha": arq_ficha.get(id(f))}
                         for f in sorted(forn.values(), key=lambda f: -f["v"])]}, ensure_ascii=False), encoding="utf-8")

    saida = em.SAIDA / f"{sigla}-concorrencia.md"
    saida.write_text(f"# Concorrência em {estado} ({sigla})\n\nRankings, quem domina cada tipo de solução e a ficha de cada fornecedor: "
                     f"arquivos trechos/{sigla}-*.md (um trecho por arquivo).\n\n" + sobre, encoding="utf-8")
    print(f"{len(partes)} trechos e {nf} fichas em {pasta_t}")
    print(f"{saida} ({len(P)} linhas, {saida.stat().st_size // 1024} KB, {len(fichas)} fichas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

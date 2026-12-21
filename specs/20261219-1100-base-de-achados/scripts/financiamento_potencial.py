#!/usr/bin/env python3
"""Receita, Fundeb e potencial de ganho de receita (DCA Anexo I-C do Siconfi, VAAR do FNDE) em .md. Só leitura.

Uso:
  financiamento_potencial.py municipio IBGE "Nome" SAIDA.md
  financiamento_potencial.py estado SAIDA.md
Pares: Maceió contra as capitais do Nordeste; os demais contra municípios de Alagoas da mesma faixa de população.
**Potencial** = diferença para a referência dos pares (primeiro quartil e mediana), em R$ por ano; é ordem de grandeza, não meta nem previsão.
"""
import csv, io, re, statistics as st, subprocess, sys
from collections import defaultdict

CTA = {"impostos": "RO1.1.1.0.00.0.0", "iptu": "RO1.1.1.2.50.0.0", "iss": "RO1.1.1.4.51.0.0", "itbi": "RO1.1.1.2.53.0.0", "irrf": "RO1.1.1.3.03.0.0",
       "fpm": "RO1.7.1.1.51.0.0", "transf_total": "RO1.7.0.0.00.0.0", "icms": "RO1.7.2.1.50.0.0", "ipva": "RO1.7.2.1.51.0.0",
       "salario_educ": "RO1.7.1.4.50.0.0", "compl": "RO1.7.1.5.00.0.0", "fundeb": "RO1.7.5.1.00.0.0", "correntes": "RO1.0.0.0.00.0.0", "total": "TotalReceitas"}
INV = {v: k for k, v in CTA.items()}
CAPITAIS = {2111300: "São Luís", 2211001: "Teresina", 2304400: "Fortaleza", 2507507: "João Pessoa", 2611606: "Recife", 2704302: "Maceió", 2408102: "Natal", 2927408: "Salvador", 2800308: "Aracaju"}
ARQ = {2704302: "maceio", 2705507: "murici", 2706307: "palmeira-dos-indios"}
ANOS = list(range(2019, 2026))
ANO = 2025
PORTES = [("até 10 mil", 0, 10000), ("10 a 20 mil", 10000, 20000), ("20 a 50 mil", 20000, 50000), ("50 a 100 mil", 50000, 100000), ("100 mil ou mais", 100000, 1e12)]


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))


def fmt(v, d=0, p=False, rs=False, sinal=False):
    if v is None:
        return "—"
    t = f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    t = ("-" if v < 0 else "+" if sinal and v > 0 else "") + t
    return ("R$ " if rs else "") + t + ("%" if p else "")


def milhao(txt):
    """Concordância: 0,8 milhões -> 0,8 milhão (abaixo de 2 é singular), sem mexer em intervalos (1,3 a 2,1 milhões)."""
    return re.sub(r"(?<![\d.,])([+-]?[01],\d+)(\*\*)? milhões", r"\1\2 milhão", txt)


def mi(v, d=1):
    return None if v is None else v / 1e6


def carregar():
    D = {}
    defl = {int(r["ano"]): float(r["deflator"]) for r in q("select ano, deflator from staging.ibge_ipca")}
    R, pop = defaultdict(lambda: defaultdict(dict)), {}
    for r in q("select codigo_ibge c, ano_referencia a, cod_conta, coluna, valor, populacao from staging.tesouro_receita_dca where coluna in ('Receitas Brutas Realizadas','Deduções - FUNDEB')"):
        c, a = int(r["c"]), int(r["a"])
        if r["valor"] == "":
            continue
        v = float(r["valor"])
        if r["coluna"].startswith("Dedu"):
            if r["cod_conta"] == "ReceitasExcetoIntraOrcamentarias":
                R[c][a]["ded_fundeb"] = v * defl[a]
        elif r["cod_conta"] in INV:
            R[c][a][INV[r["cod_conta"]]] = v * defl[a]
        if r["populacao"]:
            pop[(c, a)] = int(r["populacao"])
    D["R"], D["pop"], D["defl"] = R, pop, defl
    D["mat"] = {(int(r["c"]), int(r["a"])): float(r["v"]) for r in q("select codigo_ibge c, ano_referencia a, valor v from observatorio.contexto_municipio where indicador='matriculas_basica_municipal'")}
    D["nome"] = {int(r["c"]): r["nome"] for r in q("select codigo_ibge c, nome from observatorio.municipios where uf='AL'")}
    D["vaar"] = defaultdict(dict)
    for r in q("select codigo_ibge c, ano_referencia a, valor, previsto from staging.fnde_vaar_valor"):
        D["vaar"][int(r["c"])][int(r["a"])] = (float(r["valor"]) * defl.get(int(r["a"]), 1.0), r["previsto"] in ("t", "true", "True"))
    D["fb"] = {int(r["c"]): {k: float(r[k]) if r[k] else None for k in ("vaaf", "vaat", "vaar", "vaat_antes")} for r in q("select codigo_ibge c, vaaf, vaat, vaar, vaat_antes from staging.fnde_fundeb_complementacao")}
    D["hab"] = {int(r["c"]): r["decisao"] for r in q("select codigo_ibge c, decisao from staging.fnde_vaar where ano_referencia=2027")}
    return D


def g(D, c, a, k):
    return D["R"].get(c, {}).get(a, {}).get(k)


def pc(D, c, a, k):
    v, p = g(D, c, a, k), D["pop"].get((c, a))
    return v / p if v is not None and p else None


def local_pc(D, c, a, itens=("iptu", "iss", "itbi")):
    vs = [g(D, c, a, k) for k in itens]
    p = D["pop"].get((c, a))
    return None if any(v is None for v in vs) or not p else sum(vs) / p


def fundeb_liq(D, c, a):
    f, comp, ded = g(D, c, a, "fundeb"), g(D, c, a, "compl"), g(D, c, a, "ded_fundeb")
    if f is None or ded is None:
        return None
    return f + (comp or 0) - ded


def quart(vs):
    vs = sorted(v for v in vs if v is not None)
    if len(vs) < 4:
        return None
    qs = st.quantiles(vs, n=4)
    return {"n": len(vs), "min": vs[0], "p25": qs[0], "med": st.median(vs), "p75": qs[2], "max": vs[-1]}


def pares(D, c):
    if c in CAPITAIS:
        return [x for x in CAPITAIS if x != c], "outras 8 capitais do Nordeste"
    p = D["pop"].get((c, ANO))
    for rot, lo, hi in PORTES:
        if p is not None and lo <= p < hi:
            return [x for x in D["nome"] if x != c and lo <= (D["pop"].get((x, ANO)) or -1) < hi], f"outros municípios de Alagoas com população de {rot} habitantes"
    return [], "sem pares"


def tabela_serie(D, c, titulo, linhas, anos, nota=""):
    out = [f"### {titulo}", ""] + ([nota, ""] if nota else []) + ["| Item | " + " | ".join(map(str, anos)) + " |", "|---|" + "---|" * len(anos)]
    for rot, fn, d, t in linhas:
        vs = [fn(a) for a in anos]
        if all(v is None for v in vs):
            continue
        out.append(f"| {rot} | " + " | ".join(fmt(v, d, p=(t == "p"), rs=(t == "r")) for v in vs) + " |")
    return out + [""]


def hab_curta(d):
    if not d:
        return "sem registro"
    return "habilitado" if d.startswith("Habilitado") else ("não habilitado" if d.startswith("Não") else d[:40])


def vaar_ref(D, a):
    """Valor por aluno do VAAR entre os municípios de AL que receberam no ano: P10, mediana e P90."""
    xs = []
    for c in D["nome"]:
        v = D["vaar"].get(c, {}).get(a)
        m = D["mat"].get((c, min(a, 2025)))
        if v and m:
            xs.append(v[0] / m)
    if len(xs) < 5:
        return None
    qs = st.quantiles(sorted(xs), n=10)
    return {"p10": qs[0], "med": st.median(xs), "p90": qs[8], "n": len(xs)}


def secao_vaar(D, c, nome):
    arq = f"{c}-{ARQ[c]}-receita-por-desempenho.md" if c in ARQ else "AL-receita-por-desempenho.md"
    out = ["## VAAR: receita que o município recebe ou deixa de receber", "",
           f"Contexto: {nome}/AL (IBGE {c}). Complementação VAAR do Fundeb (FNDE): só recebe quem cumpre as condicionalidades do ciclo. Valores em R$ de 2025; 2026 é previsão. O valor por aluno usa as matrículas da rede municipal (Censo Escolar, 2025 para 2025 e 2026).", "",
           f"| Ano | VAAR recebido | Por aluno | Por aluno, mediana dos que receberam em AL (P10 a P90) | Estimativa do que deixou de receber (de P10 a mediana) |", "|---|---|---|---|---|"]
    tot_lo = tot_hi = 0
    for a in (2023, 2024, 2025, 2026):
        v = D["vaar"].get(c, {}).get(a)
        m = D["mat"].get((c, min(a, 2025)))
        ref = vaar_ref(D, a)
        refs = f"{fmt(ref['med'], 0, rs=True)} ({fmt(ref['p10'], 0, rs=True)} a {fmt(ref['p90'], 0, rs=True)}; {ref['n']} municípios)" if ref else "—"
        if v:
            out.append(f"| {a}{' (previsto)' if v[1] else ''} | {fmt(v[0], 0, rs=True)} | {fmt(v[0] / m, 0, rs=True) if m else '—'} | {refs} | — |")
        elif ref and m:
            lo, hi = ref["p10"] * m, ref["med"] * m
            if a >= 2025:
                tot_lo, tot_hi = tot_lo + lo, tot_hi + hi
            out.append(f"| {a} | **não recebeu** | — | {refs} | {fmt(lo, 0, rs=True)} a {fmt(hi, 0, rs=True)} |")
        else:
            out.append(f"| {a} | não recebeu | — | {refs} | — |")
    dec = D["hab"].get(c)
    out += ["", f"- **Habilitação para o ciclo de 2027:** {hab_curta(dec)}. Decisão do FNDE: {dec or 'sem registro'}"]
    if tot_hi:
        out.append(f"- **Em 2025 e 2026 somados**, o município deixou de receber aproximadamente **{fmt(mi(tot_lo), 1)} a {fmt(mi(tot_hi), 1)} milhões de reais** (estimativa pelo valor por aluno de quem recebeu; a conta real depende do cálculo do FNDE, e o VAAR é distribuído entre todos os habilitados).")
    out += ["- **Não projetar 2027 com o valor por aluno de 2026:** o total nacional é fixo e há muito mais redes habilitadas em 2027 (cerca de 4.700, contra 3.038 que recebem em 2026). A estimativa para 2027 e o que move cada parcela estão em `" + arq + "`.",
            "- O VAAR exige cinco condicionalidades (Lei 14.113/2020, art. 14): I, diretor escolhido por critério técnico ou consulta; II, participação de pelo menos 80% no Saeb em cada série avaliada; III, redução das desigualdades raciais e socioeconômicas de aprendizagem; IV, lei estadual do ICMS educacional; V, currículo alinhado à BNCC. **Por que** o município recebeu ou não em cada ano, pelos dados oficiais do Inep, está em `" + arq.replace("receita-por-desempenho", "participacao-saeb-vaar") + "`; lá está também o valor de 2026 pela fórmula oficial, que é mais exato que a comparação com outros municípios usada aqui.", ""]
    return out, (tot_lo, tot_hi)


def municipio(ibge, nome, saida):
    c = int(ibge)
    conf = q(f"select nome from observatorio.municipios where codigo_ibge={c}")
    if not conf or conf[0]["nome"].lower() != nome.lower():
        sys.exit(f"Código {ibge} é '{conf[0]['nome'] if conf else '?'}', não '{nome}'. Conferir.")
    D = carregar()
    P, desc = pares(D, c)
    pop, mat = D["pop"].get((c, ANO)), D["mat"].get((c, ANO))
    ctx = f"{nome}/AL (IBGE {ibge})"
    R = [f"# {nome} (AL): receita, Fundeb e potencial de ganho de receita", "",
         f"Contexto: {ctx}. De onde vem o dinheiro da prefeitura, quanto o Fundeb devolve, quanto a União complementa e **quanto o município poderia ganhar a mais** se a arrecadação própria e o VAAR chegassem ao nível dos pares. É o retrato que o prefeito e o secretário precisam para decidir onde agir. Valores em R$ de 2025 (IPCA).", ""]
    # Resumo
    ded, fb, comp = g(D, c, ANO, "ded_fundeb"), g(D, c, ANO, "fundeb"), g(D, c, ANO, "compl")
    tr, cor, tot = g(D, c, ANO, "transf_total"), g(D, c, ANO, "correntes"), g(D, c, ANO, "total")
    liq = fundeb_liq(D, c, ANO)
    loc = local_pc(D, c, ANO)
    peers_loc = quart([local_pc(D, x, ANO) for x in P])
    peers_iptu = quart([pc(D, x, ANO, "iptu") for x in P])
    vaar_txt, (v_lo, v_hi) = secao_vaar(D, c, nome)
    pot = []
    if peers_iptu and pc(D, c, ANO, "iptu") is not None and pop:
        for rot, k in (("primeiro quartil", "p25"), ("mediana", "med")):
            pot.append((rot, max(peers_iptu[k] - pc(D, c, ANO, "iptu"), 0) * pop))
    R += ["## Resumo para decisão", ""]
    if tot and pop:
        R.append(f"- **Receita realizada de {ANO}:** {fmt(mi(tot), 1)} milhões ({fmt(tot / pop, 0, rs=True)} por habitante). {fmt(100 * tr / cor, 0, p=True)} da receita corrente vem de transferências; impostos próprios (IPTU, ISS, ITBI e IR retido) são {fmt(100 * g(D, c, ANO, 'impostos') / cor, 0, p=True)}.")
    if liq is not None and mat:
        R.append(f"- **Fundeb:** o município contribuiu com {fmt(mi(ded), 1)} milhões, recebeu {fmt(mi(fb), 1)} milhões e a União complementou {fmt(mi(comp), 1)} milhões: **saldo líquido de {fmt(mi(liq), 1)} milhões**, ou {fmt(liq / mat, 0, rs=True)} por aluno da rede municipal. Para cada R$ 1 posto no Fundeb voltam R$ {fmt((fb + (comp or 0)) / ded, 2)}.")
    if pot:
        R.append(f"- **IPTU:** {fmt(pc(D, c, ANO, 'iptu'), 0, rs=True)} por habitante, contra mediana de {fmt(peers_iptu['med'], 0, rs=True)} em {desc}. {"Já está acima do primeiro quartil dos pares; " if pot[0][1] == 0 else "Chegar ao primeiro quartil dos pares valeria cerca de **" + fmt(mi(pot[0][1]), 1) + " milhões por ano**; "}chegar à mediana, **{fmt(mi(pot[1][1]), 1)} milhões por ano** (referência de pares, não meta; ver limites).")
    if v_hi:
        R.append(f"- **VAAR:** sem receita em 2025 e 2026; estimativa de **{fmt(mi(v_lo), 1)} a {fmt(mi(v_hi), 1)} milhões** não recebidos nos dois anos. Habilitação para 2027: {hab_curta(D['hab'].get(c))}.")
    R.append("- Por lei, **no mínimo 25% da receita de impostos e transferências vai para a educação**: cada real de arrecadação própria a mais reforça a rede de ensino (ver cálculo abaixo).")
    R += ["", "## Como ler", "",
          f"- Contexto: {ctx}. Fonte da receita: Tesouro Nacional, Siconfi, Declaração de Contas Anuais (DCA, anexo I-C), receita bruta realizada, 2019 a 2025; Fundeb: FNDE. Declarado pelo município.",
          "- **O plano de contas mudou em 2022**: IPTU, ISS, ITBI, FPM, ICMS, Fundeb e complementação só aparecem separados de 2022 em diante; totais (receita total, corrente, impostos, transferências) valem desde 2019.",
          "- **Fundeb líquido** = receitas do Fundeb recebidas + complementação da União − dedução (contribuição) do município. Na receita declarada (até 2025) a complementação da União reúne VAAF, VAAT e VAAR; **a separação existe para a previsão de 2026** (seção abaixo).",
          "- \"—\" é sem dado (a prefeitura pode não ter declarado a conta), nunca zero.",
          "- **Potencial é diferença para a referência dos pares, não previsão**: arrecadar mais depende de cadastro, planta de valores, base econômica, cobrança e dívida ativa, e leva anos.", ""]
    # séries
    def S(k, a): return g(D, c, a, k)
    R += ["## Receita total e composição", ""]
    R += tabela_serie(D, c, "Totais, 2019 a 2025 (milhões de R$ de 2025)", [
        ("Receita total realizada", lambda a: mi(S("total", a)), 1, "n"), ("Receitas correntes", lambda a: mi(S("correntes", a)), 1, "n"),
        ("Impostos (IPTU, ISS, ITBI, IRRF e outros)", lambda a: mi(S("impostos", a)), 1, "n"), ("Transferências recebidas", lambda a: mi(S("transf_total", a)), 1, "n"),
        ("Transferências ÷ receita corrente", lambda a: (100 * S("transf_total", a) / S("correntes", a)) if S("transf_total", a) and S("correntes", a) else None, 0, "p"),
        ("Receita total por habitante (R$)", lambda a: (S("total", a) / D["pop"][(c, a)]) if S("total", a) and (c, a) in D["pop"] else None, 0, "r")], ANOS)
    R += tabela_serie(D, c, "Principais fontes, 2022 a 2025 (milhões de R$ de 2025)", [
        ("IPTU", lambda a: mi(S("iptu", a)), 1, "n"), ("ISS", lambda a: mi(S("iss", a)), 1, "n"), ("ITBI", lambda a: mi(S("itbi", a)), 1, "n"), ("IR retido na fonte", lambda a: mi(S("irrf", a)), 1, "n"),
        ("FPM (cota-parte)", lambda a: mi(S("fpm", a)), 1, "n"), ("ICMS (cota-parte)", lambda a: mi(S("icms", a)), 1, "n"), ("IPVA (cota-parte)", lambda a: mi(S("ipva", a)), 1, "n"),
        ("Salário-educação", lambda a: mi(S("salario_educ", a)), 1, "n")], list(range(2022, 2026)))
    R += tabela_serie(D, c, "Fundeb, 2019 a 2025 (milhões de R$ de 2025)", [
        ("Contribuição do município (dedução)", lambda a: mi(S("ded_fundeb", a)), 1, "n"), ("Receitas do Fundeb recebidas", lambda a: mi(S("fundeb", a)), 1, "n"),
        ("Complementação da União (VAAF, VAAT e VAAR)", lambda a: mi(S("compl", a)), 1, "n"), ("**Saldo líquido**", lambda a: mi(fundeb_liq(D, c, a)), 1, "n"),
        ("Saldo líquido por aluno da rede municipal (R$)", lambda a: (fundeb_liq(D, c, a) / D["mat"][(c, a)]) if fundeb_liq(D, c, a) is not None and D["mat"].get((c, a)) else None, 0, "r")], ANOS,
        "Receitas do Fundeb e complementação só estão separadas de 2022 em diante; antes, apenas a dedução aparece.")
    # pares
    R += [f"## Arrecadação própria contra os pares", "", f"Contexto: {ctx}, {ANO}. Pares: {desc} ({len(P)} com dado). Valores por habitante (população estimada do IBGE usada pela DCA), R$ de 2025.", "",
          f"| Tributo | {nome} | Mínimo | 1º quartil | Mediana | 3º quartil | Máximo |", "|---|---|---|---|---|---|---|"]
    for rot, fn in (("IPTU", lambda x: pc(D, x, ANO, "iptu")), ("ISS", lambda x: pc(D, x, ANO, "iss")), ("ITBI", lambda x: pc(D, x, ANO, "itbi")), ("IPTU + ISS + ITBI", lambda x: local_pc(D, x, ANO)),
                    ("Receita total por habitante", lambda x: pc(D, x, ANO, "total"))):
        qq = quart([fn(x) for x in P])
        if qq:
            R.append(f"| {rot} | {fmt(fn(c), 0, rs=True)} | {fmt(qq['min'], 0, rs=True)} | {fmt(qq['p25'], 0, rs=True)} | {fmt(qq['med'], 0, rs=True)} | {fmt(qq['p75'], 0, rs=True)} | {fmt(qq['max'], 0, rs=True)} |")
    R += [""]
    # potencial
    R += ["## Potencial de ganho de receita própria", "",
          f"Contexto: {ctx}, {ANO}, R$ de 2025 por ano. Quanto o município arrecadaria **a mais** se chegasse ao nível dos pares ({desc}). **Referência de comparação, não meta nem previsão.**", "",
          "| Tributo | Hoje (milhões) | Se chegasse ao 1º quartil dos pares | Se chegasse à mediana dos pares | Parte que a regra dos 25% destina à educação (mediana) |", "|---|---|---|---|---|"]
    tot_p25 = tot_med = 0
    for rot, k in (("IPTU", "iptu"), ("ISS", "iss"), ("ITBI", "itbi")):
        qq = quart([pc(D, x, ANO, k) for x in P])
        v = pc(D, c, ANO, k)
        if qq and v is not None and pop:
            gp, gm = max(qq["p25"] - v, 0) * pop, max(qq["med"] - v, 0) * pop
            tot_p25, tot_med = tot_p25 + gp, tot_med + gm
            R.append(f"| {rot} | {fmt(mi(g(D, c, ANO, k)), 1)} | +{fmt(mi(gp), 1)} | +{fmt(mi(gm), 1)} | {fmt(mi(0.25 * gm), 1)} |")
    R.append(f"| **Soma** | | **+{fmt(mi(tot_p25), 1)}** | **+{fmt(mi(tot_med), 1)}** | **{fmt(mi(0.25 * tot_med), 1)}** |")
    if g(D, c, ANO, "iptu") is None:
        ult = next((a for a in range(ANO - 1, 2021, -1) if g(D, c, a, "iptu") is not None), None)
        if ult and peers_iptu:
            vp = pc(D, c, ult, "iptu")
            R += ["", f"- **IPTU sem declaração em {ANO}:** a prefeitura não informou IPTU na conta de {ANO}; o último valor é de {ult}, {fmt(1000 * mi(g(D, c, ult, 'iptu')), 0)} mil reais ({fmt(vp, 0, rs=True)} por habitante). Com ele, chegar à mediana dos pares ({fmt(peers_iptu['med'], 0, rs=True)}) valeria cerca de {fmt(1000 * mi(max(peers_iptu['med'] - vp, 0) * pop), 0)} mil reais por ano e ao 3º quartil ({fmt(peers_iptu['p75'], 0, rs=True)}), {fmt(1000 * mi(max(peers_iptu['p75'] - vp, 0) * pop), 0)} mil. **Primeiro passo: verificar se foi erro de declaração ou se o imposto deixou de ser cobrado.**"]
    R += ["", "Leitura crítica:",
          "- **IPTU é a alavanca mais ligada à gestão** (cadastro imobiliário, planta genérica de valores, cobrança, dívida ativa). **ISS e ITBI dependem mais da economia local** (serviços, mercado imobiliário) e do cadastro de prestadores; ler o potencial deles com mais cautela.",
          "- Parte do ganho **não fica no caixa da educação**: 20% de impostos e transferências vão ao Fundeb (e voltam pelo saldo líquido), e o mínimo de 25% para educação é piso, não destinação automática do excedente.",
          "- Município grande tem base maior mas também mais isenções e imóveis sem cadastro; município pequeno tem base pequena e arrecadação que oscila. A comparação com pares é um ponto de partida para a conversa, não um diagnóstico.",
          f"- Esta base **não tem**: valor venal e número de imóveis cadastrados, taxa de inadimplência e estoque de dívida ativa, renúncias e isenções, data da última atualização da planta de valores, nem receita de taxas por serviço. Esses itens são o pedido de dados à Secretaria da Fazenda.", ""]
    # fundeb por aluno comparado
    qf = quart([(fundeb_liq(D, x, ANO) / D["mat"][(x, ANO)]) if fundeb_liq(D, x, ANO) is not None and D["mat"].get((x, ANO)) else None for x in P])
    qc = quart([(g(D, x, ANO, "compl") / D["mat"][(x, ANO)]) if g(D, x, ANO, "compl") is not None and D["mat"].get((x, ANO)) else None for x in P])
    qs = quart([(g(D, x, ANO, "salario_educ") / D["mat"][(x, ANO)]) if g(D, x, ANO, "salario_educ") is not None and D["mat"].get((x, ANO)) else None for x in P])
    if mat and (qf or qc or qs):
        R += ["## Fundeb, complementação e Salário-educação por aluno", "", f"Contexto: {ctx}, {ANO}, R$ de 2025 por aluno da rede municipal. Pares: {desc}.", "",
              f"| Item | {nome} | 1º quartil | Mediana | 3º quartil |", "|---|---|---|---|---|"]
        for rot, v, qq in (("Saldo líquido do Fundeb", (liq / mat) if liq is not None else None, qf), ("Complementação da União (VAAF + VAAT + VAAR)", (comp / mat) if comp is not None else None, qc),
                           ("Salário-educação (cota municipal)", (g(D, c, ANO, "salario_educ") / mat) if g(D, c, ANO, "salario_educ") is not None else None, qs)):
            if qq:
                R.append(f"| {rot} | {fmt(v, 0, rs=True)} | {fmt(qq['p25'], 0, rs=True)} | {fmt(qq['med'], 0, rs=True)} | {fmt(qq['p75'], 0, rs=True)} |")
        R += ["", "- A complementação por aluno é maior onde a receita do Fundeb por aluno é menor (VAAF e VAAT equalizam para cima); **município com complementação baixa pode estar acima do mínimo nacional, ou deixar de receber VAAT por não ter habilitação** (condições do FNDE).", ""]
    fb26 = D["fb"].get(c)
    if fb26:
        R += ["## Complementação da União prevista para 2026, por modalidade", "", f"Contexto: {ctx}. Portaria Interministerial MEC/MF 11/2026 (28/08/2026), valores correntes.", "",
              "| Modalidade | O que a define | Previsto em 2026 |", "|---|---|---|",
              f"| VAAF | Fundo do Estado abaixo do mínimo nacional por matrícula | {fmt(fb26['vaaf'], 0, rs=True) if fb26['vaaf'] else 'não recebe'} |",
              f"| VAAT | receita total por aluno da rede ({fmt(fb26['vaat_antes'], 0, rs=True)}) abaixo do mínimo nacional (R$ 10.192) | {fmt(fb26['vaat'], 0, rs=True) if fb26['vaat'] else 'não recebe'} |",
              f"| VAAR | cumprir condicionalidades e melhorar resultados | {fmt(fb26['vaar'], 0, rs=True) if fb26['vaar'] else 'não recebe'} |", "",
              "- VAAF e VAAT dependem das matrículas e da receita; **só o VAAR depende do desempenho**.", ""]
    R += vaar_txt
    R += ["## O que esta base não mostra (e como obter)", "",
          "- VAAF, VAAT e VAAR separados antes de 2026 (a base tem só a portaria de 2026).",
          "- Repasses de PNAE, PNATE e PDDE por aluno e escola (FNDE): em levantamento.",
          "- Receita realizada por fonte de recursos (impostos vinculados à educação), execução do MDE por bimestre (RREO, anexo 8, não retornou na API) e dívida ativa.",
          "- Convênios e transferências voluntárias da União e do Estado para a educação (obras, ônibus, creches).", "",
          "## Fontes", "", "- Tesouro Nacional, Siconfi, DCA anexo I-C (receita) e IBGE (população, IPCA); FNDE (VAAR); Inep (matrículas). Cópia bruta em `staging.tesouro_receita_dca`.", ""]
    open(saida, "w", encoding="utf-8").write(milhao("\n".join(R)))
    print(saida, len(R), "linhas")


def estado(saida):
    D = carregar()
    nomes = D["nome"]
    ctx = "Alagoas (UF 27)"
    R = ["# Alagoas: receita, Fundeb e potencial de ganho de receita dos municípios", "",
         f"Contexto: {ctx}, 102 municípios. De onde vem a receita das prefeituras, quanto o Fundeb devolve, onde a arrecadação própria está abaixo dos pares do mesmo porte e quanto de VAAR deixou de entrar. Serve para priorizar a assistência do Estado e mostrar o potencial de ganho às prefeituras. Valores em R$ de 2025 (IPCA), receita realizada de {ANO} (DCA, Siconfi).", ""]
    # totais
    rows = [c for c in nomes if g(D, c, ANO, "total") is not None]
    S = lambda k: sum(g(D, c, ANO, k) or 0 for c in rows)
    pop_t = sum(D["pop"].get((c, ANO), 0) for c in rows)
    R += ["## Os municípios somados", "", f"Contexto: {ctx}, {len(rows)} municípios com receita declarada em {ANO}, milhões de R$ de 2025.", "", "| Item | Valor |", "|---|---|",
          f"| Receita total | {fmt(mi(S('total')), 0)} |", f"| Impostos próprios (IPTU, ISS, ITBI, IRRF e outros) | {fmt(mi(S('impostos')), 0)} ({fmt(100 * S('impostos') / S('correntes'), 0, p=True)} da receita corrente) |",
          f"| Transferências | {fmt(mi(S('transf_total')), 0)} ({fmt(100 * S('transf_total') / S('correntes'), 0, p=True)} da receita corrente) |",
          f"| FPM | {fmt(mi(S('fpm')), 0)} |", f"| Receitas do Fundeb recebidas | {fmt(mi(S('fundeb')), 0)} |", f"| Complementação da União ao Fundeb | {fmt(mi(S('compl')), 0)} |",
          f"| Contribuição ao Fundeb (dedução) | {fmt(mi(S('ded_fundeb')), 0)} |", f"| Salário-educação | {fmt(mi(S('salario_educ')), 0)} |", ""]
    # capitais NE
    R += ["## Maceió entre as capitais do Nordeste", "", f"Contexto: Maceió/AL e capitais do Nordeste, {ANO}, R$ de 2025 por habitante.", "",
          "| Capital | População | Receita total por hab. | Transferências ÷ receita corrente | IPTU por hab. | ISS por hab. | ITBI por hab. | IPTU + ISS + ITBI por hab. |", "|---|---|---|---|---|---|---|---|"]
    for cod, nm in sorted(CAPITAIS.items(), key=lambda x: x[1]):
        R.append(f"| {nm} | {fmt(D['pop'].get((cod, ANO)))} | {fmt(pc(D, cod, ANO, 'total'), 0, rs=True)} | {fmt(100 * g(D, cod, ANO, 'transf_total') / g(D, cod, ANO, 'correntes'), 0, p=True) if g(D, cod, ANO, 'correntes') else '—'} | "
                 f"{fmt(pc(D, cod, ANO, 'iptu'), 0, rs=True)} | {fmt(pc(D, cod, ANO, 'iss'), 0, rs=True)} | {fmt(pc(D, cod, ANO, 'itbi'), 0, rs=True)} | {fmt(local_pc(D, cod, ANO), 0, rs=True)} |")
    R += [""]
    # potencial IPTU por porte
    R += ["## Potencial de arrecadação do IPTU, por porte", "", f"Contexto: {ctx}, {ANO}. Quanto os municípios abaixo da mediana do próprio porte arrecadariam a mais de IPTU se chegassem a ela. **Referência de pares, não meta nem previsão**; IPTU de município com cadastro incompleto ou sem declaração (\"—\") fica de fora.", "",
          "| Porte | Municípios com dado | Abaixo da mediana do porte | IPTU por hab. (mediana) | Ganho se chegassem à mediana (milhões/ano) | Ganho se chegassem ao 1º quartil (milhões/ano) | IPTU por hab. (3º quartil) | Ganho se chegassem ao 3º quartil (milhões/ano) |", "|---|---|---|---|---|---|---|---|"]
    tg_med = tg_p25 = tg_p75 = 0
    for rot, lo, hi in PORTES:
        cs = [c for c in nomes if lo <= (D["pop"].get((c, ANO)) or -1) < hi and pc(D, c, ANO, "iptu") is not None]
        if len(cs) < 4:
            continue
        qq = quart([pc(D, c, ANO, "iptu") for c in cs])
        gm = sum(max(qq["med"] - pc(D, c, ANO, "iptu"), 0) * D["pop"][(c, ANO)] for c in cs)
        gp = sum(max(qq["p25"] - pc(D, c, ANO, "iptu"), 0) * D["pop"][(c, ANO)] for c in cs)
        g75 = sum(max(qq["p75"] - pc(D, c, ANO, "iptu"), 0) * D["pop"][(c, ANO)] for c in cs)
        tg_med, tg_p25, tg_p75 = tg_med + gm, tg_p25 + gp, tg_p75 + g75
        R.append(f"| {rot} | {len(cs)} | {sum(1 for c in cs if pc(D, c, ANO, 'iptu') < qq['med'])} | {fmt(qq['med'], 0, rs=True)} | {fmt(mi(gm), 1)} | {fmt(mi(gp), 1)} | {fmt(qq['p75'], 0, rs=True)} | {fmt(mi(g75), 1)} |")
    R += [f"| **Total** | | | | **{fmt(mi(tg_med), 1)}** | **{fmt(mi(tg_p25), 1)}** | | **{fmt(mi(tg_p75), 1)}** |", "",
          "- **A mediana do IPTU por habitante nos municípios pequenos de Alagoas é de poucos reais**: na prática, a maior parte não arrecada IPTU de forma relevante. Por isso a mediana do porte é uma referência **baixa**; o 3º quartil mostra o que já é feito por um quarto dos municípios do mesmo porte, e é a leitura mais útil de potencial. Referência nacional de pares (outros estados) ainda não está na base.",
          "Leitura crítica:", "- O ganho vem da conta simples (diferença para a mediana do porte × população). Município sem IPTU declarado e capital (porte \"100 mil ou mais\" tem só dois municípios, sem pares suficientes) ficam de fora ou com leitura fraca; Maceió é analisado contra as capitais.",
          "- Cadastro imobiliário e planta de valores são ações do município; o Estado pode apoiar com assistência técnica, convênios de georreferenciamento e capacitação. É o tipo de assistência que o Estado presta e que **vira receita** nas prefeituras.", ""]
    # VAAR
    R += ["## VAAR: quem deixou de receber", "", f"Contexto: {ctx}. Municípios de Alagoas sem VAAR previsto em 2026 e estimativa do que deixaram de receber (valor por aluno de quem recebeu em 2026, do 10º percentil à mediana, × matrículas da rede municipal). **Estimativa**; o FNDE distribui o VAAR entre todos os habilitados. Habilitação para 2027 entre parênteses.", "",
          "| Município | Matrículas da rede municipal | VAAR 2025 | VAAR 2026 (previsto) | Estimativa não recebida em 2026 (milhões, de P10 a mediana) | Habilitação 2027 |", "|---|---|---|---|---|---|"]
    ref = vaar_ref(D, 2026)
    tlo = thi = 0
    sem = [c for c in nomes if D["vaar"].get(c, {}).get(2026) is None and D["mat"].get((c, 2025))]
    for c in sorted(sem, key=lambda c: -D["mat"][(c, 2025)]):
        m = D["mat"][(c, 2025)]
        lo, hi = ref["p10"] * m, ref["med"] * m
        tlo, thi = tlo + lo, thi + hi
        v25 = D["vaar"].get(c, {}).get(2025)
        h = D["hab"].get(c, "—")
        h = "habilitado" if h.startswith("Habilitado") else ("**não habilitado**" if h.startswith("Não") else h)
        R.append(f"| {nomes[c]} | {fmt(m)} | {fmt(v25[0], 0, rs=True) if v25 else 'não recebeu'} | não previsto | {fmt(mi(lo), 1)} a {fmt(mi(hi), 1)} | {h} |")
    R += [f"| **Total** ({len(sem)} municípios) | | | | **{fmt(mi(tlo), 1)} a {fmt(mi(thi), 1)}** | |", "",
          f"Leitura crítica:", f"- Em 2026 recebem VAAR {len([c for c in nomes if D['vaar'].get(c, {}).get(2026)])} municípios de Alagoas; os {len(sem)} da tabela não, e entre eles estão os dois maiores. A estimativa pressupõe que receberiam o mesmo valor por aluno dos que receberam.",
          "- Os três municípios não habilitados para 2027 (Olivença, Porto Real do Colégio e Teotônio Vilela) não cumpriram a condicionalidade III, segundo a decisão do FNDE; os demais estão habilitados, o que **abre a possibilidade de o VAAR voltar em 2027**. O valor por aluno de 2027, porém, deve ser bem menor que o de 2026, porque muito mais redes dividem o mesmo total: ver `AL-receita-por-desempenho.md`.",
          "- O que o Estado pode fazer: apoiar as condições (gestão escolar por critério técnico, participação no Saeb, currículo alinhado à BNCC, regime de colaboração) é assistência que vira receita.", ""]
    # tabela dos 102
    R += ["## Os 102 municípios: receita e Fundeb", "", f"Contexto: {ctx}, {ANO}, R$ de 2025. Ordem alfabética, não é ranking. \"—\" é sem declaração (nunca zero). Saldo líquido do Fundeb = recebido + complementação − contribuição, por aluno da rede municipal.", "",
          "| Município | População | Receita total por hab. | Transferências ÷ receita corrente | IPTU + ISS + ITBI por hab. | Saldo líquido do Fundeb por aluno | Complementação da União por aluno | VAAR 2025 | VAAR 2026 (previsto) |", "|---|---|---|---|---|---|---|---|---|"]
    for c in sorted(nomes, key=lambda c: nomes[c]):
        m = D["mat"].get((c, ANO))
        lq = fundeb_liq(D, c, ANO)
        comp = g(D, c, ANO, "compl")
        v25, v26 = D["vaar"].get(c, {}).get(2025), D["vaar"].get(c, {}).get(2026)
        R.append(f"| {nomes[c]} | {fmt(D['pop'].get((c, ANO)))} | {fmt(pc(D, c, ANO, 'total'), 0, rs=True)} | "
                 f"{fmt(100 * g(D, c, ANO, 'transf_total') / g(D, c, ANO, 'correntes'), 0, p=True) if g(D, c, ANO, 'correntes') and g(D, c, ANO, 'transf_total') is not None else '—'} | {fmt(local_pc(D, c, ANO), 0, rs=True)} | "
                 f"{fmt(lq / m, 0, rs=True) if lq is not None and m else '—'} | {fmt(comp / m, 0, rs=True) if comp is not None and m else '—'} | {fmt(v25[0], 0, rs=True) if v25 else 'não recebeu'} | {fmt(v26[0], 0, rs=True) if v26 else 'não previsto'} |")
    R += ["", "## Fontes", "", "- Tesouro Nacional, Siconfi, DCA anexo I-C; FNDE (VAAR); IBGE (população, IPCA); Inep (matrículas). Cópia bruta em `staging.tesouro_receita_dca`. O plano de contas mudou em 2022: detalhes por tributo valem de 2022 em diante.", ""]
    open(saida, "w", encoding="utf-8").write(milhao("\n".join(R)))
    print(saida, len(R), "linhas")


if __name__ == "__main__":
    if sys.argv[1] == "municipio":
        municipio(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        estado(sys.argv[2])

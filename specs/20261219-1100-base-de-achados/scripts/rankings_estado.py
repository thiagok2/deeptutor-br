#!/usr/bin/env python3
"""Rankings da rede estadual de Alagoas (Seduc), escola a escola. Só leitura. Uso: rankings_estado.py SAIDA.md"""
import csv, io, statistics, subprocess, sys
from collections import defaultdict

def q(sql):
    o = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(o)))

def f(x): return None if x in (None, "") else float(x)
def n1(x): return "—" if x is None else f"{x:.1f}".replace(".", ",")
def pct(x): return "—" if x is None else f"{x*100:.1f}%".replace(".", ",")
def ints(x): return "—" if x in (None, "") else f"{int(float(x)):,}".replace(",", ".")
def sg(x): return ("+" if x >= 0 else "−") + n1(abs(x))

SMALL = {"de", "da", "do", "das", "dos", "e", "a", "o"}
KEEP = {"CEPA", "EEEP", "EE", "CE", "EJA", "II", "III", "IV", "AL", "UFAL", "CAIC", "NEI", "CEEM", "CETI", "CEI"}
_ROM = __import__("re").compile(r"(?<![\wÀ-ÿ])(ii|iii|iv|vi|vii|viii|ix|xi|xii)(?![\wÀ-ÿ])", __import__("re").I)


def titulo(s):
    out = []
    ws = s.split()
    for i, w in enumerate(ws):
        if len(w) == 1 and ((i > 0 and len(ws[i - 1]) == 1) or (i + 1 < len(ws) and len(ws[i + 1]) == 1)):
            out.append(w.upper()); continue
        out.append(w.upper() if w.upper() in KEEP else (w.lower() if w.lower() in SMALL and i > 0 else w.capitalize()))
    return _ROM.sub(lambda m: m.group(1).upper(), " ".join(out))

ETR = {"ENSINO_MEDIO": "ensino médio", "ANOS_FINAIS": "anos finais", "ANOS_INICIAIS": "anos iniciais"}
esc = q("""select i.codigo_inep, i.nome, i.localizacao, m.nome as municipio, m.codigo_ibge, c.matriculas_total, c.matriculas_ensino_medio, c.matriculas_anos_finais, c.matriculas_anos_iniciais, c.matriculas_eja,
 c.matriculas_profissional, c.matriculas_integral_ensino_medio, c.matriculas_integral_anos_finais, c.matriculas_integral_anos_iniciais, c.matriculas_educacao_especial, c.turmas_total, c.docentes_total,
 c.tem_rampa, c.tem_banheiro_acessivel, c.tem_internet, c.tem_biblioteca, c.tem_laboratorio_informatica
 from observatorio.instituicoes i join observatorio.municipios m on m.id=i.municipio_id
 join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025
 where i.rede ilike 'estadual' and m.uf='AL' order by i.nome""")
NOME = {e["codigo_inep"]: titulo(e["nome"]) for e in esc}
ESC = {e["codigo_inep"]: e for e in esc}
cods = ",".join(f"'{c}'" for c in NOME)
ideb = defaultdict(lambda: defaultdict(dict))
for r in q(f"select codigo_inep, etapa, edicao, ideb, rendimento, proficiencia_mt, proficiencia_lp from observatorio.ideb_da_instituicao where codigo_inep in ({cods}) and edicao>=2015"):
    ideb[r["codigo_inep"]][r["etapa"]][int(r["edicao"])] = r
meta = {}
for r in q(f"select codigo, etapa, meta, atingiu_meta from observatorio.comparacao_posicao where nivel='ESCOLA' and edicao=2025 and indicador='ideb' and codigo in ({cods})"):
    meta[(r["codigo"], r["etapa"])] = r

def v(c, et, ed):
    r = ideb[c].get(et, {}).get(ed)
    return f(r["ideb"]) if r else None

I25 = {et: {c: v(c, et, 2025) for c in NOME if v(c, et, 2025) is not None} for et in ETR}
D = {et: {c: v(c, et, 2025) - v(c, et, 2023) for c in I25[et] if v(c, et, 2023) is not None} for et in ETR}
CTX = "Contexto: Alagoas, rede estadual de ensino (Secretaria de Estado da Educação, Seduc), Ideb 2025 e Censo Escolar 2025."

def mun(c): return ESC[c]["municipio"]

def ranking(et, rot):
    ks = sorted(I25[et], key=lambda c: -I25[et][c]); n = len(ks)
    pos, ant = {}, None
    for i, c in enumerate(ks):
        if ant is None or I25[et][c] != ant[1]: ant = (i + 1, I25[et][c])
        pos[c] = ant[0]
    out = []
    for a in range(0, n, 25):
        p = ks[a:a + 25]
        out += [f"### Ranking do Ideb 2025, {rot}, escolas estaduais de Alagoas: posições {pos[p[0]]} a {pos[p[-1]]} de {n}", "",
                f"{CTX} Ranking das {n} escolas estaduais com Ideb divulgado em 2025 no {rot}, da maior para a menor nota (empates dividem a posição).", "",
                "| Pos. | Escola (INEP) | Município | Ideb 2025 | Aprovação | Variação 2023→2025 | Meta |", "|---|---|---|---|---|---|---|"]
        for c in p:
            r = ideb[c][et][2025]; m = meta.get((c, et)); d = D[et].get(c)
            out.append(f"| {pos[c]} | {NOME[c]} ({c}) | {mun(c)} | {n1(I25[et][c])} | {pct(f(r['rendimento']))} | {sg(d) if d is not None else 'sem 2023'} | {'atingiu' if m and m['atingiu_meta']=='t' else ('não atingiu' if m and m['atingiu_meta']=='f' else '—')} |")
        out.append("")
    return out

def altas_quedas(et, rot):
    ks = sorted(D[et], key=lambda c: -D[et][c]); n = len(ks)
    sub = sum(1 for x in D[et].values() if x > 0.04); cai = sum(1 for x in D[et].values() if x < -0.04)
    out = [f"### Maiores altas e quedas do Ideb de 2023 para 2025, {rot}, escolas estaduais de Alagoas ({n} escolas comparáveis)", "",
           f"{CTX} Variação entre duas edições não indica tendência nem causa. {sub} escolas subiram, {cai} caíram e {n - sub - cai} ficaram estáveis.", "",
           "| Escola (INEP) | Município | Ideb 2023 | Ideb 2025 | Variação |", "|---|---|---|---|---|"]
    k = min(20, n // 2)
    for tit, sel in (("maiores altas", ks[:k]), ("maiores quedas", ks[-k:][::-1])):
        out.append(f"| **{tit}** | | | | |")
        for c in sel:
            out.append(f"| {NOME[c]} ({c}) | {mun(c)} | {n1(v(c, et, 2023))} | {n1(v(c, et, 2025))} | {sg(D[et][c])} |")
    out.append("")
    return out

def por_municipio():
    g = defaultdict(list)
    for c in NOME: g[mun(c)].append(c)
    out = ["### Escolas estaduais por município de Alagoas", "", f"{CTX} Para cada município: escolas estaduais, matrículas, etapas atendidas e Ideb 2025 do ensino médio (mediana das escolas com Ideb; com 1 ou 2 escolas, ler como situação da escola, não do município).", "",
           "| Município | Escolas | Matrículas | Ensino médio | Anos finais | EJA | Tempo integral | Ideb EM 2025 (mediana; n) | Ideb anos finais 2025 (mediana; n) |", "|---|---|---|---|---|---|---|---|---|"]
    for m in sorted(g, key=lambda m: (-sum(int(float(ESC[c]["matriculas_total"] or 0)) for c in g[m]), m)):
        cs = g[m]
        S = lambda k: sum(int(float(ESC[c][k] or 0)) for c in cs)
        integ = S("matriculas_integral_ensino_medio") + S("matriculas_integral_anos_finais") + S("matriculas_integral_anos_iniciais")
        e = [I25["ENSINO_MEDIO"][c] for c in cs if c in I25["ENSINO_MEDIO"]]; fi = [I25["ANOS_FINAIS"][c] for c in cs if c in I25["ANOS_FINAIS"]]
        out.append(f"| {m} | {len(cs)} | {ints(S('matriculas_total'))} | {ints(S('matriculas_ensino_medio'))} | {ints(S('matriculas_anos_finais'))} | {ints(S('matriculas_eja'))} | {ints(integ)} ({integ/S('matriculas_total')*100:.0f}%) | {n1(statistics.median(e)) + '; ' + str(len(e)) if e else '—'} | {n1(statistics.median(fi)) + '; ' + str(len(fi)) if fi else '—'} |")
    out.append("")
    return out

def estrutura():
    out = ["### Tempo integral, educação profissional, EJA e acessibilidade nas escolas estaduais de Alagoas (Censo 2025)", "", f"{CTX} Dados declarados ao Censo.", ""]
    integ = lambda c: sum(int(float(ESC[c][k] or 0)) for k in ("matriculas_integral_ensino_medio", "matriculas_integral_anos_finais", "matriculas_integral_anos_iniciais"))
    tot = sum(int(float(ESC[c]["matriculas_total"] or 0)) for c in NOME); ti = sum(integ(c) for c in NOME)
    com = [c for c in NOME if integ(c) > 0]
    tempo_total = [c for c in NOME if int(float(ESC[c]["matriculas_total"] or 0)) > 0 and integ(c) >= 0.9 * int(float(ESC[c]["matriculas_total"]))]
    out.append(f"**Tempo integral:** {len(com)} de {len(NOME)} escolas declaram alguma matrícula integral; {ints(ti)} matrículas de {ints(tot)} ({ti/tot*100:.1f}%). {len(tempo_total)} escolas têm 90% ou mais das matrículas em tempo integral: " + "; ".join(f"{NOME[c]} ({mun(c)}) {ints(integ(c))}" for c in sorted(tempo_total, key=lambda c: -integ(c))[:25]) + ("; e outras." if len(tempo_total) > 25 else "."))
    out.append("")
    prof = sorted([c for c in NOME if int(float(ESC[c]["matriculas_profissional"] or 0)) > 0], key=lambda c: -int(float(ESC[c]["matriculas_profissional"])))
    out.append(f"**Educação profissional:** {len(prof)} escolas estaduais declaram matrículas de educação profissional, somando {ints(sum(int(float(ESC[c]['matriculas_profissional'])) for c in prof))}. Maiores: " + "; ".join(f"{NOME[c]} ({mun(c)}) {ints(ESC[c]['matriculas_profissional'])}" for c in prof[:20]) + ".")
    out.append("")
    eja = sorted([c for c in NOME if int(float(ESC[c]["matriculas_eja"] or 0)) > 0], key=lambda c: -int(float(ESC[c]["matriculas_eja"])))
    out.append(f"**EJA:** {len(eja)} escolas estaduais, {ints(sum(int(float(ESC[c]['matriculas_eja'])) for c in eja))} matrículas. Maiores: " + "; ".join(f"{NOME[c]} ({mun(c)}) {ints(ESC[c]['matriculas_eja'])}" for c in eja[:15]) + ".")
    out.append("")
    sa = sorted([c for c in NOME if int(float(ESC[c]["matriculas_educacao_especial"] or 0)) > 0 and ESC[c]["tem_rampa"] != "t" and ESC[c]["tem_banheiro_acessivel"] != "t"], key=lambda c: -int(float(ESC[c]["matriculas_educacao_especial"])))
    out.append(f"**Escolas com alunos de educação especial que declaram não ter rampa nem banheiro acessível:** {len(sa)} escolas, {sum(int(float(ESC[c]['matriculas_educacao_especial'])) for c in sa)} matrículas de educação especial. Maiores: " + "; ".join(f"{NOME[c]} ({mun(c)}) {ESC[c]['matriculas_educacao_especial']}" for c in sa[:25]) + ".")
    out.append("")
    at = {c: int(float(ESC[c]["matriculas_total"])) / float(ESC[c]["turmas_total"]) for c in NOME if f(ESC[c]["turmas_total"]) and float(ESC[c]["turmas_total"]) > 0}
    out.append("**Maiores turmas (alunos por turma, 20 maiores):** " + "; ".join(f"{NOME[c]} ({mun(c)}) {n1(at[c])}" for c in sorted(at, key=lambda c: -at[c])[:20]) + ".")
    out.append("")
    ni = [c for c in NOME if ESC[c]["tem_internet"] != "t"]; nb = [c for c in NOME if ESC[c]["tem_biblioteca"] != "t"]; nl = [c for c in NOME if ESC[c]["tem_laboratorio_informatica"] != "t"]
    out.append(f"**Itens de infraestrutura:** {len(ni)} escolas não declaram internet, {len(nb)} não declaram biblioteca e {len(nl)} não declaram laboratório de informática (de {len(NOME)} escolas).")
    out.append("")
    return out

def metas():
    out = ["### Metas do Ideb 2025: quem atingiu, escolas estaduais de Alagoas", "", CTX, ""]
    for et, rot in ETR.items():
        ok = [c for c in I25[et] if meta.get((c, et), {}).get("atingiu_meta") == "t"]; no = [c for c in I25[et] if meta.get((c, et), {}).get("atingiu_meta") == "f"]
        out.append(f"**{rot.capitalize()}:** {len(ok)} atingiram e {len(no)} não atingiram a meta do Inep ({len(I25[et])} com Ideb" + (f"; {len(I25[et]) - len(ok) - len(no)} sem meta divulgada" if len(I25[et]) - len(ok) - len(no) else "") + ").")
        out.append("- Mais distantes da meta: " + "; ".join(f"{NOME[c]} ({mun(c)}) Ideb {n1(I25[et][c])}, meta {n1(f(meta[(c, et)]['meta']))}" for c in sorted(no, key=lambda c: I25[et][c] - f(meta[(c, et)]['meta']))[:12]) + ".")
        out.append("")
    return out

R = ["# Alagoas: rede estadual (Seduc), rankings, altas, quedas e municípios", "",
     CTX + " Este arquivo responde perguntas de comparação dentro da rede estadual: melhores e piores escolas, quem subiu e quem caiu, municípios, metas, tempo integral, educação profissional e acessibilidade. Cada seção repete o contexto para poder ser lida isoladamente.", "",
     "## Como ler", "- Ideb 2025 e Censo 2025 (Inep). Comparação **dentro da rede estadual**; as escolas municipais ficam nos arquivos de cada município.",
     "- Variação entre duas edições não é tendência, e os dados não dizem a causa.", "- Escolas estaduais com ensino médio e anos finais aparecem nos dois rankings; escolas pequenas ou sem divulgação (ND) ficam fora.", "- Colégios com regras próprias de ingresso (como os colégios da Polícia Militar) podem ter perfil de alunos diferente das demais escolas; não verificamos aqui as regras de cada um.", "- Município é o da localização da escola. A divisão em regionais da Seduc não está nas bases.", "",
     "## Panorama", "", f"{CTX} Total de escolas estaduais com Censo 2025: {len(NOME)}; matrículas: {ints(sum(int(float(ESC[c]['matriculas_total'] or 0)) for c in NOME))}."]
for et, rot in ETR.items():
    vals = list(I25[et].values())
    top = sorted(I25[et], key=lambda c: -I25[et][c])[:5]; bot = sorted(I25[et], key=lambda c: I25[et][c])[:5]
    R += ["", f"- **{rot.capitalize()}:** {len(vals)} escolas com Ideb em 2025; mediana {n1(statistics.median(vals))}, mínimo {n1(min(vals))}, máximo {n1(max(vals))}. Cinco maiores: " + "; ".join(f"{NOME[c]} ({mun(c)}) {n1(I25[et][c])}" for c in top) + ". Cinco menores: " + "; ".join(f"{NOME[c]} ({mun(c)}) {n1(I25[et][c])}" for c in bot) + "."]
R.append("")
for et, rot in ETR.items():
    R += [f"## {rot.capitalize()}: ranking, altas e quedas", ""] + ranking(et, rot) + altas_quedas(et, rot)
R += ["## Municípios", ""] + por_municipio() + ["## Metas do Ideb", ""] + metas() + ["## Estrutura, tempo integral, profissional e acessibilidade", ""] + estrutura()
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(R))
print(len(NOME), "escolas;", len(" ".join(R).split()), "palavras →", sys.argv[1])

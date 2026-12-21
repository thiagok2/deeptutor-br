#!/usr/bin/env python3
"""Coortes, persistência, decomposição fluxo × aprendizagem, equidade e demanda × oferta, por rede.

Uso:
  python3 analises_rede2.py mun IBGE "Nome" SAIDA.md
  python3 analises_rede2.py estado AL SAIDA.md
Só leitura no banco local edutrilha.
"""
import csv, io, math, subprocess, sys, statistics, unicodedata
from collections import defaultdict

modo = sys.argv[1]
if modo == "mun":
    IBGE, NOMEMUN, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
    ETAPAS = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais"}
else:
    IBGE, NOMEMUN, OUT = None, "Alagoas", sys.argv[3]
    ETAPAS = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais", "ENSINO_MEDIO": "ensino médio"}
ED = [2015, 2017, 2019, 2021, 2023, 2025]


def q(sql):
    o = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(o)))


def f(x):
    return None if x in (None, "") else float(x)


def n1(x):
    return "—" if x is None else f"{x:.1f}".replace(".", ",")


def n2(x):
    return "—" if x is None else f"{x:.2f}".replace(".", ",")


def sg(x, d=1):
    return "—" if x is None else (("+" if x >= 0 else "−") + f"{abs(x):.{d}f}".replace(".", ","))


def pc(x, d=0):
    return "—" if x is None else f"{x*100:.{d}f}%".replace(".", ",").replace("-", "−")


def mil(x):
    return "—" if x is None else f"{int(round(x)):,}".replace(",", ".")


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def semacento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


_ROM = __import__("re").compile(r"(?<![\wÀ-ÿ])(ii|iii|iv|vi|vii|viii|ix|xi|xii)(?![\wÀ-ÿ])", __import__("re").I)


def tit(s):
    small = {"de", "da", "do", "das", "dos", "e"}
    return _ROM.sub(lambda m: m.group(1).upper(), " ".join(w.lower() if w.lower() in small and i else w.capitalize() for i, w in enumerate(s.split())))


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); rk = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            rk[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return rk


def spearman(a, b):
    if len(a) < 8:
        return None
    ra, rb = ranks(a), ranks(b)
    ma, mb = mean(ra), mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else None


if modo == "mun":
    chk = q(f"select nome from observatorio.municipios where codigo_ibge={IBGE}")
    assert chk and semacento(chk[0]["nome"]).lower() == semacento(NOMEMUN).lower(), f"código {IBGE} não é {NOMEMUN}"
    where = f"m.codigo_ibge={IBGE} and i.rede ilike 'municipal'"
    rede_txt = "rede municipal"
else:
    where = "m.uf='AL' and i.rede ilike 'estadual'"
    rede_txt = "rede estadual"

rows = q(f"""select i.codigo_inep, i.nome, m.nome as municipio, i.localizacao, c.matriculas_total, c.matriculas_anos_iniciais, c.matriculas_anos_finais,
 c.matriculas_ensino_medio, c.matriculas_creche, c.matriculas_pre_escola, c.matriculas_branca, c.matriculas_preta, c.matriculas_parda, c.matriculas_amarela,
 c.matriculas_indigena, c.matriculas_cor_nao_declarada, c.matriculas_educacao_especial, c.tem_rampa, c.tem_banheiro_acessivel, c.turmas_total, c.salas_utilizadas
 from observatorio.instituicoes i join observatorio.municipios m on m.id=i.municipio_id
 join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025 where {where}""")
S = {}
for r in rows:
    d = {k: (f(v) or 0) for k, v in r.items() if k.startswith("matriculas") or k in ("turmas_total", "salas_utilizadas")}
    d.update({"nome": tit(r["nome"]), "mun": tit(r["municipio"]), "rural": not r["localizacao"].upper().startswith("URB"),
              "acess": (r["tem_rampa"] == "t") + (r["tem_banheiro_acessivel"] == "t")})
    S[r["codigo_inep"]] = d
cods = ",".join(f"'{c}'" for c in S)
bairro = {}
for r in q("select co_entidade, no_bairro from staging.tb_unidade_ensino_censo_inep where nu_ano_censo=2025 and no_bairro is not null"):
    c = r["co_entidade"].zfill(8)
    if c in S:
        bairro[c] = tit(semacento(r["no_bairro"]))
for c in S:
    S[c]["bairro"] = bairro.get(c)
ID = defaultdict(lambda: defaultdict(dict))
for r in q(f"select codigo_inep, etapa, edicao, ideb, rendimento, proficiencia_mt, proficiencia_lp from observatorio.ideb_da_instituicao where codigo_inep in ({cods}) and edicao>=2015"):
    ID[r["codigo_inep"]][r["etapa"]][int(r["edicao"])] = {k: f(r[k]) for k in ("ideb", "rendimento", "proficiencia_mt", "proficiencia_lp")}
INSE = {r["codigo_inep"]: f(r["inse_media"]) for r in q(f"select codigo_inep, inse_media from observatorio.comparacao_escola where edicao=2025 and codigo_inep in ({cods})")}

# séries oficiais de rede
SER = defaultdict(dict)
if modo == "mun":
    qs = f"select 'R' as g, etapa, edicao, ideb, rendimento, nota_padronizada, proficiencia_mt, proficiencia_lp from observatorio.ideb_do_municipio where codigo_ibge={IBGE} and rede='MUNICIPAL' union all select 'AL', etapa, edicao, ideb, rendimento, nota_padronizada, proficiencia_mt, proficiencia_lp from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede='PUBLICA' union all select 'BR', etapa, edicao, ideb, rendimento, nota_padronizada, proficiencia_mt, proficiencia_lp from observatorio.ideb_do_territorio where nivel='BRASIL' and rede='PUBLICA'"
    glab = {"R": f"{NOMEMUN}, rede municipal", "AL": "Alagoas, rede pública", "BR": "Brasil, rede pública"}
else:
    qs = "select 'R' as g, etapa, edicao, ideb, rendimento, nota_padronizada, proficiencia_mt, proficiencia_lp from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede='ESTADUAL' union all select 'AL', etapa, edicao, ideb, rendimento, nota_padronizada, proficiencia_mt, proficiencia_lp from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede='PUBLICA' union all select 'BR', etapa, edicao, ideb, rendimento, nota_padronizada, proficiencia_mt, proficiencia_lp from observatorio.ideb_do_territorio where nivel='BRASIL' and rede='ESTADUAL'"
    glab = {"R": "Alagoas, rede estadual", "AL": "Alagoas, rede pública (todas as redes públicas)", "BR": "Brasil, rede estadual"}
for r in q(qs):
    SER[(r["g"], r["etapa"])][int(r["edicao"])] = {k: f(r[k]) for k in ("ideb", "rendimento", "nota_padronizada", "proficiencia_mt", "proficiencia_lp")}

L = [f"# {NOMEMUN} ({'AL, IBGE ' + IBGE if IBGE else 'estado'}): {rede_txt}, coortes, persistência, fluxo × aprendizagem, equidade e demanda × oferta", "",
     f"Uso: cinco análises para gestão e pesquisa sobre a {rede_txt} de {NOMEMUN}: (1) ganho de aprendizagem da mesma turma do 5º ao 9º ano; (2) se as escolas mantêm a posição na rede ao longo do tempo; (3) quanto da variação do Ideb vem do fluxo (aprovação) e quanto da aprendizagem (Saeb); (4) equidade por cor/raça, nível socioeconômico, zona rural e educação especial; (5) demanda, cobertura e uso das salas. Contexto: {NOMEMUN}, {rede_txt}, Ideb e Saeb (Inep), Censo Escolar 2025, Censo Demográfico 2022.", "",
     "## Como ler", "",
     "- **Coorte:** turma que faz o Saeb do 5º ano (anos iniciais) em um ano e do 9º ano (anos finais) quatro anos depois. A escala do Saeb é comparável entre as duas etapas, então a diferença é o ganho de aprendizagem **aproximado**. A turma real muda (migração, troca de rede, reprovação, abandono), e o grupo do 9º ano pode incluir alunos de outras redes: **é um indicador da rede, não de uma turma acompanhada nominalmente**.",
     "- **Fluxo × aprendizagem:** Ideb = nota padronizada do Saeb × taxa de aprovação. A decomposição usa variação logarítmica: parte do Ideb que vem da nota (aprendizagem) e parte que vem da aprovação (fluxo). É aritmética, não causa.",
     "- **Equidade:** compara grupos de escolas definidos pelo perfil dos alunos matriculados (Censo). Não há resultado por aluno ou por grupo racial nesta base; diferença entre escolas não é diferença entre alunos.",
     "- **Demanda e oferta:** população do Censo 2022 (fixa) contra matrículas do Censo Escolar. As taxas aqui são matrículas ÷ população da faixa e **podem passar de 100%** (alunos fora da idade, EJA, outras faixas). Cálculo próprio; pode divergir do indicador de atendimento citado em outros arquivos, cujo denominador pode ter definição diferente.", ""]

# ======================= 1. coortes
L += ["## 1. Coortes: ganho do 5º ao 9º ano", ""]
PAIRS = [(2015, 2019), (2017, 2021), (2019, 2023), (2021, 2025)]
L += [f"Contexto: {NOMEMUN}, {rede_txt}. Saeb médio (Matemática e Português) da rede no 5º ano (anos iniciais) em um ano e no 9º ano (anos finais) quatro anos depois, com Alagoas e Brasil como referência.", "",
      "| Grupo | Coorte (5º ano → 9º ano) | Matemática 5º | Matemática 9º | Ganho Mat | Português 5º | Português 9º | Ganho Port |", "|---|---|---|---|---|---|---|---|"]
tem = False
ganhos = {}
for g, nm in glab.items():
    ai, af = SER.get((g, "ANOS_INICIAIS"), {}), SER.get((g, "ANOS_FINAIS"), {})
    for a, b in PAIRS:
        if ai.get(a) and af.get(b) and ai[a]["proficiencia_mt"] is not None and af[b]["proficiencia_mt"] is not None:
            gm = af[b]["proficiencia_mt"] - ai[a]["proficiencia_mt"]
            gp = af[b]["proficiencia_lp"] - ai[a]["proficiencia_lp"]
            ganhos[(g, a)] = (gm, gp)
            tem = True
            L.append(f"| {nm} | {a} → {b} | {n1(ai[a]['proficiencia_mt'])} | {n1(af[b]['proficiencia_mt'])} | {sg(gm)} | {n1(ai[a]['proficiencia_lp'])} | {n1(af[b]['proficiencia_lp'])} | {sg(gp)} |")
L.append("")
if tem:
    pre = [(ganhos[("R", a)]) for a in (2015, 2017) if ("R", a) in ganhos]
    pos = [(ganhos[("R", a)]) for a in (2019, 2021) if ("R", a) in ganhos]
    if pre and pos:
        todas = [(a_, ganhos[("R", a_)]) for a_ in (2015, 2017, 2019, 2021) if ("R", a_) in ganhos]
        pior = min(todas, key=lambda x: x[1][0] + x[1][1])
        melhor = max(todas, key=lambda x: x[1][0] + x[1][1])
        L += [f"**Leitura.** Ganho médio das coortes que terminaram o 9º ano antes da pandemia (2015→2019 e 2017→2021): {sg(mean([x[0] for x in pre]))} em Matemática e {sg(mean([x[1] for x in pre]))} em Português. Coortes 2019→2023 e 2021→2025: {sg(mean([x[0] for x in pos]))} e {sg(mean([x[1] for x in pos]))}. Maior ganho somado: coorte {melhor[0]}→{melhor[0] + 4} (Mat {sg(melhor[1][0])}, Port {sg(melhor[1][1])}); menor: coorte {pior[0]}→{pior[0] + 4} (Mat {sg(pior[1][0])}, Port {sg(pior[1][1])}). Atenção: a coorte que fez o 5º ano em 2021 parte de um nível baixo (efeito da pandemia), o que facilita um ganho grande depois; o ganho mede a distância entre dois pontos, não a qualidade do ensino no período.", ""]
    if any(v[0] > 80 or v[1] > 90 for (g, _), v in ganhos.items() if g == "R"):
        L += ["**Atenção: ganho incompatível com aprendizagem real em quatro anos** (mais de 80 pontos em Matemática ou 90 em Português; o Brasil fica entre 29 e 57). Trate como **possível ruptura de série** (mudança de participação, de regra de divulgação ou de aplicação do Saeb) até confirmação com o Inep ou a Secretaria; **não use como evidência de ganho**.", ""]
    if modo != "mun":
        L += ["**Atenção:** em Alagoas os anos iniciais são atendidos sobretudo pelas redes municipais; a rede estadual tem poucos alunos nessa etapa. O ganho da rede estadual compara um 5º ano pequeno com um 9º ano maior, **e não acompanha a mesma turma**; a linha de Alagoas (todas as redes públicas) é a mais comparável.", ""]
else:
    L += ["Sem pares de edições com Saeb nas duas etapas para a rede.", ""]
# por escola
esc2 = [c for c in S if "ANOS_INICIAIS" in ID[c] and "ANOS_FINAIS" in ID[c]]
gs = []
for c in esc2:
    for a, b in ((2019, 2023), (2021, 2025)):
        x, y = ID[c]["ANOS_INICIAIS"].get(a), ID[c]["ANOS_FINAIS"].get(b)
        if x and y and x["proficiencia_mt"] is not None and y["proficiencia_mt"] is not None:
            gs.append((c, a, b, y["proficiencia_mt"] - x["proficiencia_mt"], y["proficiencia_lp"] - x["proficiencia_lp"]))
if len(gs) >= 5:
    L += [f"**Escolas que têm anos iniciais e finais** ({len(set(x[0] for x in gs))} escolas, {len(gs)} coortes). Ganho médio em Matemática {sg(mean([x[3] for x in gs]))} e em Português {sg(mean([x[4] for x in gs]))} pontos. Maiores ganhos: " + "; ".join(f"{S[x[0]]['nome']} {x[1]}→{x[2]} (Mat {sg(x[3])}, Port {sg(x[4])})" for x in sorted(gs, key=lambda x: -(x[3] + x[4]))[:4]) + ". Menores: " + "; ".join(f"{S[x[0]]['nome']} {x[1]}→{x[2]} (Mat {sg(x[3])}, Port {sg(x[4])})" for x in sorted(gs, key=lambda x: x[3] + x[4])[:4]) + ".", ""]
else:
    L += [f"Poucas escolas da rede têm Saeb nas duas etapas ({len(set(x[0] for x in gs))}); a análise por escola não foi feita.", ""]

# ======================= 2. persistência
L += ["## 2. Persistência: as escolas mantêm a posição?", ""]
for et, rot in ETAPAS.items():
    pan = [c for c in S if et in ID[c] and all(ID[c][et].get(e) and ID[c][et][e]["ideb"] is not None for e in (2019, 2025))]
    L += [f"### {rot.capitalize()}", ""]
    if len(pan) < 12:
        L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}. Só {len(pan)} escolas com Ideb em 2019 e 2025; análise de quartis não feita (mínimo 12).", ""]
        continue

    def quart(vals):
        o = sorted(vals, key=lambda c: -vals[c]); n = len(o)
        return {c: min(3, int(i * 4 / n)) for i, c in enumerate(o)}  # 0 = topo
    q19 = quart({c: ID[c][et][2019]["ideb"] for c in pan})
    q25 = quart({c: ID[c][et][2025]["ideb"] for c in pan})
    mat = [[0] * 4 for _ in range(4)]
    for c in pan:
        mat[q19[c]][q25[c]] += 1
    nome = ["Q4 (topo)", "Q3", "Q2", "Q1 (base)"]
    mesmo = sum(mat[i][i] for i in range(4))
    rho = spearman([ID[c][et][2019]["ideb"] for c in pan], [ID[c][et][2025]["ideb"] for c in pan])
    pan2 = [c for c in pan if ID[c][et].get(2023) and ID[c][et][2023]["ideb"] is not None]
    rho2 = spearman([ID[c][et][2023]["ideb"] for c in pan2], [ID[c][et][2025]["ideb"] for c in pan2]) if len(pan2) >= 8 else None
    L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}. {len(pan)} escolas com Ideb em 2019 e 2025. Linhas = quartil em 2019; colunas = quartil em 2025.", "",
          "| Quartil em 2019 \\ em 2025 | Q4 (topo) | Q3 | Q2 | Q1 (base) | Total |", "|---|---|---|---|---|---|"]
    for i in range(4):
        L.append(f"| {nome[i]} | " + " | ".join(str(x) for x in mat[i]) + f" | {sum(mat[i])} |")
    topo = mat[0][0] / sum(mat[0]) if sum(mat[0]) else None
    base = mat[3][3] / sum(mat[3]) if sum(mat[3]) else None
    saltos = [c for c in pan if abs(q19[c] - q25[c]) >= 2]
    L += ["", f"**Leitura.** {mesmo} de {len(pan)} escolas ({pc(mesmo/len(pan))}) ficam no mesmo quartil em 2019 e 2025 (ao acaso esperaria-se 25%). Do quarto de cima em 2019, {pc(topo)} continuam no topo; do quarto de baixo, {pc(base)} continuam na base. Correlação de postos 2019–2025: {n2(rho)}" + (f"; 2023–2025: {n2(rho2)}" if rho2 is not None else "") + f". {len(saltos)} escolas mudaram dois quartis ou mais.", ""]
    if saltos:
        saltos.sort(key=lambda c: q19[c] - q25[c])
        sub = [c for c in saltos if q25[c] < q19[c]]
        cai = [c for c in saltos if q25[c] > q19[c]]
        L += ["Subiram dois quartis ou mais: " + ("; ".join(f"{S[c]['nome']} ({nome[q19[c]]} → {nome[q25[c]]}, Ideb {n1(ID[c][et][2019]['ideb'])} → {n1(ID[c][et][2025]['ideb'])})" for c in sub[:6]) or "nenhuma") + ". Caíram dois quartis ou mais: " + ("; ".join(f"{S[c]['nome']} ({nome[q19[c]]} → {nome[q25[c]]}, Ideb {n1(ID[c][et][2019]['ideb'])} → {n1(ID[c][et][2025]['ideb'])})" for c in cai[:6]) or "nenhuma") + ". Escola pequena troca de quartil com facilidade; confirmar com a série completa antes de concluir.", ""]

# ======================= 3. decomposição
L += ["## 3. Fluxo × aprendizagem: de onde vem a variação do Ideb", ""]
L += [f"Contexto: {NOMEMUN}, {rede_txt}. Ideb = nota padronizada do Saeb × aprovação. Para cada período, a variação do logaritmo do Ideb é dividida entre a nota (aprendizagem) e a aprovação (fluxo).", ""]
PER = [(2015, 2019), (2019, 2025), (2023, 2025)]
for et, rot in ETAPAS.items():
    L += [f"### {rot.capitalize()}", "", "| Grupo | Período | Ideb | Nota padronizada | Aprovação | Variação da nota | Variação da aprovação | Parte da variação por aprendizagem | Parte por fluxo |", "|---|---|---|---|---|---|---|---|---|"]
    achou = False
    for g, nm in glab.items():
        s = SER.get((g, et), {})
        for a, b in PER:
            x, y = s.get(a), s.get(b)
            if not x or not y or None in (x["nota_padronizada"], y["nota_padronizada"], x["rendimento"], y["rendimento"]) or not x["nota_padronizada"] or not y["nota_padronizada"]:
                continue
            dn = math.log(y["nota_padronizada"] / x["nota_padronizada"])
            dp = math.log(y["rendimento"] / x["rendimento"])
            tot = dn + dp
            if abs(tot) < 0.03:
                parte = ("não calculada (variação total do Ideb pequena)", "—")
            else:
                parte = (pc(dn / tot), pc(dp / tot))
            achou = True
            L.append(f"| {nm} | {a} → {b} | {n1(x['ideb'])} → {n1(y['ideb'])} | {n2(x['nota_padronizada'])} → {n2(y['nota_padronizada'])} | {pc(x['rendimento'])} → {pc(y['rendimento'])} | {sg((y['nota_padronizada'] / x['nota_padronizada'] - 1) * 100, 1)}% | {sg((y['rendimento'] / x['rendimento'] - 1) * 100, 1)}% | {parte[0]} | {parte[1]} |")
    L.append("")
    if not achou:
        L += ["Sem dados suficientes de nota padronizada e aprovação.", ""]
L += ["Leitura: percentuais acima de 100% ou negativos aparecem quando um dos componentes anda no sentido contrário ao outro (por exemplo, aprendizagem sobe e aprovação cai). Quando a variação total do Ideb é pequena (menos de 3%), a divisão em partes não é informativa e só se mostram as variações da nota e da aprovação; nesse caso, nota e aprovação em sentidos opostos significam que um compensou o outro. Aprovação alta e estável deixa a variação quase toda por conta da nota; aprovação em queda com nota em alta indica ganho de aprendizagem acompanhado de mais reprovação ou abandono.", ""]

# ======================= 4. equidade
L += ["## 4. Equidade", ""]
decl = {}
for c, s in S.items():
    tot_c = s["matriculas_branca"] + s["matriculas_preta"] + s["matriculas_parda"] + s["matriculas_amarela"] + s["matriculas_indigena"]
    ncd = s["matriculas_cor_nao_declarada"]
    s["pp"] = (s["matriculas_preta"] + s["matriculas_parda"]) / tot_c if tot_c >= 20 else None
    s["ncd"] = ncd / (tot_c + ncd) if (tot_c + ncd) else None
tot_mat = sum(s["matriculas_total"] for s in S.values())
ncd_med = sum(s["matriculas_cor_nao_declarada"] for s in S.values()) / tot_mat if tot_mat else None
L += [f"Contexto: {NOMEMUN}, {rede_txt}. Perfil das escolas pelo Censo Escolar 2025: {mil(tot_mat)} matrículas em {len(S)} escolas. Em {pc(ncd_med)} das matrículas a cor/raça é não declarada; **onde esse percentual é alto, o perfil racial da escola é pouco confiável**.", ""]
for et, rot in ETAPAS.items():
    es = [c for c in S if et in ID[c] and ID[c][et].get(2025) and ID[c][et][2025]["ideb"] is not None]
    L += [f"### {rot.capitalize()}", ""]
    if len(es) < 12:
        L += [f"Só {len(es)} escolas com Ideb em 2025; análise por quartil não feita.", ""]
        continue
    ide = {c: ID[c][et][2025]["ideb"] for c in es}
    L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}, 2025, {len(es)} escolas com Ideb.", ""]
    for chave, nome_, filtro in (("pp", "proporção de alunos pretos e pardos entre os que declaram cor/raça", lambda c: S[c]["pp"] is not None and S[c]["ncd"] is not None and S[c]["ncd"] <= 0.5), ("inse", "INSE médio da escola", lambda c: INSE.get(c) is not None)):
        base = [c for c in es if filtro(c)]
        if len(base) < 12:
            L.append(f"- {nome_.capitalize()}: dado insuficiente ({len(base)} escolas).")
            continue
        v = {c: (S[c]["pp"] if chave == "pp" else INSE[c]) for c in base}
        o = sorted(base, key=lambda c: v[c]); k = len(o) / 4
        gr = [o[int(round(i * k)):int(round((i + 1) * k))] for i in range(4)]
        rho = spearman([v[c] for c in base], [ide[c] for c in base])
        txt = " | ".join(f"{('menor' if i == 0 else 'maior' if i == 3 else 'meio')} quarto: Ideb {n2(mean([ide[c] for c in g]))}" for i, g in enumerate(gr) if i in (0, 3))
        L.append(f"- Por {nome_} ({len(base)} escolas): {txt}; diferença {sg(mean([ide[c] for c in gr[3]]) - mean([ide[c] for c in gr[0]]), 2)} ponto(s); correlação de postos {n2(rho)}.".replace("-", "−"))
    q1 = sorted(es, key=lambda c: ide[c])[:max(1, len(es) // 4)]
    campo = {"ANOS_INICIAIS": "matriculas_anos_iniciais", "ANOS_FINAIS": "matriculas_anos_finais", "ENSINO_MEDIO": "matriculas_ensino_medio"}[et]
    tot_et = sum(S[c][campo] for c in S)
    q1m = sum(S[c][campo] for c in q1)
    L.append(f"- **Quantos alunos estudam nas escolas do quarto mais baixo do Ideb:** {mil(q1m)} matrículas de {rot} em {len(q1)} escolas, {pc(q1m / tot_et) if tot_et else '—'} das {mil(tot_et)} matrículas de {rot} da rede (inclui escolas sem Ideb no total).")
    for rural in (False, True):
        g = [c for c in es if S[c]["rural"] == rural]
        if len(g) >= 3:
            L.append(f"- {'Escolas rurais' if rural else 'Escolas urbanas'}: {len(g)} escolas, Ideb médio {n2(mean([ide[c] for c in g]))}.")
    L.append("")
esp = [c for c in S if S[c]["matriculas_educacao_especial"] > 0]
sem = [c for c in esp if S[c]["acess"] == 0]
L += [f"### Educação especial e acessibilidade", "", f"Contexto: {NOMEMUN}, {rede_txt}, Censo 2025. {mil(sum(S[c]['matriculas_educacao_especial'] for c in S))} matrículas de educação especial em {len(esp)} escolas ({pc(len(esp) / len(S))} das escolas). Em {len(sem)} dessas escolas (com {mil(sum(S[c]['matriculas_educacao_especial'] for c in sem))} matrículas de educação especial) a escola declara **não ter rampa nem banheiro acessível**; isso é dado declarado, e escola térrea pode não precisar de rampa.", ""]
if sem:
    L += ["Maiores números sem rampa nem banheiro acessível: " + "; ".join(f"{S[c]['nome']}{' (' + S[c]['mun'] + ')' if modo != 'mun' else (' (' + S[c]['bairro'] + ')' if S[c]['bairro'] else '')} {mil(S[c]['matriculas_educacao_especial'])}" for c in sorted(sem, key=lambda c: -S[c]["matriculas_educacao_especial"])[:6]) + ".", ""]

# ======================= 5. demanda × oferta
L += ["## 5. Demanda, cobertura e uso das salas", ""]
if modo == "mun":
    CT = defaultdict(dict)
    for r in q(f"select indicador, ano_referencia, valor from observatorio.contexto_municipio where codigo_ibge={IBGE}"):
        CT[r["indicador"]][int(r["ano_referencia"])] = f(r["valor"])
    pop = {k: CT[k].get(2022) for k in ("populacao_faixa_0_a_3_anos", "populacao_faixa_4_a_5_anos", "populacao_faixa_6_a_14_anos", "populacao_faixa_15_a_17_anos")}
    L += [f"Contexto: {NOMEMUN}, todas as redes. População do Censo 2022 e matrículas do Censo Escolar (todas as redes), 2019 e 2025.", "",
          "| Faixa | População 2022 | Matrículas 2019 | Matrículas 2025 | Variação | Matrículas ÷ população 2025 |", "|---|---|---|---|---|---|"]
    def mt(k, a):
        return CT.get(k, {}).get(a)
    linhas = [("Creche (0 a 3 anos; matrículas de crianças dessa idade)", pop["populacao_faixa_0_a_3_anos"], lambda a: mt("matriculas_creche_ate_3_anos", a)),
              ("Pré-escola (4 a 5 anos; matrículas de crianças dessa idade)", pop["populacao_faixa_4_a_5_anos"], lambda a: mt("matriculas_pre_escola_4_a_5_anos", a)),
              ("Fundamental (6 a 14 anos; anos iniciais + finais)", pop["populacao_faixa_6_a_14_anos"], lambda a: (mt("matriculas_anos_iniciais_total", a) or 0) + (mt("matriculas_anos_finais_total", a) or 0) if mt("matriculas_anos_iniciais_total", a) else None),
              ("Ensino médio (15 a 17 anos)", pop["populacao_faixa_15_a_17_anos"], lambda a: mt("matriculas_medio_total", a))]
    cob = {}
    for nm, p_, fn in linhas:
        a19, a25 = fn(2019), fn(2025)
        cob[nm] = (a25 / p_) if p_ and a25 else None
        L.append(f"| {nm} | {mil(p_)} | {mil(a19)} | {mil(a25)} | {pc((a25 / a19 - 1) if a19 and a25 else None, 1)} | {pc(cob[nm], 0)} |")
    L.append("")
    L += ["Criança é contada pela idade (até 3 anos na creche, 4 e 5 anos na pré-escola), a mesma base do indicador de atendimento do Observatório; as matrículas por etapa (creche e pré-escola) incluem alunos de outras idades e dão taxas maiores.", ""]
    cr, pr = pop["populacao_faixa_0_a_3_anos"], pop["populacao_faixa_4_a_5_anos"]
    m_cr, m_pr = mt("matriculas_creche_ate_3_anos", 2025), mt("matriculas_pre_escola_4_a_5_anos", 2025)
    if cr and m_cr is not None:
        L += [f"**Vagas para as metas do PNE 2026–2036.** Para chegar a 60% da população de 0 a 3 anos em creche (meta 1.a, que vale para o país ao final do plano e aqui é só referência; o PNE 2014 pedia 50%, {'já atingido' if 0.5 * cr <= m_cr else 'para isso faltariam cerca de ' + mil(0.5 * cr - m_cr) + ' matrículas'}) faltam cerca de {mil(max(0, 0.6 * cr - m_cr))} matrículas de creche em todas as redes (hoje {mil(m_cr)}, {pc(m_cr / cr)} da população). Para a pré-escola, a meta de universalizar exige cerca de {mil(max(0, pr - m_pr))} matrículas a mais (hoje {mil(m_pr)}, {pc(m_pr / pr)}). A meta de creche também pede atender 100% da demanda manifesta (fila), que não está na base. Essas contas não consideram mudança da população desde 2022 nem a demanda real das famílias.", ""]
    # salas
    ocup = {c: S[c]["matriculas_total"] / S[c]["salas_utilizadas"] for c in S if S[c]["salas_utilizadas"] and 0 < S[c]["salas_utilizadas"] < 40 and S[c]["matriculas_total"] > 0}
    if len(ocup) >= 8:
        v = sorted(ocup.values())
        cheias = [c for c in ocup if ocup[c] >= 40]
        folga = [c for c in ocup if ocup[c] < 15]
        L += [f"**Uso das salas (escolas da rede, Censo 2025).** Alunos por sala utilizada: mediana {n1(statistics.median(v))}; 10% das escolas acima de {n1(v[int(0.9 * (len(v) - 1))])}; {len(cheias)} escolas com 40 alunos por sala ou mais (matrículas ÷ salas, que não distingue turnos) e {len(folga)} com menos de 15 (possível folga ou escola pequena). A razão não considera turnos duplos: uma sala usada em dois turnos aparece com o dobro de alunos.", ""]
        g = defaultdict(list)
        for c in ocup:
            if S[c]["bairro"]:
                g[S[c]["bairro"]].append(c)
        gg = {k: v_ for k, v_ in g.items() if len(v_) >= 3}
        if len(gg) >= 4:
            tab = sorted(((k, sum(S[c]["matriculas_total"] for c in v_) / sum(S[c]["salas_utilizadas"] for c in v_), len(v_), sum(S[c]["matriculas_total"] for c in v_)) for k, v_ in gg.items()), key=lambda x: -x[1])
            L += ["| Bairro | Escolas | Matrículas | Alunos por sala |", "|---|---|---|---|"] + [f"| {k} | {n} | {mil(m)} | {n1(r)} |" for k, r, n, m in tab] + ["", f"Maior ocupação: {tab[0][0]} ({n1(tab[0][1])} alunos por sala); menor: {tab[-1][0]} ({n1(tab[-1][1])}). Bairros com menos de 3 escolas da rede não aparecem. Não há população por bairro nesta base: **não é possível calcular déficit de vagas por bairro**, só ocupação das escolas existentes.", ""]
        else:
            L += ["Sem informação de bairro para comparar ocupação por bairro (menos de 4 bairros com 3 escolas).", ""]
else:
    CT = defaultdict(dict)
    for r in q("select m.nome, c.indicador, c.ano_referencia, c.valor from observatorio.contexto_municipio c join observatorio.municipios m on m.codigo_ibge=c.codigo_ibge where m.uf='AL' and c.indicador in ('matriculas_medio_total','matriculas_medio_estadual','populacao_faixa_15_a_17_anos')"):
        CT[(tit(r["nome"]), r["indicador"])][int(r["ano_referencia"])] = f(r["valor"])
    muns = sorted({k[0] for k in CT})
    tab = []
    for m_ in muns:
        pop = CT[(m_, "populacao_faixa_15_a_17_anos")].get(2022)
        t25, t19 = CT[(m_, "matriculas_medio_total")].get(2025), CT[(m_, "matriculas_medio_total")].get(2019)
        e25 = CT[(m_, "matriculas_medio_estadual")].get(2025)
        if pop and t25 is not None and t19:
            tab.append((m_, pop, t19, t25, t25 / pop, (t25 / t19 - 1), (e25 / t25 if e25 is not None and t25 else None)))
    L += [f"Contexto: Alagoas, ensino médio, {len(tab)} municípios com dados. População de 15 a 17 anos (Censo 2022) contra matrículas de ensino médio de todas as redes (Censo Escolar). A razão pode passar de 100% por alunos fora da faixa etária e matrículas de outros perfis; **não equivale à taxa de atendimento da faixa**.", ""]
    if tab:
        tp, tm = sum(x[1] for x in tab), sum(x[3] for x in tab)
        t19 = sum(x[2] for x in tab)
        L += [f"**Alagoas (soma dos municípios):** {mil(tp)} jovens de 15 a 17 anos; {mil(tm)} matrículas de ensino médio em 2025 ({pc(tm / tp)}); variação desde 2019: {pc(tm / t19 - 1, 1)}.", ""]
        o = sorted(tab, key=lambda x: x[4])
        L += ["**Menor razão entre matrículas do ensino médio e população de 15 a 17 anos** (municípios com menor oferta relativa de ensino médio): " + "; ".join(f"{x[0]} {pc(x[4])} ({mil(x[3])} matrículas, {mil(x[1])} jovens)" for x in o[:8]) + ".", "",
              "**Maior razão:** " + "; ".join(f"{x[0]} {pc(x[4])}" for x in o[::-1][:6]) + ".", "",
              "**Maiores perdas de matrículas de ensino médio desde 2019:** " + "; ".join(f"{x[0]} {pc(x[5], 1)} ({mil(x[2])} → {mil(x[3])})" for x in sorted(tab, key=lambda x: x[5])[:8]) + ".", "",
              "**Municípios em que a rede estadual detém menos de 80% do ensino médio:** " + ("; ".join(f"{x[0]} {pc(x[6])}" for x in sorted([x for x in tab if x[6] is not None and x[6] < 0.8], key=lambda x: x[6])[:10]) or "nenhum") + ". Nesses, a demanda de ensino médio é atendida em parte por outras redes (municipal, federal, privada).", ""]
    ocup = {c: S[c]["matriculas_total"] / S[c]["salas_utilizadas"] for c in S if S[c]["salas_utilizadas"] and 0 < S[c]["salas_utilizadas"] < 60 and S[c]["matriculas_total"] > 0}
    v = sorted(ocup.values())
    if len(v) >= 8:
        cheias = [c for c in ocup if ocup[c] >= 40]
        folga = [c for c in ocup if ocup[c] < 15]
        L += [f"**Uso das salas (escolas estaduais, Censo 2025).** Alunos por sala utilizada: mediana {n1(statistics.median(v))}; {len(cheias)} escolas com 40 ou mais e {len(folga)} com menos de 15. A razão não distingue turnos: no ensino médio com dois ou três turnos (manhã, tarde, noite), 45 a 60 alunos por sala utilizada é esperado, e valores acima de 100 sugerem erro de preenchimento do Censo ou turnos múltiplos, **não superlotação comprovada**. Use a lista como pista para verificar, não como ranking de lotação.", "",
              "Mais cheias: " + "; ".join(f"{S[c]['nome']} ({S[c]['mun']}) {n1(ocup[c])}" for c in sorted(ocup, key=lambda c: -ocup[c])[:6]) + ". Com mais folga: " + "; ".join(f"{S[c]['nome']} ({S[c]['mun']}) {n1(ocup[c])}" for c in sorted(ocup, key=lambda c: ocup[c])[:6] if S[c]['matriculas_total'] >= 30) + ".", ""]
open(OUT, "w").write("\n".join(L) + "\n")
print(OUT, len(S), "escolas")

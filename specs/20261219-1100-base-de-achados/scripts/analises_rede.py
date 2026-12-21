#!/usr/bin/env python3
"""Desvios do INSE, recuperação pós-pandemia e projeção contra referências, por rede.

Uso:
  python3 analises_rede.py mun IBGE "Nome" SAIDA.md
  python3 analises_rede.py estado AL SAIDA.md
Só leitura no banco local edutrilha.
"""
import csv, io, subprocess, sys, statistics, unicodedata
from collections import defaultdict

modo = sys.argv[1]
if modo == "mun":
    IBGE, NOMEMUN, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
    ETAPAS = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais"}
    REDE = "MUNICIPAL"
else:
    IBGE, NOMEMUN, OUT = None, "Alagoas", sys.argv[3]
    ETAPAS = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais", "ENSINO_MEDIO": "ensino médio"}
    REDE = "ESTADUAL"
REF = {"ANOS_INICIAIS": 6.0, "ANOS_FINAIS": 5.5, "ENSINO_MEDIO": 5.2}  # PNE 2014-2024, meta 7 (valores para 2021)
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


def sg(x, d=2):
    return "—" if x is None else (("+" if x >= 0 else "−") + f"{abs(x):.{d}f}".replace(".", ","))


def pc(x, d=0):
    return "—" if x is None else f"{x*100:.{d}f}%".replace(".", ",")


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def semacento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


_ROM = __import__("re").compile(r"(?<![\wÀ-ÿ])(ii|iii|iv|vi|vii|viii|ix|xi|xii)(?![\wÀ-ÿ])", __import__("re").I)


def tit(s):
    small = {"de", "da", "do", "das", "dos", "e"}
    return _ROM.sub(lambda m: m.group(1).upper(), " ".join(w.lower() if w.lower() in small and i else w.capitalize() for i, w in enumerate(s.split())))


def ols(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return None
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    a = my - b * mx
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return a, b, (1 - ss_res / ss_tot if ss_tot else 0), (ss_res / (n - 2)) ** 0.5 if n > 2 else None


if modo == "mun":
    chk = q(f"select nome from observatorio.municipios where codigo_ibge={IBGE}")
    assert chk and semacento(chk[0]["nome"]).lower() == semacento(NOMEMUN).lower(), f"código {IBGE} não é {NOMEMUN}"
    where = f"m.codigo_ibge={IBGE} and i.rede ilike 'municipal'"
else:
    where = "m.uf='AL' and i.rede ilike 'estadual'"
rows = q(f"select i.codigo_inep, i.nome, m.nome as municipio, c.matriculas_total from observatorio.instituicoes i join observatorio.municipios m on m.id=i.municipio_id join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025 where {where}")
S = {r["codigo_inep"]: {"nome": tit(r["nome"]), "mun": tit(r["municipio"]), "matr": f(r["matriculas_total"]) or 0} for r in rows}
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

# referência nacional para o INSE: todas as escolas municipais e estaduais do Brasil com Ideb 2025 e INSE
REFAL = defaultdict(list)
REFUF = defaultdict(list)
for r in q("""select d.etapa, d.ideb, e.inse_media, e.uf from observatorio.ideb_da_instituicao d
 join observatorio.comparacao_escola e on e.codigo_inep=d.codigo_inep and e.edicao=2025
 where d.edicao=2025 and d.ideb is not null and e.inse_media is not null and e.rede in ('MUNICIPAL','ESTADUAL')"""):
    REFAL[r["etapa"]].append((float(r["inse_media"]), float(r["ideb"])))
    if r["uf"] == "AL":
        REFUF[r["etapa"]].append((float(r["inse_media"]), float(r["ideb"])))


def corr(pairs):
    xs, ys = [x for x, _ in pairs], [y for _, y in pairs]
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = (sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)) ** 0.5
    return num / den if den else None


rede_txt = "rede municipal" if modo == "mun" else "rede estadual"
L = [f"# {NOMEMUN} ({'AL, IBGE ' + IBGE if IBGE else 'estado'}): {rede_txt}, desvios do INSE, recuperação pós-pandemia e projeção", "",
     f"Uso: três análises para gestão e pesquisa sobre a {rede_txt} de {NOMEMUN}: (1) quais escolas têm Ideb acima ou abaixo do esperado para o seu nível socioeconômico; (2) quais escolas recuperaram o Ideb de 2019 antes da pandemia; (3) para onde apontam as tendências em relação a valores de referência. Contexto: {NOMEMUN}, {rede_txt}, Ideb e Saeb (Inep), INSE e Censo Escolar.", "",
     "## Como ler", "",
     "- **Ideb esperado:** reta ajustada (mínimos quadrados) entre o INSE médio da escola e o Ideb 2025, usando como referência **todas as escolas municipais e estaduais do Brasil** com os dois dados na mesma etapa (padrão nacional: escolas de mesmo INSE no país). **Em Alagoas o Ideb 2025 quase não acompanha o INSE** (veja a correlação em cada etapa), diferente do padrão nacional; por isso o desvio mede a distância para o que se vê no Brasil, e não para o padrão de Alagoas. \"Desvio\" é Ideb observado menos esperado. É descrição do padrão estadual, **não prova de que a escola é boa ou ruim**: INSE mede só parte do contexto, e escolas pequenas oscilam muito.",
     "- **Pós-pandemia:** compara Ideb 2025 com 2019. A edição 2021 tem muitos casos sem divulgação; por isso a base de comparação usa só escolas com resultado nas duas edições (painel balanceado) e informa quantas são.",
     "- **Projeção:** extrapolação linear de ritmos passados, **não previsão**. Serve para dimensionar o esforço (quanto falta e em que ritmo), não para prometer resultado. As referências de Ideb (6,0 anos iniciais, 5,5 anos finais, 5,2 ensino médio) são as médias nacionais da meta 7 do PNE 2014–2024 para 2021 (conferidas no texto da lei); o banco não traz metas de Ideb para 2023 e 2025, e **o PNE 2026–2036 não usa o Ideb como meta**: fixa percentuais de alunos nos níveis básico e adequado do Saeb (por exemplo, anos iniciais: 70% no adequado até o 5º ano do plano e 90% ao final), dado que não está nesta base. As demais referências usam o PNE 2026–2036 quando há meta comparável (creche, pré-escola, tempo integral, alfabetização).", ""]

# ======================= 1. desvios do INSE
L += ["## 1. Escolas acima e abaixo do esperado para o INSE (padrão nacional)", ""]
for et, rot in ETAPAS.items():
    ref = REFAL.get(et, [])
    L += [f"### {rot.capitalize()}", ""]
    if len(ref) < 20:
        L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}. Referência estadual insuficiente ({len(ref)} escolas com INSE e Ideb).", ""]
        continue
    a, b, r2, se = ols([x for x, _ in ref], [y for _, y in ref])
    es = [(c, ID[c][et][2025]["ideb"], INSE.get(c)) for c in S if et in ID[c] and 2025 in ID[c][et] and ID[c][et][2025]["ideb"] is not None and INSE.get(c) is not None]
    L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}, 2025. Referência: {len(ref)} escolas municipais e estaduais do Brasil. No Brasil, cada ponto a mais de INSE médio vem com {sg(b)} no Ideb e o INSE explica {r2*100:.0f}% da variação do Ideb entre escolas; o desvio-padrão do resíduo é {n2(se)}. **Em Alagoas ({len(REFUF[et])} escolas) a correlação entre INSE e Ideb 2025 é {n2(corr(REFUF[et]))}**, contra {n2(corr(ref))} no Brasil: o resultado das escolas alagoanas está pouco ligado ao nível socioeconômico medido pelo INSE. Isso pode refletir ganhos de aprendizagem independentes do contexto, mas também mudanças de fluxo ou de aplicação do Saeb; os dados não distinguem. Escolas da rede analisadas: {len(es)} de {sum(1 for c in S if et in ID[c] and 2025 in ID[c][et] and ID[c][et][2025]['ideb'] is not None)} com Ideb (as demais não têm INSE publicado).", ""]
    if len(es) < 5:
        continue
    res = []
    for c, ideb, inse in es:
        esp = a + b * inse
        res.append((c, ideb, inse, esp, ideb - esp))
    md = mean([x[4] for x in res])
    acima = sum(1 for x in res if x[4] >= se)
    abaixo = sum(1 for x in res if x[4] <= -se)
    L += [f"**Rede como um todo:** desvio médio {sg(md)} ponto(s) (positivo = rede acima do que se vê no Brasil para escolas de mesmo INSE). {acima} escolas ficam pelo menos 1 desvio-padrão acima do esperado; {abaixo} ficam pelo menos 1 abaixo; {len(res) - acima - abaixo} ficam dentro da faixa esperada.", ""]
    res.sort(key=lambda x: -x[4])
    mil = lambda v: f"{int(v):,}".replace(",", ".")
    lin = lambda x: f"| {S[x[0]]['nome']} | {S[x[0]]['mun'] if modo != 'mun' else (S[x[0]]['bairro'] or '—')} | {n1(x[1])} | {n1(x[3])} | {sg(x[4])} | {n2(x[2])} | {mil(S[x[0]]['matr'])} |"
    cab = ["| Escola | " + ("Município" if modo != "mun" else "Bairro") + " | Ideb 2025 | Esperado | Desvio | INSE médio | Matrículas |", "|---|---|---|---|---|---|---|"]
    k = min(8, len(res) // 2)
    L += [f"**Acima do esperado ({rot}).** Contexto: {NOMEMUN}, {rede_txt}.", ""] + cab + [lin(x) for x in res[:k]] + ["", f"**Abaixo do esperado ({rot}).** Contexto: {NOMEMUN}, {rede_txt}.", ""] + cab + [lin(x) for x in res[::-1][:k]] + [""]
    peq = [x for x in res[:k] + res[-k:] if S[x[0]]["matr"] < 150]
    if peq:
        L += [f"Atenção: {len(peq)} dessas escolas têm menos de 150 matrículas; o Ideb de escola pequena oscila muito de uma edição para outra e o desvio pode ser acaso.", ""]
    g = defaultdict(list)
    for x in res:
        key = S[x[0]]["mun"] if modo != "mun" else S[x[0]]["bairro"]
        if key:
            g[key].append(x[4])
    gg = {k_: v for k_, v in g.items() if len(v) >= 3}
    if len(gg) >= 3:
        o = sorted(gg.items(), key=lambda kv: -mean(kv[1]))
        rot2 = "município" if modo != "mun" else "bairro"
        kk = min(5, len(o) // 2)
        L += [f"**Desvio médio por {rot2} ({rot}; grupos com 3 ou mais escolas).** Acima do esperado: " + "; ".join(f"{k_} {sg(mean(v))} ({len(v)} escolas)" for k_, v in o[:kk]) + ". Abaixo do esperado: " + "; ".join(f"{k_} {sg(mean(v))} ({len(v)} escolas)" for k_, v in o[::-1][:kk]) + ".", ""]

# ======================= 2. pós-pandemia
L += ["## 2. Recuperação em relação a 2019 (antes da pandemia)", ""]
fonte_rede = "ideb_do_municipio" if modo == "mun" else "ideb_do_territorio"
SER = defaultdict(dict)
if modo == "mun":
    qs = f"select 'R' as g, etapa, edicao, ideb from observatorio.ideb_do_municipio where codigo_ibge={IBGE} and rede='MUNICIPAL' union all select 'AL', etapa, edicao, ideb from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede='PUBLICA' union all select 'BR', etapa, edicao, ideb from observatorio.ideb_do_territorio where nivel='BRASIL' and rede='PUBLICA'"
    glab = {"R": f"{NOMEMUN}, rede municipal", "AL": "Alagoas, rede pública", "BR": "Brasil, rede pública"}
else:
    qs = "select 'R' as g, etapa, edicao, ideb from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede='ESTADUAL' union all select 'PR', etapa, edicao, ideb from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede='PRIVADA' union all select 'BR', etapa, edicao, ideb from observatorio.ideb_do_territorio where nivel='BRASIL' and rede='ESTADUAL'"
    glab = {"R": "Alagoas, rede estadual", "PR": "Alagoas, rede privada", "BR": "Brasil, rede estadual"}
for r in q(qs):
    SER[(r["g"], r["etapa"])][int(r["edicao"])] = f(r["ideb"])
for et, rot in ETAPAS.items():
    L += [f"### {rot.capitalize()}", "", f"Contexto: {NOMEMUN}, {rede_txt}, {rot}. Ideb oficial da rede (todas as escolas) em cada edição, e comparação com outros grupos.", "", "| Grupo | " + " | ".join(str(e) for e in ED) + " | 2025 − 2019 |", "|---|" + "---|" * (len(ED) + 1)]
    for g, nm in glab.items():
        s = SER.get((g, et), {})
        if not s:
            continue
        d = (s.get(2025) - s.get(2019)) if s.get(2025) is not None and s.get(2019) is not None else None
        L.append(f"| {nm} | " + " | ".join(n1(s.get(e)) for e in ED) + f" | {sg(d, 1)} |")
    L.append("")
    pan = [c for c in S if et in ID[c] and all(ID[c][et].get(e) and ID[c][et][e]["ideb"] is not None for e in (2019, 2025))]
    tot = [c for c in S if et in ID[c] and ID[c][et].get(2025) and ID[c][et][2025]["ideb"] is not None]
    if len(pan) < 5:
        L += [f"Painel balanceado insuficiente: só {len(pan)} escolas com Ideb em 2019 e 2025 ({len(tot)} com Ideb em 2025). A comparação por escola não foi feita.", ""]
        continue
    dd = {c: ID[c][et][2025]["ideb"] - ID[c][et][2019]["ideb"] for c in pan}
    ac = [c for c in pan if dd[c] >= 0.3]
    ig = [c for c in pan if -0.3 < dd[c] < 0.3]
    ab = [c for c in pan if dd[c] <= -0.3]
    m19 = mean([ID[c][et][2019]["ideb"] for c in pan]); m25 = mean([ID[c][et][2025]["ideb"] for c in pan])
    def dm(k):
        v = [ID[c][et][2025][k] - ID[c][et][2019][k] for c in pan if ID[c][et][2025][k] is not None and ID[c][et][2019][k] is not None]
        return mean(v)
    if (m25 - m19) >= 2 or abs(dm("proficiencia_mt") or 0) > 40:
        L += ["**Atenção: variação incompatível com mudança real em seis anos** (Ideb médio com salto de mais de 2 pontos ou Saeb com mais de 40 pontos). Trate como **possível ruptura de série** (mudança de regra de divulgação, de participação ou de aplicação do Saeb) até confirmação com o Inep ou a Secretaria; não use como evidência de melhora.", ""]
    ed21 = [c for c in pan if ID[c][et].get(2021) and ID[c][et][2021]["ideb"] is not None]
    quedas21 = [c for c in ed21 if ID[c][et][2021]["ideb"] - ID[c][et][2019]["ideb"] <= -0.3]
    L += [f"**Painel de {len(pan)} escolas com Ideb em 2019 e em 2025** (de {len(tot)} com Ideb em 2025). Ideb médio {n2(m19)} em 2019 e {n2(m25)} em 2025 ({sg(m25 - m19)}). Aprovação média {sg((dm('rendimento') or 0) * 100, 1)} ponto(s) percentual(is); Saeb Matemática {sg(dm('proficiencia_mt'), 1)}; Saeb Português {sg(dm('proficiencia_lp'), 1)} pontos.", "",
          f"- **Acima de 2019 (+0,3 ou mais):** {len(ac)} escolas ({pc(len(ac)/len(pan))}).", f"- **No nível de 2019 (entre −0,3 e +0,3):** {len(ig)} escolas ({pc(len(ig)/len(pan))}).", f"- **Ainda abaixo de 2019 (−0,3 ou menos):** {len(ab)} escolas ({pc(len(ab)/len(pan))}).",
          f"- Das {len(ed21)} escolas do painel com Ideb divulgado em 2021, {len(quedas21)} tinham caído 0,3 ou mais entre 2019 e 2021; dessas, {sum(1 for c in quedas21 if dd[c] > -0.3)} já estavam de volta ao nível de 2019 em 2025." if ed21 else "- A edição 2021 tem poucas escolas com Ideb divulgado; não se avalia a queda inicial por escola.", ""]
    o = sorted(pan, key=lambda c: -dd[c])
    k = min(6, len(o) // 3)
    lin = lambda c: f"| {S[c]['nome']} | {S[c]['mun'] if modo != 'mun' else (S[c]['bairro'] or '—')} | {n1(ID[c][et][2019]['ideb'])} | {n1(ID[c][et].get(2021, {}).get('ideb')) if ID[c][et].get(2021) else '—'} | {n1(ID[c][et].get(2023, {}).get('ideb')) if ID[c][et].get(2023) else '—'} | {n1(ID[c][et][2025]['ideb'])} | {sg(dd[c], 1)} |"
    cab = ["| Escola | " + ("Município" if modo != "mun" else "Bairro") + " | 2019 | 2021 | 2023 | 2025 | 2025 − 2019 |", "|---|---|---|---|---|---|---|"]
    L += [f"**Maiores avanços sobre 2019 ({rot}).** Contexto: {NOMEMUN}, {rede_txt}.", ""] + cab + [lin(c) for c in o[:k]] + ["", f"**Maiores perdas sobre 2019 ({rot}).** Contexto: {NOMEMUN}, {rede_txt}.", ""] + cab + [lin(c) for c in o[::-1][:k]] + ["", f"Escolas fora do painel (sem Ideb em 2019 ou em 2025) não entram nestas contagens. Variações de 0,3 ou menos podem ser ruído, sobretudo em escola pequena.", ""]

# ======================= 3. projeção
L += ["## 3. Para onde apontam as tendências", ""]
L += [f"Contexto: {NOMEMUN}, {rede_txt}. Extrapolação linear de ritmos passados contra valores de referência. **Não é previsão**: ignora mudanças de política, de metodologia e tetos naturais.", ""]
L += ["### Ideb da rede", "", f"Contexto: {NOMEMUN}, {rede_txt}. Ritmo por edição (a cada dois anos): pré-pandemia 2013→2019 e recente 2019→2025. Projeção para a edição 2035, última dentro do horizonte 2026–2036.", "",
      "| Etapa | Ideb 2025 | Referência (PNE 2014) | Falta | Ritmo 2013→2019 | Ritmo 2019→2025 | Ritmo necessário até 2035 | Projeção 2035 no ritmo recente | Projeção 2035 no ritmo pré-pandemia |", "|---|---|---|---|---|---|---|---|---|"]
for et, rot in ETAPAS.items():
    s = SER.get(("R", et), {})
    if s.get(2025) is None:
        continue
    r19 = (s[2019] - s[2013]) / 3 if s.get(2019) is not None and s.get(2013) is not None else None
    r25 = (s[2025] - s[2019]) / 3 if s.get(2019) is not None else None
    falta = REF[et] - s[2025]
    nec = falta / 5 if falta > 0 else 0
    p = lambda r: n1(min(10, s[2025] + 5 * r)) if r is not None else "—"
    L.append(f"| {rot.capitalize()} | {n1(s[2025])} | {n1(REF[et])} | {sg(falta, 1) if falta > 0 else 'já acima'} | {sg(r19)} | {sg(r25)} | {sg(nec) if falta > 0 else '—'} | {p(r25)} | {p(r19)} |")
for et, rot in ETAPAS.items():
    s_ = SER.get(("R", et), {})
    if s_.get(2025) is not None and s_.get(2023) is not None and abs(s_[2025] - s_[2023]) >= 1.5:
        L += ["", f"**Atenção ({rot}):** o Ideb da rede mudou {sg(s_[2025] - s_[2023], 1)} entre 2023 e 2025. Variação dessa magnitude em uma edição sugere ruptura de série; o ritmo recente e as projeções dessa etapa **não são confiáveis** até a causa ser confirmada."]
L += ["", "Leitura: compare o ritmo necessário com o ritmo recente e com o pré-pandemia. Se o necessário é maior que os dois, atingir a referência até 2035 exigiria um ritmo sem precedente na própria rede. Ideb de etapa com poucas escolas (ou rede pequena) tem série ruidosa.", ""]

# indicadores anuais
if modo == "mun":
    IND = [("atendimento_creche_matriculas_percentual", "Atendimento de creche (matrículas ÷ população, todas as redes)", 60.0, "PNE 2026–2036, meta 1.a: pelo menos 60% das crianças de até 3 anos no país ao final do plano, aqui só como referência (o PNE 2014 pedia 50%); a meta também exige atender 100% da demanda manifesta, que não está na base"),
           ("atendimento_pre_escola_matriculas_percentual", "Atendimento de pré-escola (matrículas ÷ população, todas as redes)", 100.0, "PNE 2026–2036, meta 1.c: universalizar a pré-escola (4 a 5 anos) até o 2º ano do plano"),
           ("alfabetizacao_alunos_percentual", "Alfabetização no 2º ano (rede pública do município)", None, "meta anual do Inep (Compromisso Criança Alfabetizada), até 2030"),
           ("distorcao_idade_serie_anos_iniciais_municipal_percentual", "Distorção idade-série, anos iniciais (rede municipal)", None, "sem referência fixa: tendência"),
           ("distorcao_idade_serie_anos_finais_municipal_percentual", "Distorção idade-série, anos finais (rede municipal)", None, "sem referência fixa: tendência"),
           ("matriculas_tempo_integral_anos_iniciais_municipal_percentual", "Tempo integral, anos iniciais (rede municipal)", 50.0, "PNE 2026–2036, meta 6.a: 35% dos alunos até o 5º ano do plano e 50% ao final, em jornada de pelo menos 7 horas por dia ou 35 por semana; referência aproximada, porque o Censo mede tempo integral de forma mais frouxa e a meta cobre toda a educação básica"),
           ("matriculas_tempo_integral_anos_finais_municipal_percentual", "Tempo integral, anos finais (rede municipal)", 50.0, "PNE 2026–2036, meta 6.a (50% dos alunos ao final; referência aproximada, ver nota anterior)")]
    qi = f"select indicador, ano_referencia, valor from observatorio.contexto_municipio where codigo_ibge={IBGE}"
else:
    IND = [("alfabetizacao_alunos_percentual", "Alfabetização no 2º ano (rede pública de Alagoas)", None, "meta anual do Inep, até 2030"),
           ("distorcao_idade_serie_medio_estadual_percentual", "Distorção idade-série, ensino médio (rede estadual)", None, "sem referência fixa: tendência"),
           ("distorcao_idade_serie_anos_finais_estadual_percentual", "Distorção idade-série, anos finais (rede estadual)", None, "sem referência fixa: tendência"),
           ("formacao_adequada_medio_estadual_percentual", "Docentes do ensino médio com formação adequada (rede estadual)", None, "sem referência fixa: tendência")]
    qi = "select indicador, ano_referencia, valor from observatorio.contexto_uf where local='AL'"
CT = defaultdict(dict)
for r in q(qi):
    CT[r["indicador"]][int(r["ano_referencia"])] = f(r["valor"])
if modo != "mun":
    me, mi = CT.get("matriculas_medio_estadual", {}), CT.get("matriculas_tempo_integral_medio_estadual", {})
    CT["__integral_em"] = {a: mi[a] / me[a] * 100 for a in me if a in mi and me[a]}
    IND.append(("__integral_em", "Ensino médio estadual em tempo integral (% das matrículas, cálculo próprio)", None, "sem referência fixa: tendência"))
    pe = CT.get("matriculas_profissional_estadual", {})
    CT["__prof"] = dict(pe)
L += ["### Outros indicadores", "", f"Contexto: {NOMEMUN}, {rede_txt}. Ritmo = inclinação da reta nos últimos até 5 anos disponíveis (mínimo 3). Projeção em 2030 e 2036 limitada a 0–100%.", "",
      "| Indicador | Último valor | Referência | Ritmo anual (últimos anos) | Projeção 2030 | Projeção 2036 | Ritmo necessário até 2036 |", "|---|---|---|---|---|---|---|"]
notas = []
for k, nome, ref_, nref in IND:
    s = {a: v for a, v in CT.get(k, {}).items() if v is not None}
    if len(s) < 3:
        L.append(f"| {nome} | dados insuficientes | | | | | |")
        continue
    anos = sorted(s)[-5:]
    fit = ols(anos, [s[a] for a in anos])
    if not fit:
        continue
    a_, b_, _, _ = fit
    ult = anos[-1]
    cl = lambda v: max(0.0, min(100.0, v))
    proj = lambda yr: cl(a_ + b_ * yr)
    if k == "alfabetizacao_alunos_percentual":
        mt = CT.get("alfabetizacao_meta_percentual", {})
        ay = max(mt) if mt else None
        refv = mt.get(ay) if ay else None
        refs = f"{n1(refv)}% em {ay}" if refv else "—"
        nec = (refv - s[ult]) / (ay - ult) if refv and ay and ay > ult else None
        refs_txt = refs
    elif ref_ is not None:
        refs_txt = f"{n1(ref_)}%"
        nec = (ref_ - s[ult]) / (2036 - ult)
    else:
        refs_txt = "—"
        nec = None
    L.append(f"| {nome} | {n1(s[ult])}% ({ult}) | {refs_txt} | {sg(b_, 1)} p.p./ano | {n1(proj(2030))}% | {n1(proj(2036))}% | {sg(nec, 1) + ' p.p./ano' if nec is not None else '—'} |")
    notas.append(f"- {nome}: {nref}.")
L += ["", "Referências:"] + notas + ["", "Cuidados: séries curtas (2019–2025) incluem o efeito da pandemia e mudanças de registro do Censo; o atendimento de creche e pré-escola usa a população do Censo 2022 como denominador fixo e pode passar de 100%; indicadores que já caíram ou subiram em um ano isolado dão inclinação instável. Use estas projeções para discutir o esforço, não como meta.", ""]
open(OUT, "w").write("\n".join(L) + "\n")
print(OUT, len(S), "escolas")

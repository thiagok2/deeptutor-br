#!/usr/bin/env python3
"""Sumarização e agregações por rede: médias, quartis, correlações, bairros (e setores).

Uso:
  python3 agregados_rede.py mun IBGE "Nome" SAIDA.md [SAIDA.csv] [--setores setores.csv]
  python3 agregados_rede.py estado AL SAIDA.md [SAIDA.csv] [--setores setores.csv]

setores.csv: colunas codigo_inep,setor. Quando existir, a seção "Por setor" é gerada com a
mesma análise dos bairros (sem mudar mais nada). Só leitura no banco local edutrilha.
"""
import csv, io, subprocess, sys, statistics, unicodedata
from collections import defaultdict

args = sys.argv[1:]
setores_path = None
if "--setores" in args:
    i = args.index("--setores"); setores_path = args[i + 1]; del args[i:i + 2]
modo = args[0]
if modo == "mun":
    IBGE, NOMEMUN, OUT = args[1], args[2], args[3]
    CSV = args[4] if len(args) > 4 else None
    ETAPAS = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais"}
else:
    IBGE, NOMEMUN, OUT = None, "Alagoas", args[2]
    CSV = args[3] if len(args) > 3 else None
    ETAPAS = {"ANOS_INICIAIS": "anos iniciais", "ANOS_FINAIS": "anos finais", "ENSINO_MEDIO": "ensino médio"}


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))


def f(x):
    return None if x in (None, "") else float(x)


def n1(x):
    return "—" if x is None else f"{x:.1f}".replace(".", ",").replace("-", "−")


def n2(x):
    return "—" if x is None else f"{x:.2f}".replace(".", ",").replace("-", "−")


def pc(x):
    return "—" if x is None else f"{x*100:.0f}%"


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def med(v):
    v = [x for x in v if x is not None]
    return statistics.median(v) if v else None


def sd(v):
    v = [x for x in v if x is not None]
    return statistics.pstdev(v) if len(v) > 1 else None


_ROM = __import__("re").compile(r"(?<![\wÀ-ÿ])(ii|iii|iv|vi|vii|viii|ix|xi|xii)(?![\wÀ-ÿ])", __import__("re").I)


def tit(s):
    small = {"de", "da", "do", "das", "dos", "e"}
    return _ROM.sub(lambda m: m.group(1).upper(), " ".join(w.lower() if w.lower() in small and i else w.capitalize() for i, w in enumerate(s.split())))


def semacento(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


if modo == "mun":
    mun_sql, rede_txt = f"m.codigo_ibge={IBGE} and i.rede ilike 'municipal'", "rede municipal"
    check = q(f"select nome from observatorio.municipios where codigo_ibge={IBGE}")
    assert check and semacento(check[0]["nome"]).lower() == semacento(NOMEMUN).lower(), f"código {IBGE} não é {NOMEMUN}"
else:
    mun_sql, rede_txt = "m.uf='AL' and i.rede ilike 'estadual'", "rede estadual"

rows = q(f"""select i.codigo_inep, i.nome, i.localizacao, m.nome as municipio, c.matriculas_total, c.turmas_total,
 c.matriculas_educacao_especial, c.tem_rampa, c.tem_banheiro_acessivel, c.matriculas_integral_anos_iniciais,
 c.matriculas_integral_anos_finais, c.matriculas_integral_ensino_medio, c.matriculas_integral_creche, c.matriculas_integral_pre_escola
 from observatorio.instituicoes i join observatorio.municipios m on m.id=i.municipio_id
 join observatorio.censo_da_instituicao c on c.codigo_inep=i.codigo_inep and c.edicao=2025
 where {mun_sql}""")
S = {}
for r in rows:
    mt = f(r["matriculas_total"]) or 0
    integ = sum(f(r[k]) or 0 for k in r if k.startswith("matriculas_integral"))
    S[r["codigo_inep"]] = {
        "cod": r["codigo_inep"], "nome": tit(r["nome"]), "mun": tit(r["municipio"]), "rural": not r["localizacao"].upper().startswith("URB"),
        "matr": mt, "apt": mt / float(r["turmas_total"]) if f(r["turmas_total"]) and mt else None,
        "integral": integ / mt if mt else None, "esp": f(r["matriculas_educacao_especial"]) or 0,
        "acess": (r["tem_rampa"] == "t") + (r["tem_banheiro_acessivel"] == "t"),
    }
cods = ",".join(f"'{c}'" for c in S)
bairros = {}
for r in q("select co_entidade, no_bairro from staging.tb_unidade_ensino_censo_inep where nu_ano_censo=2025 and no_bairro is not null"):
    c = r["co_entidade"].zfill(8)
    if c in S:
        bairros[c] = tit(semacento(r["no_bairro"]))
for c, s in S.items():
    s["bairro"] = bairros.get(c)
    s["et"] = {}
id_ = defaultdict(dict)
for r in q(f"select codigo_inep, etapa, edicao, ideb, rendimento, proficiencia_mt, proficiencia_lp from observatorio.ideb_da_instituicao where codigo_inep in ({cods}) and edicao in (2023,2025)"):
    id_[(r["codigo_inep"], r["etapa"])][int(r["edicao"])] = r
cp = {}
for r in q(f"select codigo, etapa, indicador, valor, inse_nivel, posicao_uf, posicao_br_inse, meta, atingiu_meta from observatorio.comparacao_posicao where nivel='ESCOLA' and edicao=2025 and codigo in ({cods})"):
    cp[(r["codigo"], r["etapa"], r["indicador"])] = r
infra = {}
for r in q(f"select codigo, valor from observatorio.comparacao_posicao where nivel='ESCOLA' and edicao=2025 and indicador='infraestrutura' and codigo in ({cods})"):
    infra[r["codigo"]] = f(r["valor"])
for c, s in S.items():
    s["infra"] = infra.get(c)
    for et in ETAPAS:
        e25 = id_.get((c, et), {}).get(2025)
        e23 = id_.get((c, et), {}).get(2023)
        x = cp.get((c, et, "ideb"))
        if e25 and f(e25["ideb"]) is not None:
            d = {"ideb": f(e25["ideb"]), "apr": f(e25["rendimento"]), "mt": f(e25["proficiencia_mt"]), "lp": f(e25["proficiencia_lp"]),
                 "delta": (f(e25["ideb"]) - f(e23["ideb"])) if e23 and f(e23["ideb"]) is not None else None,
                 "inse": int(x["inse_nivel"]) if x and x["inse_nivel"] else None,
                 "meta": f(x["meta"]) if x else None, "ating": (x["atingiu_meta"] == "t") if x and x["atingiu_meta"] else None,
                 "uf": x["posicao_uf"] if x else None, "brinse": x["posicao_br_inse"] if x else None}
            s["et"][et] = d

if setores_path:
    for r in csv.DictReader(open(setores_path)):
        c = r["codigo_inep"].zfill(8)
        if c in S:
            S[c]["setor"] = r["setor"]

# ---------------------------------------------------------------- análise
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
    p = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if len(p) < 8:
        return None, len(p)
    ra, rb = ranks([x for x, _ in p]), ranks([y for _, y in p])
    ma, mb = mean(ra), mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return (num / den if den else None), len(p)


def forca(r):
    a = abs(r)
    return "praticamente nula" if a < 0.1 else "fraca" if a < 0.3 else "moderada" if a < 0.5 else "forte"


L = [f"# {NOMEMUN} ({'AL, IBGE ' + IBGE if IBGE else 'estado'}): {rede_txt}, sumarização e agregações", "",
     f"Uso: visão agregada da {rede_txt} de {NOMEMUN} ({len(S)} escolas com Censo 2025): médias e medianas por etapa, grupos por quartil do Ideb, correlações simples, diferenças e semelhanças por bairro e território. Contexto: {NOMEMUN}, {rede_txt}, Ideb 2025 (Inep) e Censo Escolar 2025.", "",
     "## Como ler", "",
     "- **Quartis:** as escolas com Ideb em 2025 são ordenadas e divididas em quatro grupos de tamanho igual (Q4 = quarto mais alto; Q1 = quarto mais baixo). São grupos **dentro da própria rede**, não comparação com o Brasil.",
     "- **Médias simples por escola:** cada escola pesa igual, qualquer que seja o tamanho. Escolas pequenas pesam o mesmo que grandes.",
     "- **Correlação (Spearman, de −1 a +1)** mede se duas coisas andam juntas na ordem das escolas. **Não mostra causa**, e com poucas escolas oscila muito.",
     "- **Grupos com menos de 3 escolas não são interpretados.** Diferença entre grupos pequenos pode ser acaso.",
     "- Ideb, aprovação e Saeb: Inep. Alunos por turma = matrículas ÷ turmas do Censo. Tempo integral = matrículas integrais ÷ matrículas totais. INSE: nível socioeconômico do Inep (1 a 7, maior = mais favorável).", ""]

CSVROWS = []
for et, rot in ETAPAS.items():
    es = [s for s in S.values() if et in s["et"]]
    n = len(es)
    L += [f"## {rot.capitalize()}: resumo e quartis do Ideb 2025", ""]
    if n == 0:
        L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}. Nenhuma escola da rede tem Ideb divulgado nessa etapa em 2025.", ""]
        continue
    ide = [s["et"][et]["ideb"] for s in es]
    L += [f"Contexto: {NOMEMUN}, {rede_txt}, {rot}, 2025. **{n} escolas com Ideb.** Média {n2(mean(ide))}, mediana {n2(med(ide))}, mínimo {n1(min(ide))}, máximo {n1(max(ide))}, desvio-padrão {n2(sd(ide))}. "
          f"Amplitude (máx − mín): {n1(max(ide) - min(ide))} pontos.", ""]
    meta_ok = [s["et"][et]["ating"] for s in es if s["et"][et]["ating"] is not None]
    if meta_ok:
        L.append(f"- Atingiram a meta calculada pelo EduTrilha: {sum(meta_ok)} de {len(meta_ok)} escolas ({pc(sum(meta_ok)/len(meta_ok))}).")
    ab = [s for s in es if s["et"][et]["uf"] and s["et"][et]["brinse"] and s["et"][et]["uf"] == "ABAIXO" and s["et"][et]["brinse"] == "ABAIXO"]
    L.append(f"- Abaixo dos pares em Alagoas e no Brasil de mesmo INSE ao mesmo tempo: {len(ab)} escolas.")
    for k, nm in (("apr", "Aprovação média"), ("mt", "Saeb Matemática médio"), ("lp", "Saeb Português médio")):
        v = [s["et"][et][k] for s in es]
        if mean(v) is not None:
            L.append(f"- {nm}: {pc(mean(v)) if k == 'apr' else n1(mean(v))} (mediana {pc(med(v)) if k == 'apr' else n1(med(v))}).")
    dl = [s["et"][et]["delta"] for s in es if s["et"][et]["delta"] is not None]
    if dl:
        L.append(f"- Variação média do Ideb 2023→2025 ({len(dl)} escolas com os dois anos): {'+' if mean(dl) >= 0 else '−'}{n2(abs(mean(dl)))}; subiram {sum(1 for d in dl if d >= 0.3)}, ficaram estáveis {sum(1 for d in dl if -0.3 < d < 0.3)}, caíram {sum(1 for d in dl if d <= -0.3)} (corte de 0,3 ponto).")
    L.append("")
    if n >= 8:
        o = sorted(es, key=lambda s: -s["et"][et]["ideb"])
        k = n / 4
        grupos = [o[int(round(i * k)):int(round((i + 1) * k))] for i in range(4)]
        L += [f"**Quartis do Ideb ({rot}, 2025).** Q4 = maiores Ideb.", "", "| Grupo | Escolas | Ideb médio | Aprovação | Saeb Mat | Saeb Port | Matrículas (média) | Alunos/turma | Infra (nota) | INSE médio | % rural | % tempo integral* | Δ Ideb 23→25 |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for g, nm in zip(grupos, ["Q4 (mais altos)", "Q3", "Q2", "Q1 (mais baixos)"]):
            L.append(f"| {nm} | {len(g)} | {n2(mean([s['et'][et]['ideb'] for s in g]))} | {pc(mean([s['et'][et]['apr'] for s in g]))} | {n1(mean([s['et'][et]['mt'] for s in g]))} | {n1(mean([s['et'][et]['lp'] for s in g]))} | {n1(mean([s['matr'] for s in g]))} | {n1(mean([s['apt'] for s in g]))} | {n1(mean([s['infra'] for s in g]))} | {n1(mean([s['et'][et]['inse'] for s in g]))} | {pc(sum(s['rural'] for s in g) / len(g))} | {pc(mean([s['integral'] for s in g]))} | {n2(mean([s['et'][et]['delta'] for s in g]))} |")
        L += ["", "\\* Tempo integral = matrículas integrais de todas as etapas da escola ÷ matrículas totais.", ""]
        top, bot = grupos[0], grupos[3]
        dif = []
        for key, nm, fmt in (("matr", "matrículas", n1), ("apt", "alunos por turma", n1), ("infra", "nota de infraestrutura", n1), ("integral", "tempo integral", pc)):
            a, b = mean([s[key] for s in top]), mean([s[key] for s in bot])
            if a is not None and b is not None:
                dif.append(f"{nm}: Q4 {fmt(a)} contra Q1 {fmt(b)}")
        a, b = mean([s["et"][et]["inse"] for s in top]), mean([s["et"][et]["inse"] for s in bot])
        if a is not None and b is not None:
            dif.append(f"INSE médio: Q4 {n1(a)} contra Q1 {n1(b)}")
        L += [f"**Diferença entre o quarto mais alto e o mais baixo ({rot}).** " + "; ".join(dif) + ". Diferença entre médias de grupos pequenos não prova que a característica explique o Ideb.", ""]
        L += ["**Quem está em cada ponta (Ideb 2025).** Q4: " + "; ".join(f"{s['nome']}{' (' + s['mun'] + ')' if modo != 'mun' else ''} {n1(s['et'][et]['ideb'])}" for s in grupos[0][:6]) + (f" e mais {len(grupos[0]) - 6}" if len(grupos[0]) > 6 else "") + ". Q1: " + "; ".join(f"{s['nome']}{' (' + s['mun'] + ')' if modo != 'mun' else ''} {n1(s['et'][et]['ideb'])}" for s in grupos[3][-6:]) + (f" e mais {len(grupos[3]) - 6}" if len(grupos[3]) > 6 else "") + ".", ""]
        # correlações
        cors = []
        for key, nm in (("matr", "tamanho (matrículas)"), ("apt", "alunos por turma"), ("infra", "nota de infraestrutura"), ("integral", "proporção em tempo integral")):
            r_, m_ = spearman([s["et"][et]["ideb"] for s in es], [s[key] for s in es])
            if r_ is not None:
                cors.append(f"{nm}: {r_:+.2f} ({forca(r_)}, {m_} escolas)".replace(".", ","))
        r_, m_ = spearman([s["et"][et]["ideb"] for s in es], [s["et"][et]["inse"] for s in es])
        if r_ is not None:
            cors.append(f"INSE: {r_:+.2f} ({forca(r_)}, {m_} escolas)".replace(".", ","))
        if cors:
            L += [f"**Correlação do Ideb dos {rot} com:** " + "; ".join(cors) + ". Correlação não é causa; serve para saber que característica anda junto com o resultado na rede, não para dizer o que mudar.", ""]
        # variação
        dd = [s for s in es if s["et"][et]["delta"] is not None]
        if len(dd) >= 8:
            dd.sort(key=lambda s: -s["et"][et]["delta"])
            kk = len(dd) / 4
            g_up, g_dn = dd[:int(round(kk))], dd[-int(round(kk)):]
            L += [f"**Quem mais subiu e quem mais caiu 2023→2025 ({rot}).** Quarto que mais subiu ({len(g_up)} escolas): variação média +{n2(mean([s['et'][et]['delta'] for s in g_up]))}, Ideb 2025 médio {n2(mean([s['et'][et]['ideb'] for s in g_up]))}, aprovação média {pc(mean([s['et'][et]['apr'] for s in g_up]))}. Quarto que mais caiu ({len(g_dn)} escolas): variação média −{n2(abs(mean([s['et'][et]['delta'] for s in g_dn])))}, Ideb 2025 médio {n2(mean([s['et'][et]['ideb'] for s in g_dn]))}, aprovação média {pc(mean([s['et'][et]['apr'] for s in g_dn]))}. "
                  f"Escolas que partiam de Ideb mais alto tendem a variar menos (regressão à média): conferir antes de tratar queda ou alta como mérito ou falha.", ""]
    else:
        L += [f"Com {n} escolas não se formam quartis estáveis; use a lista da rede.", ""]
    for s in es:
        CSVROWS.append({"codigo_inep": s["cod"], "escola": s["nome"], "municipio": s["mun"], "bairro": s["bairro"] or "", "setor": s.get("setor", ""), "etapa": et, "ideb_2025": s["et"][et]["ideb"], "aprovacao": s["et"][et]["apr"], "saeb_mt": s["et"][et]["mt"], "saeb_lp": s["et"][et]["lp"], "delta_2023_2025": s["et"][et]["delta"], "inse": s["et"][et]["inse"], "matriculas": s["matr"], "alunos_por_turma": s["apt"], "infra": s["infra"], "integral": s["integral"], "rural": int(s["rural"])})

# --------- grupos territoriais (bairro, município, setor, localização)
def grupo_analise(titulo_, chave, rotulo, minimo=3):
    out = []
    comchave = [s for s in S.values() if chave(s)]
    if len(comchave) < 0.2 * len(S):
        return [f"## {titulo_}", "", f"Contexto: {NOMEMUN}, {rede_txt}. A informação de {rotulo} cobre só {len(comchave)} de {len(S)} escolas; a análise por {rotulo} não foi feita.", ""]
    out += [f"## {titulo_}", "", f"Contexto: {NOMEMUN}, {rede_txt}, Ideb 2025 por {rotulo}. {len(comchave)} de {len(S)} escolas têm a informação de {rotulo}. Grupos com menos de {minimo} escolas com Ideb na etapa não são comparados (diferença pode ser acaso).", ""]
    for et, rot in ETAPAS.items():
        g = defaultdict(list)
        for s in comchave:
            if et in s["et"]:
                g[chave(s)].append(s)
        gg = {k: v for k, v in g.items() if len(v) >= minimo}
        if len(gg) < 2:
            out += [f"**{rot.capitalize()}:** não há dois ou mais grupos de {rotulo} com {minimo} ou mais escolas com Ideb; sem comparação possível (grupos encontrados: {', '.join(f'{k} ({len(v)})' for k, v in g.items()) or 'nenhum'}).", ""]
            continue
        todos = [s["et"][et]["ideb"] for v in gg.values() for s in v]
        gm = mean(todos)
        lin = sorted(gg.items(), key=lambda kv: -mean([s["et"][et]["ideb"] for s in kv[1]]))
        out += [f"**{rot.capitalize()}: Ideb por {rotulo}** (média geral dos grupos analisados {n2(gm)}).", "", f"| {rotulo.capitalize()} | Escolas com Ideb | Ideb médio | Mín–máx | Aprovação | Alunos/turma | Matrículas (média) | Δ Ideb 23→25 | INSE médio |", "|---|---|---|---|---|---|---|---|---|"]
        for k, v in lin:
            ids = [s["et"][et]["ideb"] for s in v]
            out.append(f"| {k} | {len(v)} | {n2(mean(ids))} | {n1(min(ids))}–{n1(max(ids))} | {pc(mean([s['et'][et]['apr'] for s in v]))} | {n1(mean([s['apt'] for s in v]))} | {n1(mean([s['matr'] for s in v]))} | {n2(mean([s['et'][et]['delta'] for s in v]))} | {n1(mean([s['et'][et]['inse'] for s in v]))} |")
        mm = [(mean([s["et"][et]["ideb"] for s in v]), k) for k, v in lin]
        alto, baixo = mm[0], mm[-1]
        # decomposição
        ssb = sum(len(v) * (mean([s["et"][et]["ideb"] for s in v]) - gm) ** 2 for v in gg.values())
        sst = sum((x - gm) ** 2 for x in todos)
        pr = ssb / sst if sst else 0
        sim = [k for m_, k in mm if abs(m_ - gm) <= 0.2]
        out += ["", f"**Leitura ({rot}).** Maior média: {alto[1]} ({n2(alto[0])}); menor: {baixo[1]} ({n2(baixo[0])}); diferença de {n2(alto[0] - baixo[0])} ponto(s). "
                f"Cerca de {pr*100:.0f}% da variação do Ideb entre essas escolas se deve à diferença entre os grupos de {rotulo}; o restante ({(1-pr)*100:.0f}%) é diferença **dentro** de cada grupo. "
                + ("Isso indica que o resultado varia mais entre escolas do mesmo grupo do que entre grupos: o agrupamento sozinho pouco diz. " if pr < 0.25 else "Isso indica agrupamento relevante: escolas do mesmo grupo tendem a ter resultados parecidos. " if pr >= 0.4 else "O agrupamento explica uma parte moderada da variação. ")
                + (f"Com média de {len(todos)/len(gg):.1f} escolas por grupo, esse percentual tende a ser superestimado. " if len(todos)/len(gg) < 5 else "")
                + (f"Semelhantes à média geral (±0,2): {', '.join(sim)}." if sim else "Nenhum grupo fica a menos de 0,2 da média geral.")
                + " Diferença entre territórios não revela causa: pode refletir nível socioeconômico, perfil das escolas ou acaso.", ""]
    return out


if modo == "mun":
    L += grupo_analise("Por bairro", lambda s: s["bairro"], "bairro")
else:
    L += grupo_analise("Por município", lambda s: s["mun"], "município", 3)
    for s in S.values():
        pass
    L += grupo_analise("Por bairro (escolas estaduais de Maceió)", lambda s: s["bairro"] if s["mun"].lower().startswith("macei") else None, "bairro", 3)
L += grupo_analise("Zona urbana e rural", lambda s: "rural" if s["rural"] else "urbana", "localização", 3)
if setores_path:
    L += grupo_analise("Por setor", lambda s: s.get("setor"), "setor")
else:
    L += ["## Por setor", "", f"Contexto: {NOMEMUN}, {rede_txt}. A agregação por setor (regional, distrito ou outro agrupamento territorial) ainda não foi feita: falta o mapa escola → setor. Basta fornecer um CSV com `codigo_inep,setor` e rodar o mesmo script com `--setores`; a análise será idêntica à dos bairros.", ""]

open(OUT, "w").write("\n".join(L) + "\n")
if CSV:
    with open(CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(CSVROWS[0])); w.writeheader(); w.writerows(CSVROWS)
print(OUT, len(S), "escolas", len(CSVROWS), "linhas escola-etapa")

#!/usr/bin/env python3
"""Receitas que crescem com o desempenho da educação (ICMS educacional/IQEAL, VAAR, matrícula do Fundeb) em .md. Só leitura.

Uso: receita_por_desempenho.py municipio IBGE "Nome" SAIDA.md | receita_por_desempenho.py estado SAIDA.md
Fontes no banco: staging.seplag_iqeal, sefaz_ipm, fnde_fundeb_complementacao, fnde_vaar, fnde_vaar_valor, tesouro_receita_dca.
"""
import math, statistics as st, sys
from collections import defaultdict
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from financiamento_potencial import q, fmt, mi, hab_curta, milhao
from adequado_vaar import CORTE, carregar_adequado, indicador

PESO_ICMS = 0.18
# Portaria MEC/MF 11/2026, anexo I, Alagoas: R$ por matrícula no ano (VAAF com a complementação)
VAL = {"creche integral": 9347.19, "creche parcial": 7538.05, "pré-escola integral": 9045.67, "pré-escola parcial": 6935.01, "anos iniciais integral": 9045.67, "anos iniciais parcial": 6030.44,
       "anos finais integral": 9045.67, "anos finais parcial": 6633.49, "EJA": 6030.44, "AEE (soma à matrícula regular)": 8442.62}
VAAT_MIN = 10192.38
INDS = ("matriculas_basica_municipal", "matriculas_medio_municipal", "matriculas_creche_municipal", "matriculas_pre_escola_municipal", "matriculas_anos_iniciais_municipal", "matriculas_anos_finais_municipal",
        "matriculas_tempo_integral_creche_municipal", "matriculas_tempo_integral_pre_escola_municipal", "matriculas_tempo_integral_anos_iniciais_municipal", "matriculas_tempo_integral_anos_finais_municipal",
        "matriculas_creche_ate_3_anos", "matriculas_pre_escola_4_a_5_anos", "alfabetizacao_alunos_percentual", "alfabetizacao_participacao_percentual")


def carregar():
    D = {"nome": {int(r["c"]): r["nome"] for r in q("select codigo_ibge c, nome from observatorio.municipios where uf='AL'")}}
    D["iq"] = defaultdict(dict)
    for r in q("select codigo_ibge c, ano_aplicacao a, iqeal v from staging.seplag_iqeal"):
        D["iq"][int(r["a"])][int(r["c"])] = float(r["v"])
    D["bolo"] = float(q("select sum(valor) v from staging.tesouro_receita_dca where cod_conta='RO1.7.2.1.50.0.0' and coluna='Receitas Brutas Realizadas' and ano_referencia=2025 and codigo_ibge/100000=27")[0]["v"])
    D["fb"] = {int(r["codigo_ibge"]): {k: (float(v) if v else None) for k, v in r.items() if k != "codigo_ibge"} for r in q("select * from staging.fnde_fundeb_complementacao where ano_referencia=2026")}
    D["dec"] = {int(r["c"]): r["decisao"] for r in q("select codigo_ibge c, decisao from staging.fnde_vaar where ano_referencia=2027")}
    D["vaar"] = defaultdict(dict)
    for r in q("select codigo_ibge c, ano_referencia a, valor v from staging.fnde_vaar_valor"):
        D["vaar"][int(r["c"])][int(r["a"])] = float(r["v"])
    D["m"] = defaultdict(dict)
    lista = ",".join(f"'{i}'" for i in INDS)
    for r in q(f"select codigo_ibge c, ano_referencia a, indicador i, valor v from observatorio.contexto_municipio where indicador in ({lista}) and ano_referencia>=2023 and (codigo_ibge/100000=27 or (ano_referencia=2025 and indicador in ('matriculas_basica_municipal','matriculas_medio_municipal')))"):
        D["m"][int(r["c"])][(r["i"], int(r["a"]))] = float(r["v"])
    for r in q("select codigo_ibge c, indicador i, valor v from observatorio.contexto_municipio where indicador in ('populacao_faixa_0_a_3_anos','populacao_faixa_4_a_5_anos','populacao') and codigo_ibge/100000=27 and ano_referencia=2022"):
        D["m"][int(r["c"])][(r["i"], 2022)] = float(r["v"])
    D["ideb"] = {(int(r["c"]), r["etapa"], int(r["e"])): float(r["v"]) for r in q("select codigo_ibge c, etapa, edicao e, ideb v from observatorio.ideb_do_municipio where rede='MUNICIPAL' and codigo_ibge/100000=27 and edicao in (2023,2025) and ideb is not null")}
    D["aba"] = {(int(r["c"]), int(r["ano"])): (float(r["ai"]) if r["ai"] else None, float(r["af"]) if r["af"] else None) for r in q("""
        select m.codigo_ibge c, r.ano, sum(r.abandono_anos_iniciais*c.matriculas_anos_iniciais)/nullif(sum(c.matriculas_anos_iniciais) filter (where r.abandono_anos_iniciais is not null),0) ai,
               sum(r.abandono_anos_finais*c.matriculas_anos_finais)/nullif(sum(c.matriculas_anos_finais) filter (where r.abandono_anos_finais is not null),0) af
        from observatorio.rendimento_da_instituicao r join observatorio.instituicoes i on i.codigo_inep=r.codigo_inep join observatorio.municipios m on m.id=i.municipio_id
        join observatorio.censo_da_instituicao c on c.codigo_inep=r.codigo_inep and c.edicao=r.ano where m.uf='AL' and i.rede='MUNICIPAL' and r.ano in (2024,2025) group by 1,2""")}
    D["uf"] = {r["l"]: float(r["v"]) for r in q("select local l, sum(valor) v from observatorio.contexto_uf where ano_referencia=2025 and indicador in ('matriculas_anos_iniciais_estadual','matriculas_anos_finais_estadual','matriculas_medio_estadual') group by 1")}
    simular_vaar(D)
    D["adeq"] = carregar_adequado()
    A = D["adeq"][0]
    D["saltos"] = sum(1 for c in D["nome"] if any(abs(A[(c, 2025)][k] - A[(c, 2023)][k]) > 25 for k in A.get((c, 2025), {}) if k in A.get((c, 2023), {}) and k[0] in (5, 9)))
    D["adeq_med"] = {a: st.median(x[0] for x in (indicador(*D["adeq"], c, a) for c in D["nome"]) if x) for a in (2023, 2025)}
    return D


def mat(D, c):
    b = D["m"][c].get(("matriculas_basica_municipal", 2025))
    return None if b is None else b - D["m"][c].get(("matriculas_medio_municipal", 2025), 0)


UFS = dict(zip((11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53),
               "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split()))


def simular_vaar(D):
    """2027: mesmo total nacional de 2026, metade por parcela, dividido pelas matrículas das redes habilitadas em cada parcela (peso médio igual para todas)."""
    total = sum(v["vaar"] or 0 for v in D["fb"].values())
    at = ap = m26 = 0
    for c, dec in D["dec"].items():
        n = D["uf"].get(UFS.get(c, ""), 0) if c < 100 else (mat(D, c) or 0)
        if dec.startswith("Habilitado"):
            at += n if "atendimento" in dec else 0
            ap += n if "aprendizagem" in dec else 0
    for c, v in D["fb"].items():
        if v["vaar"]:
            m26 += D["uf"].get(UFS.get(c, ""), 0) if c < 100 else (mat(D, c) or 0)
    D["sim"] = {"total": total, "at": total / 2 / at, "ap": total / 2 / ap, "media26": total / m26, "n26": sum(1 for v in D["fb"].values() if v["vaar"]),
                "n27": sum(1 for d in D["dec"].values() if d.startswith("Habilitado")), "m26": m26, "mat_at": at, "mat_ap": ap}


def vaar27(D, c):
    d = D["dec"].get(c, "")
    n = mat(D, c)
    if not d.startswith("Habilitado") or not n:
        return None
    pa = (D["sim"]["at"] if "atendimento" in d else 0) + (D["sim"]["ap"] if "aprendizagem" in d else 0)
    return n * pa * 0.75, n * pa * 1.25


def parcelas26(D, c):
    v, n = D["fb"].get(c, {}).get("vaar"), mat(D, c)
    if not v or not n:
        return "nenhuma"
    return "as duas" if v / n > 550 else "uma"


def aprendizagem(D, c, nome, ctx):
    """Seção: percentual de alunos no nível adequado (cortes do Inep) e o que ele significa para a parcela de aprendizagem."""
    ad, _ = D["adeq"]; a23, a25 = indicador(*D["adeq"], c, 2023), indicador(*D["adeq"], c, 2025)
    R = ["### Alunos no nível adequado: o que move a parcela de aprendizagem", "",
         f"Contexto: {ctx}, rede municipal, Saeb. Percentual de alunos acima do corte que o Inep usa no VAAR (Nota Técnica 2/2026). Cálculo próprio com a distribuição por nível do Saeb; conferido no país: o percentual subiu em 85% das redes que ganharam as duas parcelas e em só 8% das que não ganharam a de aprendizagem.", "",
         "| Série e componente | Corte | 2019 | 2021 | 2023 | 2025 | Variação 2023 a 2025 (p.p.) |", "|---|---|---|---|---|---|---|"]
    for s, k, r in ((5, "LP", "5º ano, Língua Portuguesa"), (5, "MT", "5º ano, Matemática"), (9, "LP", "9º ano, Língua Portuguesa"), (9, "MT", "9º ano, Matemática")):
        v = {a: ad.get((c, a), {}).get((s, k)) for a in (2019, 2021, 2023, 2025)}
        d = v[2025] - v[2023] if v[2025] is not None and v[2023] is not None else None
        R.append(f"| {r} | acima de {CORTE[(s, k)]} | " + " | ".join(fmt(x, 1, p=True) for x in v.values()) + f" | {fmt(d, 1, sinal=True)} |")
    if a23 and a25:
        m = D["m"][c]; al = (m.get(("matriculas_anos_iniciais_municipal", 2025)) or 0) / 5 + (m.get(("matriculas_anos_finais_municipal", 2025)) or 0) / 4
        R += ["", f"- **Conjunto das quatro medidas** (ponderado pelo tamanho da etapa): {fmt(a23[0], 1, p=True)} em 2023 e **{fmt(a25[0], 1, p=True)} em 2025**; mediana dos 102 municípios de Alagoas: {fmt(D['adeq_med'][2023], 1, p=True)} e {fmt(D['adeq_med'][2025], 1, p=True)}.",
              f"- **Indicador que o Inep calcula** (adequado × aprovação, de 0 a 10; aqui aproximado, sem equidade nem participação): {fmt(a23[2], 2)} para {fmt(a25[2], 2)}. O avanço pesa 70% e o nível, 30%.",
              f"- **Tamanho do esforço:** cerca de {fmt(al)} alunos por ano no 5º e no 9º ano; **cada ponto percentual a mais são uns {fmt(max(al / 100, 1))} alunos** passando do corte nas duas disciplinas."]
        if a25[0] >= 90:
            R.append("- **Atenção ao próximo ciclo:** com o adequado perto do teto, quase não há como avançar, e o avanço é o que mais pesa. Se o Saeb de 2027 voltar ao patamar de 2023, a rede pode perder a parcela de aprendizagem. Na condicionalidade III, a partir de 90% de adequado entre os alunos vulneráveis a queda não desabilita, mas esse teto não aparece na regra da parcela.")
        else:
            pior = min((k for k in ad[(c, 2025)] if k[0] in (5, 9)), key=lambda k: ad[(c, 2025)][k]); quedas = [f"{s}º ano em {'Língua Portuguesa' if k == 'LP' else 'Matemática'}" for s, k in ((9, "LP"), (9, "MT"), (5, "LP"), (5, "MT")) if (s, k) in ad.get((c, 2023), {}) and (s, k) in ad[(c, 2025)] and ad[(c, 2025)][(s, k)] < ad[(c, 2023)][(s, k)]]
            R.append(f"- **Onde está o espaço:** o menor percentual é o do {pior[0]}º ano em {'Língua Portuguesa' if pior[1] == 'LP' else 'Matemática'} ({fmt(ad[(c, 2025)][pior], 1, p=True)})." + (f" **Caiu de 2023 para 2025:** {' e '.join(quedas)}." if quedas else " Nenhuma das quatro medidas caiu de 2023 para 2025."))
    salto = max((abs(ad[(c, 2025)][k] - ad[(c, 2023)][k]) for k in ad.get((c, 2025), {}) if k in ad.get((c, 2023), {}) and k[0] in (5, 9)), default=0)
    if salto > 25:
        R.append(f"- **Salto grande ({fmt(salto, 0)} pontos em uma das medidas):** só {D['saltos']} dos 102 municípios têm variação acima de 25 pontos em alguma medida. Conferir participação e aplicação com o Inep antes de usar como resultado.")
    R += ["- **Próxima medição:** o Saeb de 2027 será comparado com o de 2025 (inferência pela regra atual, que compara as duas edições mais recentes). O aluno que fará a prova do 5º ano em 2027 está no 4º ano em 2026; o do 9º, no 8º.", ""]
    return R


def cota(D, iq_c, soma):
    return D["bolo"] * PESO_ICMS * iq_c / soma


def ganho(D, c, novo, ano=2027):
    soma = sum(D["iq"][ano].values()); at = D["iq"][ano][c]
    return cota(D, novo, soma - at + novo) - cota(D, at, soma)


def faixa(v, lim, notas):
    for l, n in zip(lim, notas):
        if v <= l:
            return n, l, notas[notas.index(n) + 1]
    return notas[-1], None, None


def degraus(D, c):
    m = D["m"][c]; g = lambda k: m.get((k, 2025))
    out = []
    integral = [g(f"matriculas_tempo_integral_{e}_municipal") for e in ("creche", "pre_escola", "anos_iniciais", "anos_finais")]
    casos = [("Creche: matrículas de até 3 anos ÷ população de 0 a 3 (M1)", g("matriculas_creche_ate_3_anos"), m.get(("populacao_faixa_0_a_3_anos", 2022)), (10, 20, 30, 40), (0.2, 0.4, 0.6, 0.8, 1.0)),
             ("Pré-escola: matrículas de 4 e 5 anos ÷ população de 4 e 5 (M2)", g("matriculas_pre_escola_4_a_5_anos"), m.get(("populacao_faixa_4_a_5_anos", 2022)), (20, 40, 60, 80), (0.2, 0.4, 0.6, 0.8, 1.0)),
             ("Tempo integral ÷ matrículas da rede municipal (M5)", sum(x or 0 for x in integral), g("matriculas_basica_municipal"), (15, 20, 25), (0.25, 0.5, 0.75, 1.0))]
    for rot, n, d, lim, notas in casos:
        if n is None or not d:
            continue
        p = 100 * n / d
        nota, prox, nn = faixa(p, lim, notas)
        if prox is None:
            out.append((rot, p, nota, None, None, None, None)); continue
        falta = math.floor(prox / 100 * d - n) + 1
        dq = 0.15 * 0.15 * (nn - nota)
        out.append((rot, p, nota, prox, max(falta, 1), nn, ganho(D, c, D["iq"][2027][c] + dq)))
    return out


def iqf(D, c):
    v = [D["ideb"].get((c, e, a)) for e in ("ANOS_INICIAIS", "ANOS_FINAIS") for a in (2025, 2023)]
    if None in v:
        return None
    return ((0.9 * v[0] + 0.1 * (v[0] - v[1])) + (0.9 * v[2] + 0.1 * (v[2] - v[3]))) / 20


def municipio(ibge, nome, saida):
    c = int(ibge); D = carregar()
    if D["nome"].get(c, "").lower() != nome.lower():
        sys.exit(f"Código {ibge} é {D['nome'].get(c)!r}, não {nome!r}.")
    ctx = f"{nome}/AL (IBGE {ibge})"
    I = D["iq"]; soma = {a: sum(I[a].values()) for a in I}
    pos = lambda a: sorted(I[a].values(), reverse=True).index(I[a][c]) + 1
    v27 = sorted(I[2027].values()); q3 = st.quantiles(v27, n=4)[2]; med = st.median(v27); mx = v27[-1]
    topo = [D["nome"][k] for k, v in I[2027].items() if v == mx][0]
    hoje = cota(D, I[2027][c], soma[2027])
    n = mat(D, c); fb = D["fb"][c]; S = D["sim"]; e27 = vaar27(D, c)
    m = D["m"][c]; g = lambda k: m.get((k, 2025)) or 0
    alvos = [(r, v) for r, v in (("mediana de Alagoas", med), ("3º quartil de Alagoas", q3), (f"maior de Alagoas ({topo})", mx)) if v > I[2027][c]]
    parc = {e: g(f"matriculas_{e}_municipal") - g(f"matriculas_tempo_integral_{e}_municipal") for e in ("creche", "pre_escola", "anos_iniciais", "anos_finais")}
    dif = {"creche": VAL["creche integral"] - VAL["creche parcial"], "pre_escola": VAL["pré-escola integral"] - VAL["pré-escola parcial"],
           "anos_iniciais": VAL["anos iniciais integral"] - VAL["anos iniciais parcial"], "anos_finais": VAL["anos finais integral"] - VAL["anos finais parcial"]}
    conv10 = sum(0.10 * parc[e] * dif[e] for e in parc)
    p0, p3 = m.get(("populacao_faixa_0_a_3_anos", 2022)), g("matriculas_creche_ate_3_anos")
    cr5 = 0.05 * p0 * VAL["creche integral"]
    R = [f"# {nome} (AL): receitas que crescem com o desempenho da educação", "",
         f"Contexto: {ctx}, rede municipal. Três receitas da prefeitura dependem do que acontece na escola: a **cota do ICMS distribuída pelo índice de educação (IQEAL)**, o **VAAR do Fundeb** e o **valor por matrícula do Fundeb**. Este arquivo diz quanto o município recebe, quanto pode ganhar e o que move cada uma. As regras estão em `AL-receitas-por-desempenho-regras.md`. Valores em reais por ano; os potenciais são **estimativas, não promessa nem previsão**.", "",
         "## Resumo para o prefeito e o secretário", "",
         "| Receita | Situação hoje | Quanto pode mudar por ano (estimativa) | O que move |", "|---|---|---|---|"]
    vv = D["vaar"][c]
    v26 = fb["vaar"]
    sit_v = f"recebe {fmt(mi(v26), 1)} milhões previstos em 2026" if v26 else "não recebe em 2026"
    if e27:
        pv = f"2027: de {fmt(mi(e27[0]), 1)} a {fmt(mi(e27[1]), 1)} milhões, por já estar habilitado" + (f" (**queda provável de {fmt(mi(v26 - e27[1]), 1)} a {fmt(mi(v26 - e27[0]), 1)} milhões**: mais redes dividem o mesmo total)" if v26 and v26 > e27[1] else "" if v26 else " (**receita nova** em relação a 2026)")
    else:
        pv = "2027: não habilitado, sem receita"
    R.append(f"| VAAR (Fundeb) | {sit_v} | {pv} | não deixar cair a permanência e o percentual de alunos no nível adequado do Saeb; cumprir as 5 condicionalidades |")
    R.append(f"| Matrícula do Fundeb | {fmt(n)} matrículas na rede (creche ao 9º ano e EJA) | +{fmt(mi(cr5), 1)} milhões com creche integral para mais 5% das crianças de 0 a 3 anos; +{fmt(mi(conv10), 1)} milhões passando 10% das matrículas parciais para tempo integral | abrir vaga de creche, ampliar tempo integral, registrar certo no Censo Escolar |")
    pot_ic = f"+{fmt(mi(ganho(D, c, alvos[-1][1])), 1)} milhões se chegasse ao maior índice do Estado" + (f"; +{fmt(mi(ganho(D, c, q3)), 1)} ao 3º quartil" if q3 > I[2027][c] else "; já está no quartil de cima") if alvos else "já tem o maior índice"
    R.append(f"| ICMS educacional (IQEAL) | cerca de {fmt(mi(hoje), 1)} milhões, {pos(2027)}º índice entre 102 | {pot_ic} | alfabetização no 2º ano (40% do índice), Ideb (20%), acesso (15%), gestão (15%) |")
    R += ["", "- **Os valores não se somam sem cuidado:** abrir vaga e estender jornada também custam; o ICMS é valor bruto (20% dele vai para o Fundeb); VAAR e ICMS dependem do desempenho dos outros municípios.",
          "- **Prazo curto:** o índice preliminar do ICMS de 2027 (Portaria Sefaz 2.099/2026, publicada em 30/11/2026) aceita contestação por 30 dias corridos, **até por volta de 30/12/2026** (confirmar a contagem com a Sefaz).", ""]
    # ICMS
    R += ["## ICMS educacional (IQEAL)", "", f"Contexto: {ctx}. Por lei estadual, 18% da cota do ICMS dos municípios é dividida pelo IQEAL. Fontes: portarias conjuntas Seplag/Seduc e Sefaz, Diário Oficial de Alagoas. O ano é o da **aplicação** no repasse; a apuração é do ano anterior.", "",
          "| Item | 2025 | 2026 | 2027 (preliminar no ICMS) |", "|---|---|---|---|",
          "| IQEAL (0 a 1) | " + " | ".join(fmt(I[a][c], 4) for a in (2025, 2026, 2027)) + " |", "| Posição entre os 102 municípios | " + " | ".join(f"{pos(a)}º" for a in (2025, 2026, 2027)) + " |",
          "| Mediana de Alagoas | " + " | ".join(fmt(st.median(I[a].values()), 4) for a in (2025, 2026, 2027)) + " |",
          "| Parte do município na soma dos índices | " + " | ".join(fmt(100 * I[a][c] / soma[a], 2, p=True) for a in (2025, 2026, 2027)) + " |", ""]
    dq = I[2027][c] - I[2026][c]; ds = 100 * (I[2027][c] / soma[2027] - I[2026][c] / soma[2026])
    if dq > 0 and ds < 0:
        R += [f"- **O índice subiu ({fmt(I[2026][c], 4)} para {fmt(I[2027][c], 4)}), mas a parte do município na divisão caiu**, porque os outros subiram mais: o bolo é fixo e conta a posição relativa.", ""]
    elif dq < 0:
        R += [f"- **O índice caiu de 2026 para 2027 ({fmt(I[2026][c], 4)} para {fmt(I[2027][c], 4)})**, enquanto a soma do Estado subiu {fmt(100 * (soma[2027] / soma[2026] - 1), 0, p=True)}: o município perde parte da divisão.", ""]
    pop = m.get(("populacao", 2022))
    R += [f"**Em reais:** a cota do ICMS dos 102 municípios somou {fmt(mi(D['bolo']), 0)} milhões em 2025 (Siconfi); 18% são {fmt(mi(D['bolo'] * PESO_ICMS), 0)} milhões. Com o índice de 2027, a parte de {nome} seria de cerca de **{fmt(mi(hoje), 2)} milhões por ano** ({fmt(hoje / n, 0, rs=True)} por aluno da rede). **Não é valor publicado**: é a conta índice × bolo de 2025, bruta, antes dos 20% do Fundeb.", "",
          "| Se o IQEAL chegasse a | Índice | Ganho bruto por ano (milhões) | Livre dos 20% do Fundeb (milhões) |", "|---|---|---|---|"]
    for r, v in alvos:
        x = ganho(D, c, v); R.append(f"| {r} | {fmt(v, 4)} | +{fmt(mi(x), 2)} | +{fmt(mi(0.8 * x), 2)} |")
    if not alvos:
        R.append("| já é o maior | — | — | — |")
    un = ganho(D, c, I[2027][c] + 0.01)
    R += ["", f"Cada **0,01 a mais no IQEAL vale cerca de {fmt(un, 0, rs=True)} por ano** para {nome} (se os outros ficarem parados).", "",
          "### Quanto vale cada alavanca do índice", "", f"Contexto: {ctx}. Pesos da Instrução Normativa Conjunta Seplag/Seduc 01/2026 (apuração 2026, aplicação 2027). Ganho bruto por ano, uma mudança por vez.", "",
          "| Alavanca | Peso | Mudança simulada | Ganho no índice | Ganho por ano |", "|---|---|---|---|---|"]
    for r, p, mud, d in (("Alfabetização, 2º ano, Saveal (IQA)", "40%", "+0,10 no IQA (escala de 0 a 1)", 0.04), ("Ideb municipal, 5º e 9º ano (IQF)", "20%", "+0,5 ponto no Ideb das duas etapas", 0.01),
                         ("Gestão (IG)", "15%", "todas as escolas com diretor escolhido por critério, partindo de nenhuma", 0.03), ("Aprovação do 1º ao 9º ano", "5%", "+5 pontos percentuais", 0.0025)):
        R.append(f"| {r} | {p} | {mud} | +{fmt(d, 4)} | +{fmt(ganho(D, c, I[2027][c] + d), 0, rs=True)} |")
    R += ["", "- A nota de cada componente do município **não é publicada** (só o índice final): pedir à Seplag ou à Seduc a memória de cálculo é o primeiro passo.",
          f"- Alfabetização (Criança Alfabetizada, Inep, rede municipal): {fmt(m.get(('alfabetizacao_alunos_percentual', 2024)), 0, p=True)} em 2024 e {fmt(m.get(('alfabetizacao_alunos_percentual', 2025)), 0, p=True)} em 2025. É o indicador do banco mais próximo do que o IQA mede; o IQA usa a média do Saveal, a participação e a distribuição por nível.", "",
          "### Degraus de acesso: quanto falta para a próxima faixa", "", f"Contexto: {ctx}, Censo Escolar 2025 e população do Censo 2022. O índice dá nota por faixa: passar do limite muda a nota de uma vez.", "",
          "| Indicador | Hoje | Nota da faixa | Próximo limite | Matrículas que faltam | Ganho no ICMS por ano |", "|---|---|---|---|---|---|"]
    for r, p, nt, px, fa, nn, gg in degraus(D, c):
        R.append(f"| {r} | {fmt(p, 2, p=True)} | {fmt(nt, 2)} | " + (f"acima de {fmt(px, 0, p=True)} (nota {fmt(nn, 2)}) | {fmt(fa)} | +{fmt(gg, 0, rs=True)} |" if px else "faixa máxima | — | — |"))
    R += ["", "- **Aproximação:** a norma fala em \"população estimada\" e não diz qual nem se a matrícula é só da rede municipal; aqui são todas as redes para creche e pré-escola. Perto do limite, a nota oficial pode ser outra: conferir com a Seplag.",
          "- O ganho de um degrau no ICMS é **pequeno**; o dinheiro maior da vaga nova vem do Fundeb (abaixo).", ""]
    fq = iqf(D, c)
    if fq:
        R += ["### O que o Ideb 2025 pode mudar", "", f"- O componente do Ideb (IQF) calculado com o Ideb 2025 da rede municipal é **{fmt(fq, 3)}**, ou {fmt(0.2 * fq, 4)} do índice. A portaria do índice de 2027 é de junho de 2026 e usa resultados homologados até maio; o Ideb 2025 deve entrar na apuração de 2027 (repasse de 2028), **se a regra não mudar** (o Projeto de Lei 2.247/2026, em tramitação na Assembleia, altera o método a partir de 2028).", ""]
    if c == 2705507:
        R += ["- **Atenção em Murici:** o Ideb foi de 6,9 e 5,2 (2023) para 9,2 e 8,0 (2025), salto ainda sem confirmação. Como o Ideb e o Saeb agora geram receita, um dado revisto pode **reduzir** repasse: confirmar antes de contar com ele.", ""]
    # VAAR
    R += ["## VAAR: receita por resultado", "", f"Contexto: {ctx}. O VAAR tem duas parcelas de 50%: **atendimento** (menos abandono de um ano para o outro) e **aprendizagem** (mais alunos no nível adequado do Saeb, com aprovação, participação e equidade). Valores correntes, FNDE; 2026 pela Portaria MEC/MF 11/2026.", "",
          "| Ano | Valor | Por aluno da rede (matrículas de 2025) |", "|---|---|---|"]
    for a in (2023, 2024, 2025):
        R.append(f"| {a} | {fmt(vv[a], 0, rs=True) if a in vv else 'não recebeu'} | {fmt(vv[a] / n, 0, rs=True) if a in vv else '—'} |")
    R.append(f"| 2026 (previsto) | {fmt(v26, 0, rs=True) if v26 else 'não recebe'} | {fmt(v26 / n, 0, rs=True) if v26 else '—'} |")
    dec = D["dec"].get(c, "")
    R += ["", ("- **2026:** não recebe nenhuma das parcelas." if not v26 else f"- **2026:** pelo valor por aluno, o município recebe **{'as duas parcelas' if parcelas26(D, c) == 'as duas' else 'uma das parcelas'}** (inferência: no país os valores formam dois grupos, perto de R$ 380 e de R$ 700 por aluno)."),
          f"- **2027:** {hab_curta(dec)}. Decisão do FNDE: {dec.replace(' .', '. ')}."]
    if e27:
        R += [f"- **Estimativa para 2027: {fmt(mi(e27[0]), 1)} a {fmt(mi(e27[1]), 1)} milhões.** Conta: total nacional de 2026 ({fmt(S['total'] / 1e9, 1)} bilhões) mantido, metade por parcela, dividido pelas matrículas das redes habilitadas em 2027, com margem de 25% porque a fórmula paga até o dobro por aluno a quem tem indicador maior.",
              f"- **O valor por aluno deve cair no país:** {fmt(S['n27'])} redes estão habilitadas em 2027, contra {fmt(S['n26'])} que recebem em 2026, e entram redes estaduais grandes que não recebiam (São Paulo, Minas Gerais, Bahia, Rio Grande do Sul). Cada parcela passa a ser dividida por mais que o dobro de matrículas. Não projetar 2027 com o valor por aluno de 2026."]
    ab = [D["aba"].get((c, a), (None, None)) for a in (2024, 2025)]
    R += [f"- **Abandono na rede municipal** (média das escolas ponderada por matrícula): anos iniciais {fmt(ab[0][0], 2, p=True)} em 2024 e {fmt(ab[1][0], 2, p=True)} em 2025; anos finais {fmt(ab[0][1], 2, p=True)} e {fmt(ab[1][1], 2, p=True)}. A parcela de atendimento compara um ano com o outro, inclui a pré-escola e desconta aluno sem situação final informada: **lançar a situação de todos os alunos na segunda etapa do Censo protege a receita**." + (" Com abandono já em zero, não há como melhorar, mas a regra paga também a quem fica estável." if not any(ab[1]) else ""), ""]
    R += aprendizagem(D, c, nome, ctx)
    # Fundeb
    vt = fb["vaat_antes"]
    R += ["## Matrícula do Fundeb: vaga de creche e tempo integral", "", f"Contexto: {ctx}. Valor anual por matrícula em Alagoas em 2026 (VAAF já com a complementação da União, Portaria MEC/MF 11/2026). A matrícula do Censo Escolar de um ano vale para o Fundeb do ano seguinte.", "",
          "| Etapa | Matrículas municipais 2025 | Em tempo integral | Valor parcial | Valor integral | Diferença por aluno |", "|---|---|---|---|---|---|"]
    for e, r in (("creche", "creche"), ("pre_escola", "pré-escola"), ("anos_iniciais", "anos iniciais"), ("anos_finais", "anos finais")):
        t, i = g(f"matriculas_{e}_municipal"), g(f"matriculas_tempo_integral_{e}_municipal")
        R.append(f"| {r.capitalize()} | {fmt(t)} | {fmt(i)} ({fmt(100 * i / t if t else None, 0, p=True)}) | {fmt(VAL[r + ' parcial'], 0, rs=True)} | {fmt(VAL[r + ' integral'], 0, rs=True)} | +{fmt(dif[e], 0, rs=True)} |")
    R += ["", f"- **Creche:** atender mais 5% das crianças de 0 a 3 anos ({fmt(0.05 * p0)} vagas, em tempo integral) acrescentaria cerca de **{fmt(mi(cr5), 1)} milhões por ano** ao Fundeb.",
          f"- **Tempo integral:** passar 10% das matrículas hoje parciais ({fmt(sum(0.1 * v for v in parc.values()))} alunos) para o integral acrescentaria cerca de **{fmt(mi(conv10), 1)} milhões por ano**.",
          "- Escola do campo soma 15% ao valor da matrícula; indígena e quilombola, 40%. Aluno com atendimento especializado (AEE) soma R$ 8.443 além da matrícula regular. **Registro errado no Censo é receita perdida.**",
          "- É receita, não lucro: a vaga e a jornada maior têm custo com equipe, alimentação e espaço, que esta base não calcula."]
    if fb["vaat"]:
        R.append(f"- **VAAT:** o município recebe {fmt(mi(fb['vaat']), 1)} milhões em 2026 porque o valor total por aluno ({fmt(vt, 0, rs=True)}) está abaixo do mínimo nacional ({fmt(VAAT_MIN, 0, rs=True)}). {fmt(fb['vaat_infantil_percentual'], 1, p=True)} desse dinheiro tem de ir para a educação infantil. Perder a habilitação (dados fiscais no Siope e no Siconfi) tiraria essa receita.")
    elif vt:
        R.append(f"- **VAAT:** o município não recebe em 2026: o valor total por aluno ({fmt(vt, 0, rs=True)}) já passa do mínimo nacional ({fmt(VAAT_MIN, 0, rs=True)}). Arrecadar ou melhorar índice não muda isso." if vt >= VAAT_MIN else f"- **VAAT:** não recebe em 2026, embora o valor por aluno ({fmt(vt, 0, rs=True)}) esteja abaixo do mínimo; conferir a habilitação no FNDE.")
    R += [f"- **VAAF:** {fmt(mi(fb['vaaf']), 1)} milhões de complementação em 2026.", "",
          "## O que fazer e quando", "", "| Quando | Ação | Receita que protege ou aumenta |", "|---|---|---|",
          "| Até cerca de 30/12/2026 | Conferir o IQEAL e contestar, com documento oficial, se houver erro | ICMS de 2027 |",
          "| Janeiro a março | Lançar a situação final de todos os alunos na segunda etapa do Censo (confirmar o calendário do Inep) | VAAR, parcela de atendimento; aprovação no IQEAL |",
          "| Até a data de referência do Censo (fim de maio) | Matricular creche e pré-escola, registrar tempo integral, AEE e localização diferenciada | Fundeb do ano seguinte; IQEAL |",
          "| Até maio | Pedir à Seplag a memória de cálculo do IQEAL (o decreto prevê publicação até 31 de maio) | ICMS do ano seguinte |",
          "| Meio do ano | Enviar no Simec as condicionalidades do VAAR (em 2026 o prazo foi 31/08; o de 2027 ainda será definido) | VAAR |",
          "| Segundo semestre | Garantir presença no Saveal (2º ano) e no Saeb (mínimo de 80% por série avaliada; em 2027 há Saeb) | IQEAL e VAAR |", "",
          "## Limites", "", "- As estimativas supõem o bolo do ICMS de 2025, o total do VAAR de 2026 e os outros municípios parados. Servem para ordem de grandeza e prioridade, não para orçamento.",
          "- **Dado que gera dinheiro atrai pressão sobre o dado.** Melhorar índice sem melhorar a escola (excluir aluno da prova, aprovar sem aprender) é irregular, é descontado pela participação e pela equidade nas fórmulas, e pode ser revisto.",
          "- Esta base não tem: a nota de cada componente do IQEAL, os resultados do município no Simec (parcelas e indicadores do VAAR) nem o custo por vaga.", "",
          "## Fontes", "", "- Diário Oficial de Alagoas: Lei 9.763/2025 (18% pelo IQEAL), Portarias Conjuntas Seplag/Seduc (IQEAL; 15/2026 para 2027), Instrução Normativa Conjunta 01/2026 (fórmula), Portaria Sefaz 2.099/2026 (preliminar de 2027).",
          "- Portaria Interministerial MEC/MF 11/2026 (VAAF, VAAT, VAAR); FNDE, habilitação 2027; Inep, Notas Técnicas 2 e 3/2026; Censo Escolar; Siconfi (ICMS recebido).", ""]
    open(saida, "w", encoding="utf-8").write(milhao("\n".join(R))); print(saida, len(R), "linhas")


def corr(x, y):
    mx, my = st.mean(x), st.mean(y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def estado(saida):
    D = carregar(); I = D["iq"]; S = D["sim"]; N = D["nome"]
    soma = {a: sum(I[a].values()) for a in I}; bolo_ed = D["bolo"] * PESO_ICMS
    al = lambda c: D["m"][c].get(("alfabetizacao_alunos_percentual", 2025))
    al24 = lambda c: D["m"][c].get(("alfabetizacao_alunos_percentual", 2024))
    def cc(f):
        p = [(f(c), I[2027][c]) for c in N if f(c) is not None]; return corr(*zip(*p)), len(p)
    c25, c24 = cc(al), cc(al24)
    id23 = cc(lambda c: D["ideb"].get((c, "ANOS_INICIAIS", 2023)))
    pops = cc(lambda c: D["m"][c].get(("populacao", 2022)))
    sem26 = [c for c in N if not D["fb"][c]["vaar"]]
    novos = [c for c in sem26 if vaar27(D, c)]
    est = D["fb"].get(27, {})
    est27 = D["uf"]["AL"] * (S["at"] + S["ap"])  # rede estadual habilitada nas duas parcelas
    tv26 = sum(D["fb"][c]["vaar"] or 0 for c in N); tv27 = [sum(vaar27(D, c)[i] for c in N if vaar27(D, c)) for i in (0, 1)]
    ade = {c: (indicador(*D["adeq"], c, 2023), indicador(*D["adeq"], c, 2025)) for c in N}
    caiu = sorted(N[c] for c, (x, y) in ade.items() if x and y and y[0] < x[0])
    R = ["# Alagoas: receitas dos municípios que crescem com o desempenho da educação", "",
         "Contexto: Alagoas (UF 27), 102 redes municipais e rede estadual. Três receitas dependem do que acontece na escola: a cota do ICMS dividida pelo índice de educação (IQEAL), o VAAR e a matrícula do Fundeb. Mostra quem ganha, quem perde e onde o apoio técnico vira receita. Regras em `AL-receitas-por-desempenho-regras.md`. Estimativas, não promessa nem previsão.", "",
         "## Resumo", "",
         f"- **ICMS educacional:** 18% da cota dos municípios, cerca de **{fmt(mi(bolo_ed), 0)} milhões por ano** (base 2025), dividida pelo IQEAL e **quase sem relação com o tamanho**: a correlação entre população e índice é {fmt(pops[0], 2)}. O maior índice de 2027 é {N[max(I[2027], key=I[2027].get)]} ({fmt(max(I[2027].values()), 4)}) e o menor {N[min(I[2027], key=I[2027].get)]} ({fmt(min(I[2027].values()), 4)}).",
         f"- **Para município pequeno é muito dinheiro; para Maceió é pouco.** Belo Monte, com {fmt(D['m'][2700904].get(('populacao', 2022)))} habitantes, recebe pelo índice cerca de {fmt(mi(cota(D, I[2027][2700904], soma[2027])), 1)} milhões; Maceió, cerca de {fmt(mi(cota(D, I[2027][2704302], soma[2027])), 1)} milhões.",
         f"- **A alfabetização acompanha o índice:** a correlação entre o percentual de alunos alfabetizados (Inep) e o IQEAL de 2027 é {fmt(c25[0], 2)} com 2025 e {fmt(c24[0], 2)} com 2024 ({c25[1]} municípios); com o Ideb 2023 dos anos iniciais, {fmt(id23[0], 2)}. É esperado, porque a alfabetização pesa 40% na fórmula.",
         f"- **VAAR:** {len(sem26)} municípios não recebem em 2026; {'todos' if len(novos) == len(sem26) else f'{len(novos)} deles'} estão habilitados para 2027, com estimativa somada de {fmt(mi(sum(vaar27(D, c)[0] for c in novos)), 0)} a {fmt(mi(sum(vaar27(D, c)[1] for c in novos)), 0)} milhões de **receita nova**. Mas o valor por aluno deve cair: {fmt(S['n27'])} redes habilitadas no país contra {fmt(S['n26'])} em 2026. **Somados, os 102 municípios têm {fmt(mi(tv26), 0)} milhões previstos em 2026 e a estimativa para 2027 é de {fmt(mi(tv27[0]), 0)} a {fmt(mi(tv27[1]), 0)} milhões:** quem já recebe deve planejar 2027 com menos.",
         f"- **Alunos no nível adequado (corte do VAAR):** a mediana dos municípios foi de {fmt(D['adeq_med'][2023], 1, p=True)} em 2023 para {fmt(D['adeq_med'][2025], 1, p=True)} em 2025; caiu em {len(caiu)}: {', '.join(caiu)}. São eles que mais correm risco na parcela de aprendizagem, se o percentual não reagir no Saeb de 2027.",
         f"- **Rede estadual:** o Estado tem VAAR previsto de {fmt(mi(est.get('vaar')), 1)} milhões em 2026. Decisão para 2027: {(D['dec'].get(27) or 'sem registro nesta base').replace(' .', '. ')}. Pela mesma conta dos municípios, a estimativa para 2027 é de {fmt(mi(0.75 * est27), 0)} a {fmt(mi(1.25 * est27), 0)} milhões: **também deve cair**.", "",
         "## O peso do ICMS educacional por porte", "", "Contexto: Alagoas, IQEAL de aplicação em 2027 e bolo do ICMS de 2025. População do Censo 2022.", "", "| Porte (habitantes) | Municípios | IQEAL mediano | Receita estimada por município, mediana (milhões/ano) | Por aluno da rede, mediana |", "|---|---|---|---|---|"]
    for r, lo, hi in (("até 10 mil", 0, 1e4), ("10 a 20 mil", 1e4, 2e4), ("20 a 50 mil", 2e4, 5e4), ("50 a 100 mil", 5e4, 1e5), ("100 mil ou mais", 1e5, 1e9)):
        cs = [c for c in N if lo <= (D["m"][c].get(("populacao", 2022)) or 0) < hi]
        R.append(f"| {r} | {len(cs)} | {fmt(st.median(I[2027][c] for c in cs), 3)} | {fmt(mi(st.median(cota(D, I[2027][c], soma[2027]) for c in cs)), 1)} | {fmt(st.median(cota(D, I[2027][c], soma[2027]) / mat(D, c) for c in cs), 0, rs=True)} |")
    var = sorted(N, key=lambda c: I[2027][c] / soma[2027] - I[2026][c] / soma[2026])
    val = lambda c: bolo_ed * (I[2027][c] / soma[2027] - I[2026][c] / soma[2026])
    R += ["", "## Quem mais ganhou e perdeu parte da divisão entre 2026 e 2027", "", "Contexto: Alagoas, mudança só pelo IQEAL, com o bolo de 2025. O índice de 2027 no ICMS é preliminar. Não identifica causa.", "", "| Ganhou | Estimativa por ano (milhões) | Perdeu | Estimativa por ano (milhões) |", "|---|---|---|---|"]
    for a, b in zip(reversed(var[-10:]), var[:10]):
        R.append(f"| {N[a]} ({fmt(I[2026][a], 3)} para {fmt(I[2027][a], 3)}) | +{fmt(mi(val(a)), 2)} | {N[b]} ({fmt(I[2026][b], 3)} para {fmt(I[2027][b], 3)}) | {fmt(mi(val(b)), 2)} |")
    R += ["", "Leitura crítica:", "- **É jogo de soma zero:** o bolo não cresce com o índice. Se todos melhorarem igual, ninguém ganha ICMS (ganham os alunos). O VAAR também tem total fixo no país. Só a matrícula do Fundeb acompanha diretamente o número de alunos.",
          "- O índice é sensível ao Saveal do 2º ano, uma prova anual: há variações grandes de um ano para outro. Planejar com a média de alguns anos.",
          "- Para Alagoas como um todo, **dinheiro novo vem das matrículas** (a União completa o valor mínimo por aluno). O VAAR traz receita nova só para os municípios que hoje não recebem; somado, deve cair. O ICMS só muda de mãos.", "",
          "## Os 102 municípios", "", "Contexto: Alagoas, ordem alfabética, não é ranking. IQEAL pelo ano de aplicação. \"ICMS pelo índice\" = estimativa bruta anual. VAAR 2027 = estimativa só para habilitados. Matrículas municipais de 2025 (sem ensino médio). \"Adequado\" = percentual de alunos do 5º e do 9º ano acima do corte do Inep para o VAAR, média de Língua Portuguesa e Matemática; saltos muito grandes pedem conferência.", "",
          "| Município | Matrículas | IQEAL 2025 | IQEAL 2026 | IQEAL 2027 | Posição 2027 | ICMS pelo índice (milhões) | VAAF 2026 (milhões) | VAAT 2026 (milhões) | VAAR 2026 (milhões) | VAAR 2027, estimativa (milhões) | Adequado 2023 | Adequado 2025 |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ordem = sorted(I[2027].values(), reverse=True)
    for c in sorted(N, key=lambda c: N[c]):
        f = D["fb"][c]; e = vaar27(D, c)
        R.append(f"| {N[c]} | {fmt(mat(D, c))} | {fmt(I[2025][c], 3)} | {fmt(I[2026][c], 3)} | {fmt(I[2027][c], 3)} | {ordem.index(I[2027][c]) + 1}º | {fmt(mi(cota(D, I[2027][c], soma[2027])), 1)} | {fmt(mi(f['vaaf']), 1)} | {fmt(mi(f['vaat']), 1) if f['vaat'] else 'não recebe'} | {fmt(mi(f['vaar']), 1) if f['vaar'] else 'não recebe'} | {fmt(mi(e[0]), 1) + ' a ' + fmt(mi(e[1]), 1) if e else 'não habilitado'} | {fmt(ade[c][0][0] if ade[c][0] else None, 0, p=True)} | {fmt(ade[c][1][0] if ade[c][1] else None, 0, p=True)} |")
    R += ["", "## Limites", "", f"- ICMS: conta índice × bolo de 2025 ({fmt(mi(D['bolo']), 0)} milhões declarados pelos 102 municípios no Siconfi); o valor oficial é o repasse da Sefaz.",
          f"- VAAR 2027: total nacional de 2026 ({fmt(S['total'] / 1e9, 1)} bilhões) mantido e dividido pelas matrículas das redes habilitadas (cerca de {fmt(S['at'], 0, rs=True)} por aluno em atendimento e {fmt(S['ap'], 0, rs=True)} em aprendizagem), margem de 25%.",
          "- A nota de cada componente do IQEAL por município não é publicada.", "", "## Fontes", "",
          "- Diário Oficial de Alagoas (Lei 9.763/2025; Portarias Conjuntas Seplag/Seduc do IQEAL; Instrução Normativa Conjunta 01/2026; Portaria Sefaz 2.099/2026); Portaria Interministerial MEC/MF 11/2026; FNDE; Inep, Notas Técnicas 2 e 3/2026; Siconfi; Censo Escolar.", ""]
    open(saida, "w", encoding="utf-8").write(milhao("\n".join(R))); print(saida, len(R), "linhas")
    print({k: round(v, 1) for k, v in S.items()})


if __name__ == "__main__":
    municipio(*sys.argv[2:5]) if sys.argv[1] == "municipio" else estado(sys.argv[2])

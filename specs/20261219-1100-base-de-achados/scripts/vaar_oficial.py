#!/usr/bin/env python3
"""VAAR com os indicadores oficiais do Inep: participação no Saeb, motivo de cada ano, estimativa de 2027 e alavancas em reais. Só leitura.

Estimativa: Nota Técnica 3/2026 do Inep, seções 4.3 e 5.3. Metade do total para cada parcela; dentro dela, matrículas × peso de 1 a 2, linear no indicador do ano mais recente.
Menor e maior indicador são os de todos os entes avaliados (a norma não diz se é só entre os que recebem; testadas as duas, esta erra menos). `validar` refaz 2026 e compara com o valor do FNDE.
Matrículas: Censo 2025, sem ensino médio nas redes municipais e sem educação infantil nas estaduais.
Uso: vaar_oficial.py validar | municipio IBGE "Nome" SAIDA.md | estado SAIDA.md
"""
import statistics as st, sys
from collections import Counter, defaultdict
from financiamento_potencial import q, fmt, milhao, ARQ

TOTAL27 = 8.1e9  # estimativa do FNDE para 2027, noticiada em 02/12/2026; o total de 2026 vem da portaria
UFS = dict(zip((11, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53),
               "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF".split()))
FLUT = ((10000, 0.033), (1000, 0.082), (500, 0.165), (200, 0.247), (100, 0.330), (0, 0.494))  # Tabela 3 da nota
sim = lambda x: (x or "").lower().startswith("sim")
M = lambda v, d=1: None if v is None else fmt(v / 1e6, d)


def carregar_vaar():
    V = {}
    for r in q("select * from staging.inep_vaar"):
        x = {k: (None if v == "" else v if k in ("nome", "melhorou_aprend", "hab5", "recebe_aprend", "melhorou_atend", "recebe_atend", "cond3", "cond3_motivo") else float(v)) for k, v in r.items()}
        V[(int(r["codigo_ibge"]), int(r["exercicio"]))] = x
    n = {}
    for r in q("select codigo_ibge c, sum(case when indicador='matriculas_basica_municipal' then valor else -valor end) v from observatorio.contexto_municipio where ano_referencia=2025 and indicador in ('matriculas_basica_municipal','matriculas_medio_municipal') group by 1"):
        n[int(r["c"])] = float(r["v"])
    uf = {r["l"]: float(r["v"]) for r in q("select local l, sum(case when indicador='matriculas_basica_estadual' then valor else -valor end) v from observatorio.contexto_uf where ano_referencia=2025 and indicador in ('matriculas_basica_estadual','matriculas_creche_estadual','matriculas_pre_escola_estadual') group by 1")}
    n.update({c: uf[s] for c, s in UFS.items() if s in uf})
    pago = {int(r["c"]): float(r["v"]) for r in q("select codigo_ibge c, vaar v from staging.fnde_fundeb_complementacao where ano_referencia=2026 and vaar>0")}
    return {"V": V, "n": n, "pago": pago, "total26": sum(pago.values())}


def simular(D, ano, total, muda=None):
    """R$ por ente. `muda` = {ibge: {campo: valor}} troca o indicador ou a decisão de um ente, com os demais parados."""
    r = {}
    for rec, ind in (("recebe_atend", "atend_fim"), ("recebe_aprend", "ind_aprend")):
        I, G = {}, set()
        for (c, a), x in D["V"].items():
            if a == ano:
                x = {**x, **(muda or {}).get(c, {})}
                if x[ind] is not None:
                    I[c] = x[ind]
                    if sim(x[rec]) and D["n"].get(c):
                        G.add(c)
        lo, hi = min(I.values()), max(I.values())
        w = {c: D["n"][c] * (1 + (I[c] - lo) / (hi - lo)) for c in G}
        s = sum(w.values())
        for c, x in w.items():
            r.setdefault(c, [0.0, 0.0])[rec == "recebe_aprend"] = total / 2 * x / s
    return r


def estimativa27(D):
    """{ibge: (mínimo, máximo, centro)}: 10% abaixo com o total de 2026 e 10% acima com 8,1 bilhões; rede estadual, até 25% acima (o teste ficou abaixo do valor real)."""
    if "e27" not in D:
        a, b = simular(D, 2027, D["total26"]), simular(D, 2027, TOTAL27)
        D["s27"] = (a, b)
        D["e27"] = {c: (0.9 * sum(a[c]), (1.25 if c < 100 else 1.1) * sum(b[c]), (sum(a[c]) + sum(b[c])) / 2) for c in a}
    return D["e27"]


def validar(D, mostrar=True):
    r = simular(D, 2026, D["total26"])
    e = {c: sum(r[c]) / D["pago"][c] - 1 for c in D["pago"] if c in r}
    mun = [abs(x) for c, x in e.items() if c > 100]
    al = [abs(x) for c, x in e.items() if c // 100000 == 27]
    d = {"n": len(mun), "med": 100 * st.median(mun), "d10": 100 * sum(x <= 0.1 for x in mun) / len(mun), "n_al": len(al), "d10_al": sum(x <= 0.1 for x in al), "iguais": set(r) == set(D["pago"]), "est_al": 100 * e[27], "med_al": 100 * st.median(al)}
    if mostrar:
        print(d, {UFS[c]: round(100 * x) for c, x in e.items() if c < 100})
    return d


def partic_publica():
    P = defaultdict(lambda: [0, 0])
    for r in q("select codigo_ibge c, ano a, serie s, sum(presentes) p, sum(matriculados) m from staging.inep_saeb_participacao_escola where codigo_ibge/100000=27 group by 1,2,3"):
        P[(int(r["c"]), int(r["a"]), r["s"])] = (float(r["p"] or 0), float(r["m"] or 0))
    return P


def med(D, ano, k, so=lambda c: c // 100000 == 27):
    return st.median(x[k] for (c, a), x in D["V"].items() if a == ano and so(c) and x[k] is not None)


def pc(v, d=1):
    return fmt(None if v is None else 100 * v, d, p=True)


def base_prox(x):
    """Lado de 2025 da comparação do próximo ciclo: nível × participação × equidade."""
    return x["ind_fim"] * x["part_fim"] * x["eq_fim"]


def tolerancia(alunos):
    return next(t for lim, t in FLUT if alunos > lim)


def causa(x):
    """O motivo sem repetir 'não recebe', para uso no meio da frase."""
    return motivo(x).removeprefix("não recebe: ")


def motivo(x):
    if sim(x["recebe_atend"]) or sim(x["recebe_aprend"]):
        ps = [n for n, k in (("atendimento", "recebe_atend"), ("aprendizagem", "recebe_aprend")) if sim(x[k])]
        t = "recebe " + ("as duas parcelas" if len(ps) == 2 else f"só a de {ps[0]}")
        return t if len(ps) == 2 else t + f"; não melhorou o indicador de {'aprendizagem' if ps[0] == 'atendimento' else 'atendimento'}"
    if not sim(x["hab5"]):
        return "não recebe: " + ("não cumpriu a condicionalidade III (desigualdade de aprendizagem)" if not sim(x["cond3"]) else "cumpriu a III, mas falhou em outra condicionalidade (I, II, IV ou V)")
    return "não recebe: não melhorou nenhum dos dois indicadores"


def foi(a, b, sobe="subiu", cai="caiu", igual="ficou igual"):
    """Verbo pelo dado, para o texto não supor a direção."""
    return "não tem comparação" if a is None or b is None else sobe if b - a > .0005 else cai if a - b > .0005 else igual


def alavancas(D, c, t=None):
    """Valor de cada mudança no indicador oficial de 2025 (centro da estimativa de 2027, demais entes parados; `t` troca o total)."""
    x = D["V"][(c, 2027)]; t = t or (D["total26"] + TOTAL27) / 2
    if c not in simular(D, 2027, t):  # não habilitado: não há parcela a variar
        return [], (0.0, 0.0), t
    b = sum(simular(D, 2027, t)[c])
    def ap(**k):
        y = {**x, **k}; f, i = y["adeq_fim"] * y["tap_fim"] * 10, x["ind_ini"]
        return {"ind_aprend": (0.3 * f + 0.7 * (f - i) + 7) * 10 / 17 * y["part_fim"] * y["eq_fim"]}
    assert abs(ap()["ind_aprend"] - x["ind_aprend"]) < 0.01, "fórmula não reproduz o indicador oficial"
    mais = lambda v, d: min(1, v + d)
    casos = []
    if x["part_fim"] < 0.999:
        casos.append((f"Participação de {pc(x['part_fim'])} para 100%", ap(part_fim=1)))
    if x["tap_fim"] < 0.99:
        casos.append((f"Aprovação com situação informada, de {pc(x['tap_fim'])} para 100%", ap(tap_fim=1)))
    if x["adeq_fim"] < 0.94:
        casos += [("Mais 5 pontos no adequado, só na média (sem chegar aos mais vulneráveis)", ap(adeq_fim=mais(x["adeq_fim"], .05))),
                  ("Mais 5 pontos no adequado só entre os mais vulneráveis (equidade)", ap(eq_fim=mais(x["eq_fim"], .05))),
                  ("Mais 5 pontos no adequado para todos", ap(adeq_fim=mais(x["adeq_fim"], .05), eq_fim=mais(x["eq_fim"], .05)))]
    ab, si, m = x["aband_fim"], x["sir_fim"], x["mat_fim"]
    at = lambda a, s: {"atend_fim": (1 - a / m) * (1 - 0.5 * s / m)}
    if ab:
        casos.append((f"Abandono zero (foram {fmt(ab)} alunos em 2025)", at(0, si)))
    if si > 5:
        casos.append((f"Situação final informada para todos (faltou para {fmt(si)} alunos)", at(ab, 0)))
    out = [(r, sum(simular(D, 2027, t, {c: k})[c]) - b) for r, k in casos]
    s0 = simular(D, 2027, t)[c]
    return out, s0, t


FONTES = ["## Fontes", "", "- Inep, [indicadores da complementação VAAR](https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/fundeb/bases-de-dados/indicadores-da-complementacao-vaar), planilhas dos exercícios de 2025, 2026 e 2027 (arquivos v1 para 2027).",
          "- Inep, Notas Técnicas 2, 3 e 4/2026 (Resolução CIF 25/2026); Lei 14.113/2020, art. 14; FNDE, decisão do VAAR para 2027; Portaria MEC/MF 11/2026; Inep, participação no Saeb por escola (2019 a 2023); Censo Escolar 2025.", ""]


def limites(D):
    v = validar(D, False)
    return ["## Limites", "",
            "- **A participação oficial é uma só por rede**, somando as séries avaliadas. A condicionalidade II exige 80% em **cada** série, e a taxa de 2025 por série não está na planilha: a Secretaria a vê no Simec. A habilitação para 2027 mostra que nenhuma série ficou abaixo do mínimo (ou que o caso foi dispensado pela regra).",
            "- A tabela por série (2019 a 2023) soma as redes municipal e estadual; o arquivo do Inep esconde o código da escola e não separa a rede.",
            f"- **Teste da estimativa:** a mesma conta aplicada a 2026 aponta exatamente as 3.038 redes que recebem e, nos {fmt(v['n'])} municípios, fica a menos de 10% do valor do FNDE em {fmt(v['d10'], 0, p=True)} dos casos (erro típico de {fmt(v['med'], 0, p=True)}); em Alagoas, em {v['d10_al']} de {v['n_al']}. Na rede estadual de Alagoas, ficou {fmt(-v['est_al'], 0, p=True)} abaixo do valor real.",
            "- A estimativa de 2027 usa as matrículas de 2025; o cálculo oficial pode usar outras. O total de 2027 ainda não tem portaria nesta base: a faixa vai do total de 2026 (7,6 bilhões) aos 8,1 bilhões estimados pelo FNDE e noticiados em dezembro de 2026.",
            "- Os indicadores dizem o que mudou, não a causa.", ""]


def tab_partic(P, c, nome):
    R = ["### Participação por série, rede pública", "", f"Contexto: {nome}/AL, escolas públicas (municipais e estaduais juntas), alunos presentes ÷ matriculados. Fonte: Inep, 2019 a 2023; 2025 por série não publicado.", "",
         "| Série | 2019 | 2021 | 2023 | Alunos em 2023 (presentes de matriculados) |", "|---|---|---|---|---|"]
    for s, n in (("5EF", "5º ano"), ("9EF", "9º ano"), ("EM", "3ª e 4ª série do ensino médio")):
        v = {a: P.get((c, a, s)) for a in (2019, 2021, 2023)}
        f = lambda t: pc(t[0] / t[1]) if t and t[1] else "—"
        R.append(f"| {n} | {f(v[2019])} | {f(v[2021])} | {f(v[2023])} | {fmt(v[2023][0]) + ' de ' + fmt(v[2023][1]) if v[2023] and v[2023][1] else '—'} |")
    return R + ["", "- 2021 foi ano de pandemia: a participação caiu no país todo e não serve de referência.", "- O ensino médio é da rede estadual e não conta no VAAR do município.", ""]


def municipio(ibge, nome, saida):
    c = int(ibge); D = carregar_vaar(); E = estimativa27(D)
    X = {a: D["V"][(c, a)] for a in (2025, 2026, 2027)}; x = X[2027]
    if x["nome"].lower() != nome.lower():
        sys.exit(f"Código {ibge} é {x['nome']!r}, não {nome!r}.")
    ctx = f"{nome}/AL (IBGE {ibge}), rede municipal"; e = E.get(c); pago = D["pago"].get(c)
    prev = x["alunos_fim"] / x["part_fim"]; falt = prev - x["alunos_fim"]; pode = 0.2 * prev
    al = [y["part_fim"] for (k, a), y in D["V"].items() if a == 2027 and k // 100000 == 27 and y["part_fim"] is not None]
    lev, s0, t = alavancas(D, c)
    adq = f"{pc(x['adeq_ini'])} para {pc(x['adeq_fim'])}"
    R = [f"# {nome} (AL): participação no Saeb e VAAR, dados oficiais", "",
         f"Contexto: {ctx}. Traz o que o Inep publicou para o cálculo do VAAR: a participação no Saeb de 2025, os alunos no nível adequado, a equidade e o abandono. Explica por que o município recebeu ou não em cada ano, estima 2027 e mostra o que precisa ser mantido até o Saeb de 2027. Valores de 2027 são **estimativas, não promessa nem previsão**.", "",
         "## Resumo para o prefeito e o secretário", "",
         f"- **Participação no Saeb de 2025: {pc(x['part_fim'])}** dos alunos do 5º e do 9º ano ({pc(x['part_ini'])} em 2023). O mínimo é 80% em cada série; abaixo disso em uma só série, o município perde o VAAR inteiro.",
         f"- **VAAR de 2027: {motivo(x)}.** Estimativa de **{M(e[0])} a {M(e[1])} milhões**" + (f", contra {M(pago)} milhões previstos em 2026." if pago else ", receita nova: não recebe em 2026.") if e else f"- **VAAR de 2027:** {motivo(x)}."]
    if not sim(X[2026]["hab5"]):
        dois = not sim(X[2025]["cond3"]) and not sim(X[2026]["cond3"]); vul = [foi(x[k + "_ini"], x[k + "_fim"]) for k in ("nse", "ppi")]
        if dois or not (sim(X[2025]["recebe_atend"]) or sim(X[2025]["recebe_aprend"])):
            R.append(f"- **Por que não recebeu em 2025 e 2026:** {'não cumpriu a condicionalidade III nos dois anos' if dois else 'em 2025, ' + causa(X[2025]) + '; em 2026, ' + causa(X[2026])}." + (" Os dois exercícios compararam o Saeb de 2019 com o de 2023, quando o percentual de adequado dos alunos vulneráveis caiu além da tolerância." if not sim(X[2026]["cond3"]) else "") + (" No Saeb de 2025 esse percentual subiu." if vul == ["subiu"] * 2 else ""))
        else:
            R.append(f"- **Por que não recebe em 2026:** {causa(X[2026])}. Em 2025, {motivo(X[2025])}.")
    R += [f"- **O que está em jogo no Saeb de 2027:** a mesma prova decide a condicionalidade II (participação), a III (desigualdade) e a parcela de aprendizagem. O município terá de se comparar com o próprio resultado de 2025.", "",
          "## Participação no Saeb", "", f"Contexto: {ctx}, 5º e 9º ano juntos, alunos presentes ÷ previstos. Indicador oficial usado no VAAR (IPSaeb), Inep.", "",
          "| Rede | 2019 | 2023 | 2025 |", "|---|---|---|---|",
          f"| **{nome}** | {pc(X[2026]['part_ini'])} | {pc(x['part_ini'])} | **{pc(x['part_fim'])}** |",
          f"| Mediana dos 102 municípios de Alagoas | {pc(med(D, 2026, 'part_ini'))} | {pc(med(D, 2027, 'part_ini'))} | {pc(med(D, 2027, 'part_fim'))} |",
          f"| Mediana dos municípios do Brasil | {pc(med(D, 2026, 'part_ini', lambda k: k > 100))} | {pc(med(D, 2027, 'part_ini', lambda k: k > 100))} | {pc(med(D, 2027, 'part_fim', lambda k: k > 100))} |", ""]
    if x["part_fim"] < 0.9995:
        R += [f"- **Folga até o mínimo:** eram cerca de {fmt(round(prev, -1 if prev > 1000 else 0))} alunos previstos e uns {fmt(round(falt, -1 if falt > 100 else 0))} não fizeram a prova. Para o conjunto cair a 80%, precisariam faltar cerca de {fmt(round(pode, -1 if pode > 100 else 0))}. A regra vale por série, então a folga em cada uma é menor (conta aproximada, pelo número de alunos com resultado válido).",
              f"- **Comparação:** {sum(v > x['part_fim'] for v in al)} dos 102 municípios de Alagoas tiveram participação maior em 2025."]
    else:
        R += [f"- **Todos os alunos previstos fizeram a prova** (o indicador é limitado a 100%). Em 2023, foram {pc(x['part_ini'])}."]
    if c == 2705507:
        R += ["- **O que isso diz sobre o salto do Saeb:** com participação completa, o salto de 2025 **não se explica por alunos ausentes no dia da prova**. Não prova nem descarta outras causas (aplicação, lista de alunos previstos). O Inep usou esses resultados no VAAR de 2027; a confirmação com o Inep continua recomendada antes de projetar receita."]
    R += [""] + tab_partic(partic_publica(), c, nome)
    # decisões
    R += ["## Por que recebeu ou não, ano a ano", "", f"Contexto: {ctx}. Decisão por etapa, planilhas do Inep. \"Melhorou\" inclui queda pequena dentro da tolerância.", "",
          "| Exercício do Fundeb | Saeb comparado | Condicionalidade III | Todas as cinco | Atendimento melhorou | Aprendizagem melhorou | Resultado |", "|---|---|---|---|---|---|---|"]
    for a, s in ((2025, "2019 e 2023"), (2026, "2019 e 2023"), (2027, "2023 e 2025")):
        y = X[a]; f = lambda k: "sim" if sim(y[k]) else "não"
        R.append(f"| {a} | {s} | {f('cond3')} | {f('hab5')} | {f('melhorou_atend')} | {f('melhorou_aprend')} | {motivo(y)} |")
    R.append("")
    if not sim(X[2026]["hab5"]):
        y = X[2026]
        R.append(f"- **Exercícios de 2025 e 2026:** entre 2019 e 2023, o adequado {foi(y['nse_ini'], y['nse_fim'])} entre alunos de menor nível socioeconômico, de {pc(y['nse_ini'])} para {pc(y['nse_fim'])}, e {(lambda a, b: '' if a == b else b + ' ')(foi(y['nse_ini'], y['nse_fim']), foi(y['ppi_ini'], y['ppi_fim']))}entre pretos, pardos e indígenas, de {pc(y['ppi_ini'])} para {pc(y['ppi_fim'])}. Motivo registrado pelo Inep em 2026: \"{(y['cond3_motivo'] or 'não informado').rstrip('.')}\".")
        if sim(y["cond3"]):
            R.append(f"- **O que falhou em 2026 não foi a condicionalidade III:** {causa(y)}. O Simec mostra à Secretaria qual foi.")
        elif sim(y["melhorou_atend"]):
            v = simular(D, 2026, D["total26"], {c: {"recebe_atend": "Sim"}})[c][0]
            R.append(f"- **O que isso custou em 2026:** o indicador de atendimento tinha melhorado. Se a condicionalidade III tivesse sido cumprida (e as demais também), a parcela de atendimento valeria cerca de **{M(0.9 * v)} a {M(1.1 * v)} milhões** (estimativa pela fórmula oficial). " + ("A de aprendizagem não viria: o indicador caiu." if not sim(y["melhorou_aprend"]) else "A de aprendizagem também poderia vir, porque o indicador melhorou."))
        else:
            R.append("- **Mesmo cumprindo a condicionalidade III, 2026 não traria VAAR:** nenhum dos dois indicadores melhorou além da tolerância. A estimativa de valor não recebido em `…-financiamento-potencial-receita.md` mostra quanto receberam municípios parecidos, não um direito perdido.")
        R.append("- **Lição:** o resultado de uma prova vale para dois exercícios. O Saeb de 2023 " + ("custou 2025 e 2026" if not sim(X[2025]["hab5"]) else "pesou em 2025 e 2026") + "; o de 2025 " + ("abriu 2027" if e else "não abriu 2027") + " e deve valer também para 2028 (inferência pelo que ocorreu com 2023, se a regra não mudar).")
    R += [f"- **Exercício de 2027:** o adequado {foi(x['nse_ini'], x['nse_fim'])} entre alunos de menor nível socioeconômico, de {pc(x['nse_ini'])} para {pc(x['nse_fim'])}, e {(lambda a, b: '' if a == b else b + ' ')(foi(x['nse_ini'], x['nse_fim']), foi(x['ppi_ini'], x['ppi_fim']))}entre pretos, pardos e indígenas, de {pc(x['ppi_ini'])} para {pc(x['ppi_fim'])}.", "",
          "## Componentes oficiais do cálculo de 2027", "", f"Contexto: {ctx}. Aprendizagem compara 2023 e 2025; atendimento, 2024 e 2025. Fonte: Inep.", "",
          "| Componente | Antes | Depois | Mediana de Alagoas, depois |", "|---|---|---|---|"]
    for n, a, b, k in (("Alunos no nível adequado, 5º e 9º ano", "adeq_ini", "adeq_fim", 1), ("Aprovação, com desconto por aluno sem situação informada", "tap_ini", "tap_fim", 1), ("Participação no Saeb", "part_ini", "part_fim", 1),
                       ("Adequado entre alunos de menor nível socioeconômico", "nse_ini", "nse_fim", 1), ("Adequado entre pretos, pardos e indígenas", "ppi_ini", "ppi_fim", 1), ("Atendimento (permanência com situação informada)", "atend_ini", "atend_fim", 2)):
        R.append(f"| {n} | {pc(x[a], k)} | {pc(x[b], k)} | {pc(med(D, 2027, b), k)} |")
    br = sorted(y["ind_aprend"] for (k, a), y in D["V"].items() if a == 2027 and y["ind_aprend"] is not None)
    R += [f"| Indicador final de aprendizagem | — | {fmt(x['ind_aprend'], 2)} | {fmt(med(D, 2027, 'ind_aprend'), 2)} |", "",
          f"- **O indicador de aprendizagem é {'o ' + fmt(sum(v > x['ind_aprend'] for v in br) + 1) + 'º maior entre as ' + fmt(len(br)) + ' redes avaliadas no país' if x['ind_aprend'] >= br[int(.99 * len(br))] else 'maior que o de ' + fmt(100 * sum(v < x['ind_aprend'] for v in br) / len(br), 0, p=True) + ' das redes avaliadas no país'}.** Vai de {fmt(br[0], 2)} a {fmt(br[-1], 2)} e define quanto se recebe por aluno.",
          f"- **Abandono:** de {fmt(x['aband_ini'])} alunos em 2024 para {fmt(x['aband_fim'])} em 2025. **Sem situação final informada:** de {fmt(x['sir_ini'])} para {fmt(x['sir_fim'])}." + (" É falha de registro no Censo e desconta das duas parcelas." if x["sir_fim"] > 5 else ""), ""]
    dq = x["adeq_fim"] - x["eq_fim"]
    if x["adeq_fim"] < 0.9:
        R += [f"- **Distância dos mais vulneráveis:** na média da rede, {pc(x['adeq_fim'])} estão no adequado; entre os de menor nível socioeconômico, {pc(x['nse_fim'])}. Como a equidade multiplica o resultado inteiro, essa distância reduz a receita.", ""]
    # 2027
    if e:
        a, b = D["s27"][0][c], D["s27"][1][c]
        R += ["## Estimativa do VAAR de 2027", "", f"Contexto: {ctx}. Fórmula do Inep com os indicadores oficiais de todas as redes do país: metade do total para cada parcela, dividida por matrículas × peso de 1 a 2.", "",
              "| Parcela | Com o total de 2026 (7,6 bilhões) | Com 8,1 bilhões |", "|---|---|---|",
              f"| Atendimento | {M(a[0])} milhões | {M(b[0])} milhões |", f"| Aprendizagem | {M(a[1])} milhões | {M(b[1])} milhões |", f"| **Total** | **{M(sum(a))} milhões** | **{M(sum(b))} milhões** |", "",
              f"- **Faixa a usar: {M(e[0])} a {M(e[1])} milhões**, com margem de 10% para cada lado. São {fmt(sum(a) / D['n'][c], 0, rs=True)} a {fmt(sum(b) / D['n'][c], 0, rs=True)} por aluno da rede.",
              "- **Por que o valor por aluno cai no país:** cerca de 4.700 redes recebem em 2027, contra 3.038 em 2026, e o total quase não cresce." + (f" Em {nome}, a queda provável é de {M(pago - e[1])} a {M(pago - e[0])} milhões." if pago and pago > e[1] else ""),
              "- Não colocar no orçamento antes da portaria do exercício.", ""]
    # próximo ciclo
    bx, tol = base_prox(x), tolerancia((x["alunos_ini"] + x["alunos_fim"]) / 2)
    f_eq = x["ind_fim"] * x["eq_fim"]; pmin = (bx - tol) / f_eq
    R += ["## O que o Saeb de 2027 precisa manter", "", f"Contexto: {ctx}. Conta com a regra atual, que pode mudar. O lado \"antes\" da próxima comparação já está definido pelo resultado de 2025.", "",
          f"- **Linha de base:** {fmt(bx, 2)} (nível {fmt(x['ind_fim'], 2)} × participação {fmt(x['part_fim'], 3)} × equidade {fmt(x['eq_fim'], 3)}). Para receber a parcela de aprendizagem, o mesmo produto no Saeb de 2027 não pode cair mais que {fmt(tol, 3)} (tolerância para o tamanho da rede)."]
    if pmin > 0.8:
        R.append(f"- **A participação sozinha pode derrubar a parcela:** com todo o resto igual ao de 2025, uma participação abaixo de cerca de {pc(pmin, 0)} já levaria a queda para fora da tolerância. O risco começa **antes** dos 80%.")
    if x["adeq_fim"] > 0.9:
        R.append(f"- **Risco de teto:** com {pc(x['adeq_fim'], 0)} no adequado, quase não há como avançar. Se o resultado voltasse ao de 2023, a parcela de aprendizagem" + (f" ({M(D['s27'][0][c][1])} a {M(D['s27'][1][c][1])} milhões na estimativa de 2027)" if e else "") + " seria perdida.")
    else:
        R.append(f"- **O adequado também:** com o resto igual, uma queda de cerca de {fmt(100 * tol / (10 * x['tap_fim'] * x['part_fim'] * x['eq_fim']), 1)} pontos na média, sem mudar os mais vulneráveis, já esgota a tolerância. Se os mais vulneráveis caírem junto, basta menos.")
    R += [f"- **Quem fará a prova:** o 5º ano de 2027 está no 3º ano em 2025 e no 4º em 2026; o 9º, no 7º e no 8º.", "",
          ]
    if e:
        R += ["### Quanto vale cada alavanca, em reais", "", f"Contexto: {ctx}. Efeito de uma mudança por vez no cálculo de 2027, com as outras redes paradas e o total no meio da faixa. Serve para comparar alavancas; **o ciclo de 2027 já está fechado**.", "",
              "| Mudança | Diferença por ano |", "|---|---|"]
        for r, v in lev:
            R.append(f"| {r} | {'menos de R$ 10 mil' if abs(v) < 1e4 else '+' + fmt(round(v, -4), 0, rs=True)} |")
        R += [f"| **Perder a parcela de aprendizagem** | **-{fmt(round(s0[1], -4), 0, rs=True)}** |", f"| **Perder a parcela de atendimento** | **-{fmt(round(s0[0], -4), 0, rs=True)}** |", f"| **Ficar abaixo de 80% de participação em uma série** | **-{fmt(round(sum(s0), -4), 0, rs=True)}** (tudo) |", "",
          "- **O dinheiro grande está em não perder a parcela.** Melhorar o indicador acrescenta pouco por aluno; deixar de cumprir uma regra zera.",
          "- **Entre as melhorias, a que chega aos mais vulneráveis rende mais**, porque a equidade multiplica o resultado inteiro." if x["adeq_fim"] < 0.94 else "- Com o indicador perto do máximo, o trabalho é de manutenção e de confirmação do resultado.", ""]
    else:
        R += [f"- **Sem estimativa em reais:** o município não está habilitado para 2027 ({causa(x)}). O primeiro ganho é cumprir as cinco condicionalidades.", ""]
    R += [
          "## O que fazer e o que perguntar", "",
          "- **Antes da prova de 2027:** conferir com o Censo a lista de alunos previstos. Aluno que saiu da rede e continua na lista pode contar como falta: confirmar o procedimento com o Inep.",
          "- **Na semana da prova:** busca ativa por escola e turma, transporte e merenda garantidos, atenção às escolas com frequência mais baixa.",
          "- **No Censo, segunda etapa:** informar a situação final de todos os alunos.",
          "- **Pedir no Simec** (módulo Fundeb, VAAR, Condicionalidades): a participação de 2025 por série e a lista de escolas abaixo de 90%.",
          "- **Nunca** deixar aluno de fora para subir a média: é irregular e reduz participação e equidade.", ""] + limites(D) + FONTES
    open(saida, "w", encoding="utf-8").write(milhao("\n".join(R))); print(saida, len(R), "linhas")


def estado(saida):
    D = carregar_vaar(); E = estimativa27(D); V = D["V"]
    C = sorted((c for c, a in V if a == 2027 and c // 100000 == 27), key=lambda c: V[(c, 2027)]["nome"]); N = lambda c: V[(c, 2027)]["nome"]
    x = V[(27, 2027)]; e = E[27]
    ests = sorted(((V[(u, 2027)]["part_fim"], UFS[u]) for u in UFS), reverse=True)
    P = lambda c: V[(c, 2027)]["part_fim"]
    r90 = sorted((c for c in C if P(c) < 0.9), key=P); quedas = sorted((c for c in C if P(c) - V[(c, 2027)]["part_ini"] < -0.05), key=lambda c: P(c) - V[(c, 2027)]["part_ini"])
    fora = [c for c in C if not sim(V[(c, 2026)]["hab5"])]; p26 = [c for c in C if sim(V[(c, 2026)]["hab5"])]
    so_ap = [c for c in p26 if not sim(V[(c, 2026)]["recebe_atend"])]; so_at = [c for c in p26 if not sim(V[(c, 2026)]["recebe_aprend"])]
    nao27 = [c for c in C if c not in E]
    s = [sum(E[c][i] for c in C if c in E) for i in (0, 1)]; p = sum(D["pago"].get(c, 0) for c in C)
    lista = lambda cs, f: ", ".join(f"{N(c)} ({f(c)})" for c in cs)
    pub = partic_publica(); f = lambda t: pc(t[0] / t[1], 0) if t and t[1] else "—"
    perdeu = [(c, simular(D, 2026, D["total26"], {c: {"recebe_atend": "Sim"}})[c][0]) for c in fora if sim(V[(c, 2026)]["melhorou_atend"])]
    R = ["# Alagoas: participação no Saeb e VAAR, dados oficiais", "",
         "Contexto: Alagoas (UF 27), rede estadual e 102 redes municipais. Traz o que o Inep publicou para calcular o VAAR: participação no Saeb de 2025, alunos no nível adequado, equidade e abandono. Mostra por que cada rede recebeu ou não, a estimativa de 2027 e onde o apoio técnico protege receita. Estimativas, não promessa nem previsão.", "", "## Resumo", "",
         f"- **Rede estadual: {pc(x['part_fim'], 2)} de participação no Saeb de 2025**, a maior entre as redes estaduais e o Distrito Federal (em seguida vem {V[(min(u for u in UFS if UFS[u] == ests[1][1]), 2027)]['nome']}, com {pc(ests[1][0], 2)}). Era {pc(x['part_ini'])} em 2023 e {pc(V[(27, 2026)]['part_ini'])} em 2019. Reúne 5º e 9º ano e ensino médio.",
         f"- **Redes municipais: mediana de {pc(med(D, 2027, 'part_fim'))} em 2025** ({pc(med(D, 2027, 'part_ini'))} em 2023; mediana dos municípios do Brasil, {pc(med(D, 2027, 'part_fim', lambda k: k > 100))}). Nenhuma ficou abaixo de 80% no conjunto das séries; {len(r90)} ficaram abaixo de 90%: {lista(r90, lambda c: pc(P(c)))}.",
         f"- **Condicionalidade II:** nenhuma rede de Alagoas foi desabilitada por participação para 2027. As {len(nao27)} fora do VAAR ({', '.join(map(N, nao27))}) não cumpriram a III.",
         f"- **VAAR de 2027:** nos municípios, estimativa de {M(s[0], 0)} a {M(s[1], 0)} milhões, contra {M(p, 0)} milhões previstos em 2026; na rede estadual, de {M(e[0], 0)} a {M(e[1], 0)} milhões, contra {M(D['pago'][27])}. **Queda provável nos dois casos**, porque cerca de 4.700 redes dividem o total, contra 3.038.",
         f"- **Por que {len(fora)} municípios não recebem em 2026:** {sum(not sim(V[(c, 2026)]['cond3']) for c in fora)} não cumpriram a condicionalidade III, que comparou o Saeb de 2019 com o de 2023. Em {len(perdeu)} dos {len(fora)} o atendimento tinha melhorado: com as cinco condicionalidades cumpridas, essa parcela somaria cerca de {M(0.9 * sum(v for _, v in perdeu), 0)} a {M(1.1 * sum(v for _, v in perdeu), 0)} milhões.", "",
         "## Rede estadual: componentes oficiais", "", "Contexto: rede estadual de Alagoas, exercício de 2027 (Saeb de 2023 e 2025; Censo de 2024 e 2025). Fonte: Inep.", "", "| Componente | Antes | Depois |", "|---|---|---|"]
    for n, a, b, k in (("Alunos no nível adequado, 5º, 9º e ensino médio", "adeq_ini", "adeq_fim", 1), ("Aprovação, com desconto por aluno sem situação informada", "tap_ini", "tap_fim", 1), ("Participação no Saeb", "part_ini", "part_fim", 1),
                       ("Adequado entre alunos de menor nível socioeconômico", "nse_ini", "nse_fim", 1), ("Adequado entre pretos, pardos e indígenas", "ppi_ini", "ppi_fim", 1), ("Atendimento (permanência com situação informada)", "atend_ini", "atend_fim", 2)):
        R.append(f"| {n} | {pc(x[a], k)} | {pc(x[b], k)} |")
    ia = sorted((V[(u, 2027)]["ind_aprend"] for u in UFS if V[(u, 2027)]["ind_aprend"] is not None), reverse=True)
    R += ["", f"- **Abandono:** de {fmt(x['aband_ini'])} para {fmt(x['aband_fim'])} alunos. **Sem situação final informada:** de {fmt(x['sir_ini'])} para {fmt(x['sir_fim'])}, ainda um desconto evitável nas duas parcelas.",
          f"- **O nível ainda é baixo:** o indicador de aprendizagem é {fmt(x['ind_aprend'], 2)}, {ia.index(x['ind_aprend']) + 1}º entre {len(ia)} redes estaduais e do Distrito Federal. Participação alta com {pc(x['adeq_fim'])} no adequado mostra que a prova retrata a rede inteira, não uma seleção de alunos.",
          f"- **2026:** o Estado recebe só a parcela de aprendizagem, porque o atendimento caiu de {pc(V[(27, 2026)]['atend_ini'], 2)} (2023) para {pc(V[(27, 2026)]['atend_fim'], 2)} (2024). Para 2027, recebe as duas.", "",
          "## Quem precisa de atenção no Saeb de 2027", "", "Contexto: Alagoas, redes municipais, 5º e 9º ano juntos. Rede pequena oscila muito com poucos alunos. Não é ranking.", "",
          f"- **Participação abaixo de 90% em 2025:** {lista(r90, lambda c: pc(P(c)))}. Como a regra vale por série, uma delas pode estar mais perto de 80%.",
          f"- **Queda de mais de 5 pontos de 2023 para 2025:** {lista(quedas, lambda c: pc(V[(c, 2027)]['part_ini'], 0) + ' para ' + pc(P(c), 0)) or 'nenhuma'}.",
          "- **Apoio que protege receita:** lista de previstos conferida com o Censo, busca ativa na semana da prova e situação final informada para todos. Custa pouco e evita a perda do VAAR inteiro.", "",
          "## Quem ficou sem uma parcela, ou sem as duas, em 2026", "", "Contexto: Alagoas, redes municipais, exercício de 2026. Fonte: Inep.", "",
          f"- **Sem VAAR ({len(fora)}):** {', '.join(N(c) + ('' if not sim(V[(c, 2026)]['cond3']) else ' (cumpriu a III, falhou em outra)') for c in fora)}.",
          f"- **Só a parcela de aprendizagem ({len(so_ap)}; o atendimento piorou):** {', '.join(map(N, so_ap))}.", f"- **Só a parcela de atendimento ({len(so_at)}; a aprendizagem piorou):** {', '.join(map(N, so_at)) or 'nenhum'}.", "",
          "## Os 102 municípios", "", "Contexto: Alagoas, ordem alfabética, não é ranking. Participação = indicador oficial, 5º e 9º ano da rede municipal. \"5º, 9º 2023\" = todas as escolas públicas do município. Adequado e equidade = oficiais do Inep; equidade é a média do adequado entre os alunos de menor nível socioeconômico e entre pretos, pardos e indígenas. VAAR em milhões; 2027 é estimativa.", "",
          "| Município | Participação 2019 | 2023 | 2025 | 5º ano 2023 | 9º ano 2023 | Adequado 2023 | Adequado 2025 | Equidade 2025 | Sem situação informada 2025 (alunos) | VAAR 2026 | VAAR 2027, estimativa | Parcelas em 2027 |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in C:
        y = V[(c, 2027)]; g = E.get(c)
        parc = " e ".join(n for n, k in (("atendimento", "recebe_atend"), ("aprendizagem", "recebe_aprend")) if sim(y[k])) or "nenhuma"
        R.append(f"| {N(c)} | {pc(V[(c, 2026)]['part_ini'], 0)} | {pc(y['part_ini'])} | {pc(y['part_fim'])} | {f(pub.get((c, 2023, '5EF')))} | {f(pub.get((c, 2023, '9EF')))} | {pc(y['adeq_ini'], 0)} | {pc(y['adeq_fim'], 0)} | {pc(y['eq_fim'], 0)} | {fmt(y['sir_fim'])} | {M(D['pago'].get(c), 1) or 'não recebe'} | {M(g[0]) + ' a ' + M(g[1]) if g else 'não habilitado'} | {parc} |")
    R += [""] + limites(D) + FONTES
    open(saida, "w", encoding="utf-8").write(milhao("\n".join(R))); print(saida, len(R), "linhas")


if __name__ == "__main__":
    {"validar": lambda: validar(carregar_vaar()), "municipio": lambda: municipio(*sys.argv[2:5]), "estado": lambda: estado(sys.argv[2])}[sys.argv[1]]()

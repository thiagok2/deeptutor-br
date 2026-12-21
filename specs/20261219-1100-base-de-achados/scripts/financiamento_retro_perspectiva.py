#!/usr/bin/env python3
"""Aplica as regras de conhecimento/gestor/financiamento/ a uma rede: o que ganhou e perdeu (retrospectiva) e três cenários por receita (perspectiva). Só leitura.

Uso: financiamento_retro_perspectiva.py municipio IBGE "Nome" SAIDA.md | estado SAIDA.md
Contas: matrículas do Censo × valor do Fundeb de 2026 (VAL) ou, para quem recebe VAAT, × peso do VAAT × mínimo nacional; ICMS e VAAR pelas funções de receita_por_desempenho.py e vaar_oficial.py.
"""
import statistics as st, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import financiamento_potencial as fp, fnde_repasses as fn, receita_por_desempenho as rd
from financiamento_potencial import fmt, milhao, q
from vaar_oficial import alavancas, causa, motivo, sim, simular

VMIN = rd.VAAT_MIN
VALM = {**rd.VAL, "médio integral": 9166.27, "médio parcial": 7538.05}
PV = {"creche integral": 1.9, "creche parcial": 1.6, "pré-escola integral": 1.88, "pré-escola parcial": 1.5, "anos iniciais integral": 1.5, "anos iniciais parcial": 1.0,
      "anos finais integral": 1.5, "anos finais parcial": 1.1, "médio integral": 1.52, "médio parcial": 1.25, "EJA": 1.0}
ETP = (("creche", "creche"), ("pre_escola", "pré-escola"), ("anos_iniciais", "anos iniciais"), ("anos_finais", "anos finais"), ("medio", "médio"))
tab = lambda cab, ls: fn.tab(cab, ls).rstrip("\n")


def m(v, sinal=False):
    """Reais em texto: milhões com uma casa, ou mil quando pequeno."""
    if v is None:
        return "—"
    if abs(v) < 0.95e6:
        return fmt(v / 1e3, 0, sinal=sinal) + " mil"
    return milhao(fmt(v / 1e6, 1, sinal=sinal) + " milhões")


def fx(a, b):
    """Faixa: de 2,0 a 2,6 milhões."""
    if abs(b) < 0.95e6:
        return f"de {fmt(a / 1e3)} a {m(b)}"
    return f"de {fmt(a / 1e6, 1)} a {m(b)}"


def partes(M, a):
    """{etapa jornada: matrículas} do Censo do ano a."""
    p = {}
    for k, r in ETP:
        t, i = M(k, a), M("tempo_integral_" + k, a)
        p[r + " integral"], p[r + " parcial"] = i, t - i
    p["EJA"] = M("eja", a)
    return p


valor = lambda p, vaat: sum(n * (PV[k] * VMIN if vaat else VALM[k]) for k, n in p.items())
integral = lambda p: sum(n for k, n in p.items() if k.endswith("integral"))


def cesta(M, vaat, ctx):
    P = {a: partes(M, a) for a in (2022, 2023, 2024, 2025)}
    T = {a: sum(p.values()) for a, p in P.items()}
    R = ["## Matrículas: quanto a rede ganhou e perdeu de Fundeb", "",
         f"Contexto: {ctx}, Censo Escolar. Matrículas de cada ano multiplicadas pelos **mesmos valores de 2026**, para mostrar só o efeito da mudança de alunos e de jornada. " +
         ("Como a rede recebe VAAT, cada matrícula vale o peso do VAAT × R$ 10.192." if vaat else "A rede não recebe VAAT: vale o valor por matrícula do Fundeb em Alagoas.") + " Atendimento especializado e escola do campo não entram.", "",
         tab(["Censo de", "Paga o Fundeb de", "Matrículas", "Em tempo integral", "Valor pelos preços de 2026", "Mudança sobre o ano anterior"],
             [[str(a), str(a + 1), fmt(T[a]), f"{fmt(integral(P[a]))} ({fmt(100 * integral(P[a]) / T[a], 0, p=True)})", m(valor(P[a], vaat)), m(valor(P[a], vaat) - valor(P[a - 1], vaat), True) if a > 2022 else "—"] for a in P]), ""]
    a, b = P[2023], P[2025]
    # efeito da jornada: mesmos alunos de 2025, com a proporção de integral de 2023 em cada etapa
    fic = {}
    for _, r in ETP:
        t, t0 = b[r + " integral"] + b[r + " parcial"], a[r + " integral"] + a[r + " parcial"]
        f = a[r + " integral"] / t0 if t0 else (b[r + " integral"] / t if t else 0)
        fic[r + " integral"], fic[r + " parcial"] = t * f, t * (1 - f)
    fic["EJA"] = b["EJA"]
    jor = valor(b, vaat) - valor(fic, vaat); alu = valor(fic, vaat) - valor(a, vaat)
    R += [f"- **De 2023 a 2025, o número de alunos mudou o valor em {m(alu, True)} por ano** ({fmt(T[2025] - T[2023], sinal=True)} matrículas).",
          f"- **O tempo integral mudou o valor em {m(jor, True)} por ano** ({fmt(integral(b) - integral(a), sinal=True)} matrículas integrais)."]
    det = []
    for _, r in ETP + ((None, "EJA"),):
        x, y = (a["EJA"], b["EJA"]) if r == "EJA" else (a[r + " integral"] + a[r + " parcial"], b[r + " integral"] + b[r + " parcial"])
        if x or y:
            det.append(f"{r} {fmt(x)} para {fmt(y)}")
    R += ["- **Por etapa, 2023 para 2025:** " + "; ".join(det) + ".",
          *([f"- **Fora da conta:** outras {fmt(M('basica', 2023) - T[2023])} matrículas de 2023 que o Censo soma na rede, mas não nessas etapas (sobretudo cursos profissionais). Em 2025, quase não há."] if M("basica", 2023) - T[2023] > 100 else []),
          "- O registro mostra a mudança, não a causa: queda pode ser menos nascimento, mudança para outra rede, correção de cadastro ou abandono.", ""]
    return R, P, T, alu, jor


def unidade(vaat, se):
    """Valor de uma vaga ou de um aluno a mais em integral."""
    t = fn.TX[2026]; L = {}
    for r in ("creche integral", "creche parcial", "pré-escola integral", "pré-escola parcial"):
        L["Vaga nova de " + r] = (VALM[r] + se + 200 * (t[1] if r == "pré-escola parcial" else t[0]), PV[r] * VMIN)
    for r in ("anos iniciais", "anos finais"):
        L[f"Aluno dos {r} que passa a integral"] = (VALM[r + " integral"] - VALM[r + " parcial"] + 200 * (t[0] - t[2]), (PV[r + " integral"] - PV[r + " parcial"]) * VMIN)
    return L


VEM = ["## Quando cada melhora vira dinheiro", "", "Contexto: regras atuais; de 2028 em diante é leitura nossa pelos ciclos anteriores.", "",
       tab(["O que melhorar", "Quando é medido", "Quando aparece no dinheiro"],
           [["Matrícula e tempo integral", "Censo de maio de 2027", "Fundeb de 2028"], ["Abandono e situação final", "ano letivo de 2027", "VAAR de 2029"], ["Alunos no nível adequado", "Saeb de 2027", "VAAR de 2029 e 2030"]]), ""]
VEM_M = [["Alfabetização no 2º ano", "Saveal de 2027", "ICMS de 2029"], ["Ideb de 2025, já conhecido", "apuração de 2027", "ICMS de 2028"], ["Ideb de 2027", "apuração de 2029", "ICMS de 2030"]]


def licao(c, D, vaat, parte, va, hab):
    """Leitura automática para rede sem texto próprio: só o que os números mostram."""
    f = ["a rede recebe VAAT, então cada matrícula vale mais e perder aluno pesa mais" if vaat else "a rede não recebe VAAT, então o Fundeb segue o valor comum por matrícula de Alagoas"]
    d = parte[2027] / parte[2026] - 1
    f.append("no ICMS, a parte do município " + (f"{'sobe' if d > 0 else 'cai'} {fmt(100 * abs(d), 0, p=True)} em 2027, porque o índice mudou em relação ao dos outros" if abs(d) >= .01 else "fica estável em 2027"))
    f.append("no VAAR, " + ("recebeu em 2026: o ganho maior é não perder a parcela" if va[2026] and hab else "recebeu em 2026 e não está habilitada para 2027: voltar a cumprir todas as condições é o primeiro passo" if va[2026] else "ficou sem receber em 2026: cumprir todas as condições é o primeiro passo"))
    return "; ".join(f) + "."


def municipio(c, nome, saida):
    F, N, D = fp.carregar(), fn.carregar(), rd.carregar()
    assert D["nome"][c] == nome, f"{c} é {D['nome'][c]}, não {nome}"
    ctx = f"{nome}/AL (IBGE {c}), rede municipal"
    M = lambda k, a: N["M"].get((c, a, k), 0)
    fb = D["fb"][c]; vaat = bool(fb.get("vaat")); se = N["V"][c, 2026, "se"] / M("basica", 2025)
    nom = lambda k, a: (lambda v: None if v is None else v / F["defl"][a])(fp.g(F, c, a, k))
    # ---- ICMS: parte do índice por ano
    S = {a: sum(D["iq"][a].values()) for a in (2025, 2026, 2027)}; parte = {a: D["iq"][a][c] / S[a] for a in S}
    B = D["bolo"]; ic = {2025: .15 * B * parte[2025], 2026: .18 * B * parte[2026], 2027: .18 * B * parte[2027]}
    regra, mov = (.18 - .15) * B * parte[2025], .18 * B * (parte[2026] - parte[2025])
    # ---- VAAR
    V = D["ofic"]["V"]; e27 = D["e27"].get(c); lev, s0, _ = alavancas(D["ofic"], c)
    va = {a: D["vaar"].get(c, {}).get(a) for a in (2023, 2024, 2025)}; va[2026] = fb.get("vaar") or None
    ces, P, T, alu, jor = cesta(M, vaat, ctx)
    p25 = P[2025]
    # ---- cenários
    vs = sorted(D["iq"][2027].values()); q3 = st.quantiles(vs, n=4)[2]; hoje = D["iq"][2027][c]
    alvo, rot = (q3, f"índice de {fmt(hoje, 2)} para {fmt(q3, 2)}, onde começa o quarto de cima dos municípios") if hoje < q3 else (hoje + .05, f"índice de {fmt(hoje, 2)} para {fmt(hoje + .05, 2)} (já está no quarto de cima)")
    ic_up, ic_dn = rd.ganho(D, c, alvo), rd.ganho(D, c, hoje - .05)
    lv5 = next((v for r, v in lev if r.endswith("para todos")), None)
    pop03 = D["m"][c][("populacao_faixa_0_a_3_anos", 2022)]; vagas = round(.05 * pop03); U = unidade(vaat, se); i = 1 if vaat else 0
    cr = vagas * U["Vaga nova de creche integral"][i]
    meno = .05 * (valor(p25, vaat) + (0 if vaat else T[2025] * se + sum(fn.esperado(N, c, 2026).values())))
    share = integral(p25) / T[2025]; falta = max(0, .35 * T[2025] - integral(p25))
    pi, pf = p25["anos iniciais parcial"], p25["anos finais parcial"]
    med = (pi * U["Aluno dos anos iniciais que passa a integral"][i] + pf * U["Aluno dos anos finais que passa a integral"][i]) / (pi + pf) if pi + pf else 0
    n_int = round(falta) if falta else round(.1 * (pi + pf)); gi = n_int * med
    int_rot = f"de {fmt(100 * share, 0, p=True)} para 35% dos alunos ({fmt(n_int)} a mais)" if falta else f"já tem {fmt(100 * share, 0, p=True)}; mais {fmt(n_int)} alunos (10% dos parciais do fundamental)"
    ult = max(a for a in range(2022, 2026) if nom("fundeb", a)); rec = nom("fundeb", ult) + (nom("compl", ult) or 0)
    tot26 = sum(fb.get(k) or 0 for k in ("vaaf", "vaat", "vaar"))
    recebia = bool(va[2026])
    O = [f"# {nome} (AL): financiamento da educação, retrospectiva e perspectivas de aumento", "",
         f"Contexto: {ctx}. Aplica as regras de financiamento aos números da rede: o que ganhou, o que perdeu, por quê, e quanto cada melhora pode render. As regras estão na base de financiamento (guia geral, Fundeb, VAAR, ICMS educacional e repasses do FNDE). Perspectivas são **estimativas, não promessa nem previsão**.", "",
         "## Resumo: de onde veio e de onde pode vir mais dinheiro", "",
         f"- **Maior efeito recente das matrículas:** de 2023 a 2025, a mudança no número de alunos vale {m(alu, True)} por ano, e a mudança no tempo integral, {m(jor, True)}. É o efeito calculado a preços de 2026; o Fundeb recebido subiu no período porque o valor por aluno também subiu.",
         (f"- **VAAR:** recebe {m(va[2026])} em 2026; a estimativa para 2027 é {fx(e27[0], e27[1])}, " + ("**menor mesmo sem piorar**, porque mais redes dividem o total." if e27[1] < va[2026] else "com o total dividido por mais redes.") if recebia and e27 else f"- **VAAR:** não recebe em 2026. Está habilitado para 2027, com estimativa {fx(e27[0], e27[1])} de **receita nova**." if e27 else f"- **VAAR:** {'recebe ' + m(va[2026]) if recebia else 'não recebe'} em 2026 e **não está habilitado para 2027**: {causa(V[(c, 2027)])}."),
         f"- **ICMS educacional:** cerca de {m(ic[2027])} por ano pelo índice de 2027. {'Subir' if hoje < q3 else 'Mais 0,05 no índice'}{' ao quarto de cima do Estado' if hoje < q3 else ''} renderia {m(ic_up, True)} por ano.",
         f"- **Maior perspectiva ligada a vaga:** {fmt(vagas)} vagas novas de creche integral (5% das crianças de 0 a 3 anos) renderiam cerca de {m(cr, True)} por ano; o tempo integral, {m(gi, True)}: {int_rot}.",
         f"- **Obrigação nova:** 8% do Fundeb para criar matrícula em tempo integral a partir de 2027, cerca de **{m(.08 * rec)} por ano** pela receita de {ult}. É gasto obrigatório do dinheiro que já entra, **não receita nova**.",
         f"- **Risco se perder alunos:** com 5% de alunos a menos ({fmt(.05 * T[2025])}), a rede perderia cerca de {m(meno)} por ano.", "",
         "## Quanto entrou, ano a ano", "",
         f"Contexto: {ctx}. Milhões de reais, **valores da época, sem corrigir a inflação**. Fontes: Siconfi (Fundeb, complementação e ICMS), FNDE (repasses). ICMS é a cota inteira da prefeitura, não só a parte da educação. \"—\" = sem dado ou sem repasse.", ""]
    anos = (2022, 2023, 2024, 2025, 2026); mm = lambda v: fmt(v / 1e6, 1) if v else "—"
    O += [tab(["Receita"] + [str(a) for a in anos],
              [["Fundeb recebido, sem a complementação da União"] + [mm(nom("fundeb", a)) if a < 2026 else "—" for a in anos],
               ["Complementação da União ao Fundeb"] + [mm(nom("compl", a)) if a < 2026 else mm(tot26) + " (previsto)" for a in anos],
               ["Dela, VAAR"] + ["não existia"] + [mm(va[a]) for a in (2023, 2024, 2025)] + [mm(va[2026]) + (" (previsto)" if va[2026] else "")],
               ["Cota do ICMS"] + [mm(nom("icms", a)) if a < 2026 else "—" for a in anos],
               ["Salário-educação"] + [mm(N["V"][c, a, "se"]) for a in anos],
               ["Merenda (PNAE)"] + [mm(N["V"][c, a, "merenda"]) for a in anos]]), ""]
    r0, r1 = nom("fundeb", 2022), nom("fundeb", ult); c0, c1 = nom("compl", 2022), nom("compl", ult); inf = F["defl"][2022] / F["defl"][ult] - 1
    var = lambda a, b: fmt(100 * (b / a - 1), 0, p=True, sinal=True) if a and b else "sem dado para comparar"
    O += [f"- **Fundeb, de 2022 a {ult}:** {var(r0, r1)} sem a complementação e {var(c0, c1)} na complementação, com inflação de {fmt(100 * inf, 0, p=True)} no período (IPCA).",
          "- Os repasses de 2026 do FNDE vão até a data da consulta, em dezembro.", ""]
    O += ces
    # ---- retrospectiva por regra
    O += ["## O que explica cada ganho e cada perda", "", f"Contexto: {ctx}. Cada linha aplica uma regra ao passado da rede.", ""]
    L = []
    s23, s26 = N["V"][c, 2023, "se"] / M("basica", 2022), se
    L.append(["Salário-educação", f"de R$ {fmt(s23)} para R$ {fmt(s26)} por aluno, de 2023 a 2026", "quase tudo é mudança de regra: o Supremo mandou dividir só por matrícula" + ("; parte pode ser compensada depois por um VAAT menor" if vaat else ""), m((s26 - s23) * M("basica", 2025), True) + " por ano"])
    L.append(["ICMS educacional, 2025 para 2026", "a parte da educação subiu de 15% para 18%", "mudança de lei; efeito igual para todos, proporcional ao índice", m(regra, True) + " por ano"])
    L.append(["ICMS educacional, 2025 para 2026", f"índice de {fmt(D['iq'][2025][c], 4)} para {fmt(D['iq'][2026][c], 4)}", "a rede " + ("avançou mais" if mov > 0 else "avançou menos") + " que a média dos municípios", m(mov, True) + " por ano"])
    L.append(["ICMS educacional, 2026 para 2027", f"índice de {fmt(D['iq'][2026][c], 4)} para {fmt(D['iq'][2027][c], 4)}", "ganhou parte na divisão" if ic[2027] > ic[2026] else "o índice caiu e os outros municípios subiram" if D["iq"][2027][c] < D["iq"][2026][c] else "subiu, mas os outros municípios subiram mais", m(ic[2027] - ic[2026], True) + " por ano"])
    for a in (2025, 2026, 2027):
        x = V.get((c, a)); v = va.get(a)
        if x:
            L.append([f"VAAR de {a}", motivo(x), "resultado da rede pelas regras do Inep", (m(v) if v else "R$ 0") if a < 2027 else f"{fx(e27[0], e27[1])} (estimativa)" if e27 else "R$ 0"])
    difs = [(a, *fn.razao(N, c, a)[:2]) for a in (2022, 2023, 2024, 2025, 2026)]
    ruins = [(a, e, r) for a, e, r in difs if e and r / e < .9]
    if ruins:
        L.append(["Merenda", "recebeu menos que o esperado pela matrícula em " + ", ".join(str(a) for a, _, _ in ruins), "causa não publicada; a regra do saldo acima de 30% é uma hipótese", m(sum(r - e for _, e, r in ruins), True) + " na soma"])
    x26 = V.get((c, 2026)); perdeu = ""
    if x26 and not sim(x26["hab5"]) and sim(x26["melhorou_atend"]):
        v = simular(D["ofic"], 2026, D["ofic"]["total26"], {c: {"recebe_atend": "Sim"}})[c][0]
        perdeu = f"- **O que deixou de entrar em 2026:** com a condicionalidade III cumprida (e as demais), a parcela de atendimento do VAAR valeria cerca de **{fmt(.9 * v / 1e6, 1)} a {m(1.1 * v)}** (estimativa). É a maior perda recente ligada a resultado."
    elif x26 and not sim(x26["hab5"]):
        perdeu = "- **VAAR de 2026:** mesmo cumprindo a condicionalidade III, não receberia, porque não melhorou nenhum dos dois indicadores."
    O += [tab(["Receita", "O que aconteceu", "Regra ou motivo", "Efeito em reais"], L), "",
          f"- ICMS: conta com o total de {2025} dos 102 municípios (2.063 milhões), valor bruto, para separar o efeito do índice.", *([perdeu] if perdeu else []),
          "- **O que se aprende:** " + ({2704302: "a rede ganhou muito com regra nova (salário-educação) e com mais tempo integral. No ICMS, o índice é baixo e caiu um pouco em 2027. No VAAR, 2025 e 2026 mostram que falhar em uma só condição zera a receita.",
                                        2705507: "os resultados altos de 2025, **ainda em confirmação**, já entram no VAAR de 2027 e devem entrar no ICMS de 2028. Se forem revistos, a receita pode cair. O outro risco é perder matrículas, que pesa mais por causa do VAAT.",
                                        2706307: "a rede depende muito do VAAT e ficou sem VAAR até 2026. A habilitação para 2027 abre uma receita que nunca entrou. No ICMS, o índice está parado enquanto os outros sobem."}.get(c) or licao(c, D, vaat, parte, va, bool(e27))), ""]
    # ---- 2027
    O += [f"## O que já está decidido para 2027 em {nome}", "", f"Contexto: {ctx}, em 21/12/2026. A portaria do Fundeb de 2027 ainda não saiu (prazo: 31/12/2026).", "",
          (f"- **VAAR:** habilitado, na lista final de 18/12/2026. Estimativa {fx(e27[0], e27[1])}." if e27 else "- **VAAR:** não habilitado na lista final de 18/12/2026: não entra VAAR em 2027.") + (f" Em 2026 são {m(va[2026])}." if recebia else " Em 2026 não recebe."),
          f"- **ICMS educacional:** índice preliminar de {fmt(hoje, 4)}; {m(ic[2027] - ic[2026], True)} por ano em relação a 2026, com o mesmo total de ICMS.",
          f"- **Tempo integral:** mínimo de 8% do Fundeb, cerca de {m(.08 * rec)} (em 2026, 4%: {m(.04 * rec)}). " + (f"A rede tem {fmt(100 * share, 0, p=True)} dos alunos em integral, acima dos 35% da meta nacional do quinto ano do PNE: perguntar ao MEC como cumprir a regra." if share > .35 else f"A rede tem {fmt(100 * share, 0, p=True)} dos alunos em integral; a meta nacional é 35% no quinto ano do PNE e 50% no fim."),
          "- **Fundeb por matrícula:** depende do Censo de 2026, que ainda não está nesta base.",
          (f"- **VAAT:** recebe {m(fb['vaat'])} em 2026. O valor de 2027 depende da portaria; continua exigindo dados fiscais no prazo." if vaat else "- **VAAT:** não recebe, porque a receita por aluno está acima do mínimo nacional." if (fb.get("vaat_antes") or 0) > VMIN else "- **VAAT:** não recebe em 2026. A causa não está nesta base: conferir a habilitação com o FNDE."), ""]
    # ---- cenários
    aprend = s0[1]
    O += [f"## Perspectivas de {nome}: manter, melhorar ou piorar", "", f"Contexto: {ctx}. Mudança por ano em relação a hoje, uma receita por vez, com os outros municípios parados. **Não somar como total garantido**: prazos e riscos são diferentes.", "",
          tab(["Receita", "Se mantiver", "Se melhorar", "Se piorar"],
              [["VAAR", "não habilitado em 2027: zero", "cumprir as cinco condicionalidades", "já está sem a receita"] if not e27 else ["VAAR", f"{fx(e27[0], e27[1])} em 2027", (f"{m(lv5, True)}, com mais 5 pontos de alunos no adequado em todos os grupos" if lv5 else "quase sem espaço: o adequado já passa de 90%; o ganho é continuar recebendo"), f"perder a parcela de aprendizagem: {m(-aprend)}; falhar em uma condicionalidade: perde tudo"],
               ["ICMS educacional", f"{m(ic[2027])}", f"{m(ic_up, True)}, com {rot}", f"{m(ic_dn, True)}, se cair 0,05 no índice"],
               ["Creche", "igual", f"{m(cr, True)}, com {fmt(vagas)} vagas em tempo integral (5% das crianças de 0 a 3 anos)", "ver matrículas"],
               ["Tempo integral no fundamental", "igual", f"{m(gi, True)}: {int_rot}", "ver matrículas"],
               ["Matrículas em geral", "igual", "trazer de volta quem abandonou", f"{m(-meno, True)}, se perder 5% dos alunos ({fmt(.05 * T[2025])})"]]), "",
          ("- **Creche e tempo integral pelo valor do VAAT**, que já inclui salário-educação e merenda. O dinheiro não aparece todo no primeiro ano, porque o VAAT usa receitas de anos anteriores." if vaat else "- **Creche e tempo integral** com Fundeb, salário-educação (só na vaga nova) e merenda."),
          "- **É receita, não sobra:** vaga e jornada maior custam equipe, comida e espaço. O que se sabe do custo está no arquivo de gastos com educação.",
          f"- **O maior valor da tabela não é sempre o melhor primeiro passo.** Presença na prova, situação final dos alunos e condicionalidades custam pouco e protegem toda a parcela do VAAR.", "",
          f"### Quanto rende cada vaga em {nome}", "", f"Contexto: {ctx}, por aluno e ano, valores de 2026" + (". Rede que recebe VAAT: valor total, sem somar outras receitas." if vaat else ". Soma Fundeb, salário-educação e merenda."), "",
          tab(["Mudança", "Valor por aluno e ano", "Para 100 alunos"], [[k, fmt(v[i], rs=True), m(100 * v[i])] for k, v in U.items()]), ""]
    if vaat:
        O += ["- **Conta conservadora**, só com Fundeb sem VAAT, salário-educação e merenda: vaga de creche integral, " + fmt(U["Vaga nova de creche integral"][0], rs=True) + "; de creche parcial, " + fmt(U["Vaga nova de creche parcial"][0], rs=True) + ". Em orçamento, usar este valor até o FNDE confirmar o efeito no VAAT.", ""]
    O += (f"### O que mais move o VAAR de {nome}", "", f"Contexto: {ctx}. Valor de cada mudança na estimativa de 2027, por ano, com as outras redes paradas. Mostra o peso de cada alavanca para os próximos ciclos.", "",
          *([tab(["Mudança", "Efeito por ano"], [[r, m(v, True) if abs(v) >= 500 else "menos de 1 mil"] for r, v in lev])] if lev else ["Quase não há espaço para subir: participação, aprovação, adequado e permanência já estão perto do máximo. O que está em jogo é **não cair**."]), "",
          f"- **O VAAR paga sobretudo por cumprir as condições e melhorar um pouco.** Ir além muda pouco o valor; ficar de fora custa a parcela inteira ({m(sum(s0))} na estimativa central).", "") if e27 else ("### VAAR: o primeiro passo", "", f"{nome} não está habilitado para 2027 ({causa(V[(c, 2027)])}). Antes de melhorar indicador, é preciso cumprir todas as condicionalidades.", "")
    v2 = list(VEM); v2[4] = tab(["O que melhorar", "Quando é medido", "Quando aparece no dinheiro"], [["Matrícula e tempo integral", "Censo de maio de 2027", "Fundeb de 2028"], ["Abandono e situação final", "ano letivo de 2027", "VAAR de 2029"], ["Alunos no nível adequado", "Saeb de 2027", "VAAR de 2029 e 2030"]] + VEM_M)
    O += v2 + LIM + [""]
    gravar(saida, O)


LIM = ["## Limites desta conta", "", "- Usa valores, pesos e total do ICMS de 2025 e 2026. Refazer quando sair a portaria do Fundeb de 2027.",
       "- Compara matrículas a preço fixo: não é o Fundeb que entrou em cada ano, e sim o efeito dos alunos e da jornada.",
       "- ICMS e VAAR dividem um total fixo: se todos melhoram, o ganho é menor.",
       "- O VAAR de 2027 é estimativa pela fórmula do Inep. A lei nova do ICMS educacional (Projeto de Lei 2.247/2026) pode mudar o cálculo de 2028.", "",
       "## Fontes", "", "- Censo Escolar 2022 a 2025; Siconfi, declaração de contas anuais; FNDE, Liberação de Recursos e listas do VAAR; Inep, indicadores do VAAR.",
       "- Portaria MEC/MF 11/2026; Diário Oficial de Alagoas (IQEAL 2025 a 2027); Emendas Constitucionais 135/2024 e 143/2026."]


def gravar(saida, O):
    with open(saida, "w", encoding="utf-8") as f:
        f.write("\n".join(O).rstrip() + "\n")
    print(saida)


def estado(saida):
    N, D = fn.carregar(), rd.carregar(); W = D["ofic"]; V = W["V"]
    FB = {(int(r["a"]), r["i"]): float(r["v"]) for r in q("select ano a, indicador i, valor v from staging.v_financas_educacao where codigo_ibge=27 and indicador in ('fundeb_cota','fundeb_complementacao')")}
    fbt = {a: FB[a, "fundeb_cota"] + FB[a, "fundeb_complementacao"] for a in range(2020, 2026)}; defl = {int(r["ano"]): float(r["deflator"]) for r in q("select ano, deflator from staging.ibge_ipca")}; inf = defl[2022] / defl[2025] - 1
    ctx = "Alagoas, rede estadual (Seduc)"
    E = {(r["i"][11:-9], int(r["a"])): float(r["v"]) for r in q("select indicador i, ano_referencia a, valor v from observatorio.contexto_uf where local='AL' and ano_referencia>=2022 and indicador like 'matriculas%estadual'")}
    M = lambda k, a: E.get((k, a), 0)
    ces, P, T, alu, jor = cesta(M, False, ctx); p = P[2025]
    L = {(int(r["a"]), r["k"]): float(r["v"]) for r in q("select extract(year from data)::int a, case when bloco like 'QUOTA%' then 'se' else 'me' end k, sum(valor) v from staging.fnde_liberacao where tipo='10' and (bloco like 'QUOTA%' or bloco like 'ALIMENTA%') group by 1,2")}
    va = {a: D["vaar"].get(27, {}).get(a) for a in (2023, 2024, 2025)}; va[2026] = W["pago"][27]
    vaaf = float(q("select vaaf from staging.fnde_fundeb_complementacao where codigo_ibge=27 and ano_referencia=2026")[0]["vaaf"])
    e27 = D["e27"][27]; lev, s0, _ = alavancas(W, 27); se = L[2026, "se"] / T[2025]
    d = VALM["médio integral"] - VALM["médio parcial"] + 200 * (fn.TX[2026][0] - fn.TX[2026][2]); n10 = round(.1 * p["médio parcial"])
    df = VALM["anos finais integral"] - VALM["anos finais parcial"] + 200 * (fn.TX[2026][0] - fn.TX[2026][2]); f10 = round(.1 * p["anos finais parcial"])
    lv5 = next(v for r, v in lev if r.endswith("para todos")); share = integral(p) / T[2025]
    rm = VALM["médio parcial"] + se + 200 * fn.TX[2026][2]
    ab = V[(27, 2027)]["aband_fim"]; mm = lambda v: fmt(v / 1e6, 1) if v else "—"; anos = (2022, 2023, 2024, 2025, 2026)
    O = ["# Alagoas, rede estadual (Seduc): financiamento da educação, retrospectiva e perspectivas de aumento", "",
         f"Contexto: {ctx}. Aplica as regras de financiamento aos números da rede estadual: o que ganhou, o que perdeu e quanto cada melhora pode render. As regras estão na base de financiamento. Perspectivas são **estimativas, não promessa nem previsão**. Os municípios estão nos arquivos deles.", "",
         "## Resumo: de onde veio e de onde pode vir mais dinheiro", "",
         f"- **Perder aluno é o que mais tira dinheiro:** de 2024 a 2025, a rede passou de {fmt(T[2024])} para {fmt(T[2025])} matrículas. Pelos valores de 2026, são {m(valor(P[2025], False) - valor(P[2024], False), True)} por ano no Fundeb.",
         f"- **VAAR:** recebe {m(va[2026])} em 2026; estimativa {fx(e27[0], e27[1])} em 2027, menor porque mais redes dividem o total.",
         f"- **Permanência é a maior alavanca própria:** foram {fmt(ab)} abandonos em 2025, o equivalente a cerca de {m(ab * rm)} por ano. Cada aluno do ensino médio que fica vale cerca de {fmt(rm, rs=True)} por ano (Fundeb, salário-educação e merenda), se for contado no Censo seguinte.",
         f"- **ICMS educacional não é receita da Seduc:** é da parte dos municípios. O Estado ganha com aluno que chega mais bem preparado.",
         f"- **O Fundeb da rede estadual cresceu:** de {m(fbt[2022])} em 2022 para {m(fbt[2025])} em 2025 ({fmt(100 * (fbt[2025] / fbt[2022] - 1), 0, p=True, sinal=True)}), com inflação de {fmt(100 * inf, 0, p=True)} (IPCA) e menos alunos. É aumento de valor por aluno, não de matrícula.",
         f"- **Obrigação nova:** 8% do Fundeb da rede para criar matrícula em tempo integral a partir de 2027, cerca de **{m(.08 * fbt[2025])} por ano** pela receita de 2025. É gasto obrigatório do dinheiro que já entra, não receita nova.", "",
         "## Quanto entrou na rede estadual, ano a ano", "", f"Contexto: {ctx}. Milhões de reais, valores da época. Fundeb: balanço anual do Estado (Siconfi). O VAAR já está dentro da complementação; não somar as duas linhas.", "",
         tab(["Receita"] + [str(a) for a in anos], [["Fundeb recebido, sem a complementação da União"] + [mm(FB.get((a, "fundeb_cota"))) for a in anos], ["Complementação da União ao Fundeb (inclui o VAAR)"] + [mm(FB.get((a, "fundeb_complementacao"))) if a < 2026 else mm(vaaf + va[2026]) + " (previsto)" for a in anos], ["**Fundeb total**"] + [mm(fbt.get(a)) for a in anos], ["VAAR", "não existia"] + [mm(va[a]) for a in (2023, 2024, 2025)] + [mm(va[2026]) + " (previsto)"], ["VAAF", "—", "—", "—", "—", mm(vaaf) + " (previsto)"],
              ["Salário-educação"] + [mm(L.get((a, "se"))) for a in anos], ["Merenda (PNAE)"] + [mm(L.get((a, "me"))) for a in anos]]), "",
         f"- **Antes de 2022:** Fundeb total de {m(fbt[2020])} em 2020 e {m(fbt[2021])} em 2021.",
         "- **O Estado põe no Fundeb mais do que recebe:** parte do dinheiro vai para os municípios, que têm mais alunos. O que está na tabela é o que volta para a rede estadual.",
         "- **Salário-educação:** o salto de 2024 vem da decisão do Supremo que mandou dividir só por matrícula. Não é resultado de gestão."] + [
         f"- **VAAR de {a}:** {motivo(V[(27, a)])}." for a in (2025, 2026, 2027) if (27, a) in V] + [""] + ces + [
         "## O que já está decidido para 2027 na rede estadual", "", f"Contexto: {ctx}, em 21/12/2026. A portaria do Fundeb de 2027 ainda não saiu (prazo: 31/12/2026).", "",
         f"- **VAAR:** habilitado, na lista final de 18/12/2026, com estimativa {fx(e27[0], e27[1])}. Na conta de teste com 2026, a estimativa ficou abaixo do valor real do Estado; por isso a faixa é larga.",
         f"- **Tempo integral:** a rede tem {fmt(100 * share, 0, p=True)} dos alunos em integral ({fmt(integral(p))}). A meta nacional é 35% no quinto ano do PNE e 50% no fim.",
         "- **VAAT:** o Estado não recebe, porque a receita por aluno está acima do mínimo nacional.", "",
         "## Perspectivas da rede estadual: manter, melhorar ou piorar", "", f"Contexto: {ctx}. Mudança por ano em relação a hoje, uma receita por vez. **Não somar como total garantido.**", "",
         tab(["Receita", "Se mantiver", "Se melhorar", "Se piorar"],
             [["VAAR", f"{fx(e27[0], e27[1])} em 2027", f"{m(lv5, True)}, com mais 5 pontos de alunos no adequado em todos os grupos", f"perder a parcela de aprendizagem: {m(-s0[1])}; falhar em uma condicionalidade: perde tudo"],
              ["Ensino médio integral", "igual", f"{m(n10 * d, True)}, com {fmt(n10)} alunos a mais em integral (10% dos parciais)", "—"],
              ["Anos finais em integral", "igual", f"{m(f10 * df, True)}, com {fmt(f10)} alunos a mais em integral (10% dos parciais)", "—"],
              ["Matrículas", "igual", f"{m(1000 * rm, True)} para cada 1.000 alunos do ensino médio que ficam ou voltam", f"{m(-.05 * (valor(p, False) + T[2025] * se), True)}, se perder 5% dos alunos ({fmt(.05 * T[2025])}), sem contar a merenda"]]), "",
         "- **O integral do ensino médio rende pouco por aluno no Fundeb** (" + fmt(d, rs=True) + " por ano, com a merenda). O motivo para ampliar é a permanência e a aprendizagem, não a receita.",
         "- **É receita, não sobra:** a jornada maior tem custo, que esta base não tem por jornada.", "",
         "### O que mais move o VAAR da rede estadual", "", f"Contexto: {ctx}. Valor de cada mudança na estimativa de 2027, por ano, com as outras redes paradas.", "", tab(["Mudança", "Efeito por ano"], [[r, m(v, True)] for r, v in lev]), "", f"- **O VAAR paga sobretudo por cumprir as condições e melhorar um pouco.** Ir além muda pouco o valor; ficar de fora custa a parcela inteira ({m(sum(s0))} na estimativa central).", ""] + VEM + LIM + [""]
    gravar(saida, O)


if __name__ == "__main__":
    a = sys.argv
    municipio(int(a[2]), a[3], a[4]) if a[1] == "municipio" else estado(a[2])

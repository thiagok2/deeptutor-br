#!/usr/bin/env python3
"""Como a rede gasta o dinheiro da educação: mínimos legais, gasto por aluno, se a vaga de creche se paga e precatórios do Fundef. Só leitura.

Uso: gastos_educacao.py municipio IBGE "Nome" SAIDA.md | estado SAIDA.md | todos PASTA   (todos: um arquivo por município de Alagoas, de uma vez)
Funciona para qualquer município de Alagoas. Tudo sai da visão staging.v_financas_educacao (financas_carga.py); a receita da vaga vem de financiamento_retro_perspectiva.py.
"""
import statistics as st, sys
from collections import defaultdict
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import financiamento_retro_perspectiva as rp, fnde_repasses as fn, receita_por_desempenho as rd
from financiamento_potencial import fmt, q
from financiamento_retro_perspectiva import gravar, m, tab

ANOS = list(range(2019, 2026)); PISO = 3000  # gasto por criança abaixo disso não paga nem parte do salário: sinal de gasto lançado em outra conta
FONTES = ["## Fontes dos gastos", "", "- FNDE, Siope, dados abertos (serviço DADOS_ABERTOS_SIOPE), 2019 a 2025, ano fechado; consulta em 21/12/2026.",
          "- Tesouro Nacional, Siconfi, balanço anual (DCA, Anexo I-C), 2019 a 2025.", "- Inep, Censo Escolar, matrículas da rede.",
          "- Regras: `BR-fundeb-regras.md`, na base de financiamento."]


# Folha e administração por tipo de despesa: Siope, recurso Despesas_Siope, 2024 (último com detalhe), valor liquidado, consulta em 21/12/2026.
# Escrito à mão só para Maceió; carregar no banco para os outros municípios está em specs/20261221-1508-observatorio-financas (etapa 2).
DETALHE = {2704302: ["## Em que conta Maceió lança o salário dos professores", "", "Contexto: Maceió/AL (IBGE 2704302), rede municipal, 2024, o último ano com detalhe por tipo de despesa no Siope. Folha com encargos, em milhões de reais.", "",
    "| Onde a folha foi lançada | Milhões |", "|---|---|", "| Ensino fundamental | 335,2 |", "| Administração geral | 72,4 |", "| Creche e pré-escola | 7,5 |", "| EJA | 6,0 |", "",
    "- **A maior parte da folha (80%) está em ensino fundamental, não em administração.** A folha inclui professores e outros funcionários.",
    "- **Creche e pré-escola:** 7,5 milhões de folha para 15.423 crianças dão R$ 486 por criança no ano, o que não paga uma equipe. O mais provável é que os professores da educação infantil estejam lançados no fundamental (leitura nossa, a confirmar com a Secretaria). Por isso a creche parece barata, e o fundamental deve parecer mais caro do que é.",
    "- **O que há em administração geral (245,7 milhões em 2024):** empresas contratadas, 93,5; salários e encargos, 72,4; mão de obra terceirizada, 33,9; pagamento de dívida, 19,9; serviços de pessoas físicas, 7,9; outros, 18,1.",
    "- **O que não se sabe:** 39,7 milhões da folha da administração são contratos temporários pagos com recursos próprios. Podem incluir professores; o dado não mostra a função. Também não diz quais contratos atendem as escolas.", ""]}


def ler():
    F = defaultdict(dict)
    for r in q("select codigo_ibge c, ano a, indicador i, valor v from staging.v_financas_educacao"):
        F[int(r["c"]), int(r["a"])][r["i"]] = float(r["v"])
    for f in F.values():
        f["matriculas_fundamental_municipal"] = f.get("matriculas_anos_iniciais_municipal", 0) + f.get("matriculas_anos_finais_municipal", 0)
    return F


def minimos(g, ctx, vaat, extra):
    p = lambda a, k: fmt(g(a, k), 1, p=True)
    L = [["Impostos aplicados em ensino", "no mínimo 25%"] + [p(a, "ensino_pct") for a in ANOS],
         ["Fundeb em salários da educação", "no mínimo 70% (60% até 2020)"] + [p(a, "fundeb_pessoal_pct") for a in ANOS],
         ["Fundeb que sobrou para o ano seguinte", "no máximo 10%"] + [p(a, "fundeb_nao_aplicado_pct") for a in ANOS]]
    if vaat:
        zero = lambda a, k: p(a, k) if g(a, k) else "—"
        L += [["VAAT em obras e equipamentos", "no mínimo 15%"] + [zero(a, "vaat_capital_pct") for a in ANOS],
              ["VAAT na educação infantil", "mínimo próprio da rede, na linha abaixo"] + [zero(a, "vaat_infantil_pct") for a in ANOS],
              ["Mínimo próprio para a educação infantil", "—"] + [zero(a, "vaat_infantil_minimo_pct") for a in ANOS]]
    fora = []
    for a in ANOS:
        v = [(g(a, "ensino_pct"), 25, "ensino", 1), (g(a, "fundeb_pessoal_pct"), 70 if a > 2020 else 60, "salários", 1), (g(a, "fundeb_nao_aplicado_pct"), 10, "sobra do Fundeb", -1)]
        if vaat:
            v += [(g(a, "vaat_capital_pct"), 15, "VAAT em obras e equipamentos", 1), (g(a, "vaat_infantil_pct"), g(a, "vaat_infantil_minimo_pct"), "VAAT na educação infantil", 1)]
        fora += [f"{t} em {a} ({fmt(x, 1, p=True)}, limite de {fmt(lim, 1 if lim % 1 else 0, p=True)})" for x, lim, t, s in v if x and lim and s * (x - lim) < 0]
    O = ["## A rede cumpre os mínimos de gasto com educação?", "", f"Contexto: {ctx}, percentuais declarados ao Siope. **É declaração da própria administração, não parecer do Tribunal de Contas.** \"—\" = sem dado.", "",
         tab(["O que é medido", "Regra"] + [str(a) for a in ANOS], L), ""]
    O += [f"- **Fora do limite, pelo que foi declarado:** {'; '.join(fora)}." if fora else "- **Todos os limites da tabela foram cumpridos em todos os anos**, pelo que foi declarado."]
    if any(x.startswith("ensino em 2021") or x.startswith("ensino em 2020") for x in fora):
        O += ["- **Ensino em 2020 e 2021:** a Emenda Constitucional 119/2022 livrou de punição quem ficou abaixo de 25% nesses dois anos da pandemia, com a diferença a completar até 2023. Confirmar com o Tribunal de Contas se foi completada."]
    return O + ["- Até 2020, a regra do Fundeb era outra: 60% só para o magistério. Por isso, 2019 e 2020 não se comparam com os anos seguintes nessa linha."] + extra + [""], fora


def precat(F, c, ctx, nome, texto):
    rec = [(a, F[c, a]["precatorio_fundef"]) for a in ANOS if F[c, a].get("precatorio_fundef")]; gas = [(a, F[c, a]["gasto_precatorio_fundef"]) for a in ANOS if F[c, a].get("gasto_precatorio_fundef")]
    O = [f"## {nome} recebeu precatórios do antigo Fundef?", "", f"Contexto: {ctx}. Fundef foi o fundo anterior ao Fundeb; a União pagou a menos e a Justiça mandou devolver. **É dinheiro que não se repete:** não entra em comparação de receita nem em plano permanente.", ""]
    O += [f"- **Sim. Entrou, pelo balanço declarado:** {'; '.join(f'{m(v)} em {a}' for a, v in rec)}." if rec else "- **Não aparece entrada de precatório nos balanços de 2019 a 2025.** Pode ter entrado antes, ou em outra conta."]
    if gas:
        O += [f"- **Gasto declarado com esse dinheiro no Siope:** {'; '.join(f'{m(v)} em {a}' for a, v in gas)}. De 2021 em diante o Siope não separa mais esse gasto."]
    return rec, O + texto + ["- **Regra de uso:** só em educação, e no mínimo 60% aos profissionais do magistério, como abono, sem virar salário permanente (Emenda 114/2021 e Lei 14.325/2022).", "- Se ainda há parcela a receber, não está nesta base: perguntar à procuradoria.", ""]


def municipio(c, nome, saida, base=None):
    F, N, D = base or (ler(), fn.carregar(), rd.carregar())
    assert D["nome"][c] == nome, f"{c} é {D['nome'][c]}, não {nome}"
    ctx = f"{nome}/AL (IBGE {c}), rede municipal"; g = lambda a, k: F[c, a].get(k)
    vaat = bool(D["fb"][c].get("vaat")); se = N["V"][c, 2026, "se"] / N["M"][c, 2025, "basica"]; U = rp.unidade(vaat, se)
    pa = lambda cc, a, e: (lambda v, n: v / n if v and n and n >= 20 else None)(F[cc, a].get("gasto_" + e), F[cc, a].get(f"matriculas_{e}_municipal"))
    tres = [2023, 2024, 2025]; cr = {a: pa(c, a, "creche") for a in ANOS}; ok = [cr[a] for a in tres if cr[a]]
    bom = len(ok) == 3 and min(ok) >= PISO
    outros = sorted(v for cc in D["nome"] if (v := pa(cc, 2025, "creche")) and v >= PISO); med = st.median(outros); qs = st.quantiles(outros, n=4)
    tot = lambda a: sum(v for k, v in F[c, a].items() if k.startswith("gasto_"))
    ri, rp_ = U["Vaga nova de creche integral"], U["Vaga nova de creche parcial"]
    integ = (g(2025, "matriculas_tempo_integral_creche_municipal") or 0) / g(2025, "matriculas_creche_municipal")
    media = st.mean(ok) if ok else 0; adm = {a: (g(a, "gasto_administracao") or 0) / tot(a) for a in tres}
    rec = [(a, F[c, a]["precatorio_fundef"]) for a in ANOS if F[c, a].get("precatorio_fundef")]
    gp = sum(F[c, a].get("gasto_precatorio_fundef") or 0 for a in ANOS)
    pico = [(a, v) for a, v in rec if a > 2019 and tot(a) > 1.3 * tot(a - 1)]
    ftab, fora = minimos(g, ctx, vaat, ["- **Sobra do Fundeb** não é economia livre: o que passar para o ano seguinte precisa ser usado até 30 de abril."] )
    if bom:
        if vaat:
            juizo = f"A vaga integral rende {fmt(ri[0], rs=True)} pela conta conservadora e até {fmt(ri[1], rs=True)} pelo valor do VAAT. " + ("**Cobre o gasto direto médio nas duas contas**" if ri[0] >= media else "**Pela conta conservadora, não cobre o gasto direto médio; pelo VAAT, cobre**" if ri[1] >= media else "**Não cobre o gasto direto médio**")
        else:
            juizo = f"A vaga integral rende {fmt(ri[0], rs=True)}. " + ("**Cobre o gasto direto médio**" if ri[0] >= media else "**Não cobre sozinha o gasto direto médio**")
        juizo += ", sem contar administração, transporte e obra."
    baixo = [a for a in tres if cr[a] and cr[a] < PISO]; sem = [a for a in tres if not cr[a]]; e = lambda v: " e ".join(map(str, v))
    if cr[2025] and cr[2025] < PISO:
        ruim = f"A conta daria {fmt(cr[2025], rs=True)} por criança em 2025, valor baixo demais para ser real."
    else:
        ruim = " ".join(x for x in (f"A conta de {e(baixo)} dá menos de {fmt(PISO, rs=True)} por criança, valor baixo demais para ser real." if baixo else "", f"Em {e(sem)}, não há gasto com creche declarado ou há menos de 20 crianças." if sem else "", "Sem três anos seguidos confiáveis, não calculamos a média.") if x)
    O = [f"# {nome}: como a rede gasta o dinheiro da educação e se a vaga de creche se paga", "",
         f"Contexto: {ctx}, 2019 a 2025. Gasto declarado pela prefeitura ao Siope (FNDE) e ao Siconfi (Tesouro), **em valores da época, sem corrigir a inflação**. Quanto entra está no arquivo de financiamento, retrospectiva e perspectivas.", "",
         "## Resumo: gasto com educação", "",
         f"- **Mínimos legais em 2025:** {fmt(g(2025, 'ensino_pct'), 1, p=True)} dos impostos em ensino (mínimo de 25%) e {fmt(g(2025, 'fundeb_pessoal_pct'), 1, p=True)} do Fundeb em salários da educação (mínimo de 70%)." + (f" Fora do limite, pelo declarado: {'; '.join(fora)}." if fora else ""),
         (f"- **Creche:** a rede gastou em média {fmt(media, rs=True)} por criança ao ano, de 2023 a 2025. {juizo}" if bom else f"- **Creche: não dá para saber quanto custa a vaga pelo que a prefeitura declarou. Por isso, não se sabe se ela se paga ou não.** {ruim}"),
         f"- **Precatório do Fundef:** " + (f"entraram {'; '.join(f'{m(v)} em {a}' for a, v in rec)}, dinheiro que não se repete." if rec else "não aparece entrada de 2019 a 2025" + (f", mas a prefeitura declarou ter gasto {m(gp)} dessa fonte em 2019 e 2020." if gp else ".")) + (f" Coincide com o pico de gasto de {pico[0][0]}." if pico else ""), ""]
    O += ftab
    lin = [["Gasto com creche, milhões", *[fmt((g(a, "gasto_creche") or 0) / 1e6, 1) if g(a, "gasto_creche") else "—" for a in ANOS]], ["Crianças na creche municipal", *[fmt(g(a, "matriculas_creche_municipal")) for a in ANOS]], ["**Gasto por criança na creche**", *[fmt(cr[a], rs=True) for a in ANOS]],
           ["Gasto por criança na pré-escola", *[fmt(pa(c, a, "pre_escola"), rs=True) for a in ANOS]], ["Gasto por aluno do fundamental", *[fmt(pa(c, a, "fundamental"), rs=True) for a in ANOS]]]
    O += [f"## Quanto {nome} gasta por criança na creche, na pré-escola e no fundamental", "", f"Contexto: {ctx}. Cálculo próprio: gasto liquidado de cada etapa no Siope ÷ matrículas municipais do Censo do mesmo ano. **Não inclui** administração geral, merenda e transporte, declarados à parte.", "", tab(["Item"] + [str(a) for a in ANOS], lin), "",
          "- Em 2019 e 2020 o formulário era outro e separava parte do gasto por fonte: comparar só de 2021 em diante.",
          f"- **Administração geral** concentra {fmt(100 * adm[2025], 0, p=True)} do gasto declarado em 2025" + (". O que há nessa conta está na seção sobre o salário dos professores, abaixo." if c in DETALHE else ". É muito: parte do gasto das escolas pode estar lançada aí, e isso faz a etapa parecer mais barata do que é (hipótese)." if adm[2025] > .15 else "."),
          f"- **Referência em Alagoas, creche em 2025:** metade dos municípios com dado aproveitável ({len(outros)}) gasta entre {fmt(qs[0], rs=True)} e {fmt(qs[2], rs=True)} por criança; a do meio, {fmt(med, rs=True)}.",
          "- O FNDE publica um valor por aluno um pouco diferente, porque divide pelas matrículas do ano anterior.", ""]
    O += [f"## A vaga de creche se paga em {nome}?", "", f"Contexto: {ctx}. Gasto médio declarado de 2023 a 2025 contra a receita de uma vaga nova pelos valores de 2026. **É uma primeira aproximação, não um orçamento.**", ""]
    if bom:
        cab = ["Por criança e ano", "Valor"]
        ls = [["Gasto direto médio com creche, 2023 a 2025", fmt(media, rs=True)], ["Receita de vaga integral" + (", conta conservadora (Fundeb sem VAAT, salário-educação e merenda)" if vaat else " (Fundeb, salário-educação e merenda)"), fmt(ri[0], rs=True)]]
        ls += [["Receita de vaga integral pelo VAAT (leitura nossa, a confirmar com o FNDE)", fmt(ri[1], rs=True)]] if vaat else []
        ls += [["Receita de vaga parcial" + (", conta conservadora" if vaat else ""), fmt(rp_[0], rs=True)]]
        O += [tab(cab, ls), "", f"- **Leitura:** {juizo}", f"- **O gasto médio mistura jornadas:** em 2025, {fmt(100 * integ, 0, p=True)} das crianças da creche municipal estavam em tempo integral."]
    else:
        O += [f"- **Resposta: não se sabe.** O dado público não permite dizer que a vaga se paga nem que não se paga em {nome}. " + ruim + (f" Foram {m(g(2025, 'gasto_creche'))} para {fmt(g(2025, 'matriculas_creche_municipal'))} crianças. Isso não paga nem a equipe; " + ("o mais provável é que a folha dos professores da creche esteja lançada no ensino fundamental (hipótese; ver a seção seguinte)." if c in DETALHE else "o mais provável é que o gasto esteja lançado em outra conta (hipótese).") if cr[2025] and cr[2025] < PISO else ""),
              f"- **O que se sabe é a receita:** a vaga integral rende {fmt(ri[0], rs=True)} por ano" + (f" pela conta conservadora e até {fmt(ri[1], rs=True)} pelo VAAT" if vaat else "") + f". **Não comparar essa receita com o gasto declarado da rede:** ele está incompleto. Como referência de custo, metade dos municípios de Alagoas gasta entre {fmt(qs[0], rs=True)} e {fmt(qs[2], rs=True)} por criança.",
              "- **O que pedir à Secretaria:** folha de pagamento e contratos das creches, por unidade, para calcular o custo de verdade."]
    O += ["- **Fica fora da conta:** construir ou reformar, administração, transporte e, em parte das redes, a merenda.", "- **Vaga nova em sala que já existe custa menos** que a média; vaga que exige prédio novo custa mais.", "- O dinheiro da vaga entra no ano seguinte ao Censo; o gasto começa no primeiro dia.", ""]
    O += DETALHE.get(c, [])
    tx = []
    for a, v in pico:
        tx.append(f"- **Explicação provável para o pico de {a}:** o gasto declarado com educação foi de {m(tot(a - 1))} em {a - 1} para {m(tot(a))} em {a}" + (f" e {m(tot(a + 1))} em {a + 1}" if a < 2025 else "") + f". O precatório de {m(v)} entrou nesse ano. Falta confirmar na execução do orçamento que foi gasto ali.")
    if rec and not pico:
        tx.append("- O gasto declarado não mostra um salto no mesmo ano. Perguntar à Secretaria de Finanças quando e em que foi usado.")
    O += precat(F, c, ctx, nome, tx)[1]
    O += ["## Limites destes dados de gasto", "", "- São valores que a prefeitura declarou. Erro de lançamento entre etapas é comum, sobretudo entre creche, pré-escola e fundamental.", "- Gasto maior por aluno não quer dizer ensino melhor, nem gasto menor quer dizer eficiência.", "- Os valores não estão corrigidos pela inflação; a tabela de despesa corrigida está na série histórica.", ""] + FONTES
    gravar(saida, O)


SIO = "select valor v from staging.fnde_siope_indicador where codigo_ibge=27 and ano_referencia=2025 and codigo='4.9'"


def estado(saida):
    F = ler(); c = 27; ctx = "Alagoas, rede estadual (Seduc)"; g = lambda a, k: F[c, a].get(k)
    T = {int(r["a"]): float(r["v"]) for r in q("select ano_referencia a, valor v from observatorio.contexto_uf where local='AL' and indicador='matriculas_basica_estadual'")}
    tot = lambda a: sum(v for k, v in F[c, a].items() if k.startswith("gasto_"))
    ftab, fora = minimos(g, ctx, False, [f"- **Outro número para salários:** o relatório fiscal do Estado (RREO, 6º bimestre) traz 89,4% em 2024 e 87,1% em 2025, contra {fmt(g(2024, 'fundeb_pessoal_pct'), 1, p=True)} e {fmt(g(2025, 'fundeb_pessoal_pct'), 1, p=True)} no Siope. Nas duas fontes o mínimo foi cumprido.",
                        f"- **Sobra do Fundeb em 2025:** {fmt(g(2025, 'fundeb_nao_aplicado_pct'), 1, p=True)}, perto do limite de 10%. O prazo para usar era 30 de abril de 2026."])
    A = range(2021, 2026)
    rec, P = precat(F, c, ctx, "O Estado de Alagoas", ["- O valor é do Estado inteiro, no balanço. Quanto já foi pago aos professores não está nesta base."])
    com = [(n, F[k, a]["precatorio_fundef"], a) for k, n in rd.carregar()["nome"].items() for a in ANOS if F[k, a].get("precatorio_fundef")]
    por = defaultdict(float)
    for n, v, a in com:
        por[n] += v
    O = ["# Alagoas, rede estadual (Seduc): como a rede gasta o dinheiro da educação", "", f"Contexto: {ctx}, 2019 a 2025. Gasto declarado ao Siope (FNDE) e ao Siconfi (Tesouro), **em valores da época, sem corrigir a inflação**. Quanto entra está no arquivo de financiamento, retrospectiva e perspectivas.", "",
         "## Resumo: gasto da rede estadual com educação", "",
         f"- **Mínimos legais em 2025:** {fmt(g(2025, 'ensino_pct'), 1, p=True)} dos impostos em ensino (mínimo de 25%) e {fmt(g(2025, 'fundeb_pessoal_pct'), 1, p=True)} do Fundeb em salários da educação (mínimo de 70%).",
         f"- **Gasto por aluno da rede:** cerca de {fmt(tot(2025) / T[2025], rs=True)} em 2025, contra {fmt(tot(2021) / T[2021], rs=True)} em 2021. Parte da alta é inflação e queda de matrículas.",
         f"- **Precatório do Fundef:** entraram {'; '.join(f'{m(v)} em {a}' for a, v in rec)}, dinheiro que não se repete.", ""] + ftab + [
         "## Quanto a rede estadual gasta, por área", "", f"Contexto: {ctx}. Milhões de reais, gasto liquidado no Siope.", "",
         tab(["Área"] + [str(a) for a in A], [[r] + [fmt(g(a, k) / 1e6, 1) if g(a, k) else "—" for a in A] for r, k in (("Ensino médio", "gasto_medio"), ("Ensino fundamental", "gasto_fundamental"), ("EJA", "gasto_eja"), ("Administração geral", "gasto_administracao"), ("Merenda", "gasto_merenda"), ("Transporte", "gasto_transporte"))]
             + [["**Total destas áreas e das menores**"] + [fmt(tot(a) / 1e6, 1) for a in A], ["Matrículas da rede"] + [fmt(T[a]) for a in A], ["Gasto por aluno"] + [fmt(tot(a) / T[a], rs=True) for a in A]]), "",
         "- **Não comparar médio e fundamental entre si nem de um ano para o outro:** de 2023 para 2024, o fundamental dobrou e o médio caiu sem mudança igual nas matrículas. É mais provável mudança na forma de lançar (hipótese).", f"- O total por aluno é a medida mais segura. O Siope publica outro valor por aluno, com outra conta ({fmt(float(q(SIO)[0]['v']), rs=True)} em 2025).", ""] + P + [
         "## Que municípios de Alagoas receberam precatórios do Fundef", "", f"Contexto: Alagoas, balanços declarados ao Siconfi, 2019 a 2025, valores da época somados. {len(por)} municípios declararam entrada; os outros podem ter recebido antes ou lançado em outra conta.", "",
         "; ".join(f"{n} {m(v)}" for n, v in sorted(por.items(), key=lambda t: -t[1])) + ".", "",
         "## Limites destes dados de gasto", "", "- São valores que o Estado declarou. Erro de lançamento entre etapas é comum.", "- Gasto maior por aluno não quer dizer ensino melhor.", ""] + FONTES
    gravar(saida, O)


if __name__ == "__main__":
    if sys.argv[1] == "municipio" and len(sys.argv) == 5:
        municipio(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "todos" and len(sys.argv) == 3:
        B = (ler(), fn.carregar(), rd.carregar())
        for cod, nm in sorted(B[2]["nome"].items()):
            municipio(cod, nm, f"{sys.argv[2]}/{cod}-gastos-educacao.md", B)
    elif sys.argv[1] == "estado" and len(sys.argv) == 3:
        estado(sys.argv[2])
    else:
        raise SystemExit(__doc__)

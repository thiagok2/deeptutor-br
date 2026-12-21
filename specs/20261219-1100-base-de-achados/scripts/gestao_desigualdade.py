#!/usr/bin/env python3
"""Gestão da rede (MUNIC), IPTU por imóvel, renda das crianças, Gini e IDHM em .md. Só leitura.

Uso:
  gestao_desigualdade.py municipio IBGE "Nome" SAIDA.md
  gestao_desigualdade.py estado SAIDA.md
Dados carregados por munic_idhm_carga.py. O Gini de 2022 por município não é publicado: é estimado pelas faixas
de renda do Censo e calibrado contra o Gini oficial dos 27 estados (o erro máximo é impresso a cada execução).
"""
import statistics as st, sys, unicodedata
from collections import Counter, defaultdict
from financiamento_potencial import q, fmt, milhao, carregar as financas, CAPITAIS
from fnde_repasses import tab, gravar

SM = 1212  # salário mínimo de 2022, em que as faixas do Censo estão expressas
FX = [("Sem rendimento", 0, 0), ("Até 1/4 de salário mínimo", 0, .25), ("Mais de 1/4 a 1/2 salário mínimo", .25, .5), ("Mais de 1/2 a 1 salário mínimo", .5, 1),
      ("Mais de 1 a 2 salários mínimos", 1, 2), ("Mais de 2 a 3 salários mínimos", 2, 3), ("Mais de 3 a 5 salários mínimos", 3, 5), ("Mais de 5 a 10 salários mínimos", 5, 10),
      ("Mais de 10 a 15 salários mínimos", 10, 15), ("Mais de 15 a 20 salários mínimos", 15, 20), ("Mais de 20 salários mínimos", 20, 40)]
EDU = [("MEDU15", "Fórum Permanente de Educação"), ("MEDU16", "Plano de carreira do magistério"), ("MEDU172", "Avaliação de desempenho conta para progredir na carreira"),
       ("MEDU171", "Tempo de serviço conta para progredir na carreira"), ("MEDU18", "Lei limita a 2/3 da jornada o tempo com alunos"), ("MEDU21", "Plano de carreira para os profissionais não docentes"),
       ("MEDU22", "Conselho Municipal de Educação"), ("MEDU30", "Conselho do Fundeb"), ("MEDU35", "Conselho de Alimentação Escolar"), ("MEDU41", "Conselho de transporte escolar"),
       ("MEDU47", "Lei municipal que cria os conselhos escolares"), ("MEDU51", "Consulta pública da demanda por creche")]
INF = [("MPRI01", "Plano Municipal pela Primeira Infância"), ("MPRI02", "Comitê intersetorial da primeira infância"), ("MPRI05", "Política ou programa para crianças de 0 a 6 anos"),
       ("MPRI09", "Regulamentação de espaços públicos para a primeira infância"), ("MPRI11", "Sistema próprio de ensino")]
ARR = [("MREG01", "Cadastro imobiliário"), ("MREG011", "Cadastro informatizado"), ("MREG012", "Cadastro georreferenciado"), ("MREG02", "Cobra IPTU"),
       ("MREG03", "Planta genérica de valores"), ("MREG031", "Planta informatizada"), ("MREG04", "Planta atualizada nos últimos 10 anos"), ("MREG05", "Cadastro do ISS")]
DIR = [("MEDU49211", "indicação"), ("MEDU49212", "eleição"), ("MEDU49213", "processo seletivo"), ("MEDU49214", "outra forma")]


def carregar():
    D = {"F": financas()}
    D["nome"] = {int(r["c"]): r["nome"] for r in q("select codigo_ibge c, nome from observatorio.municipios where uf='AL'")}
    assert len(D["nome"]) == 102
    D["m"] = {(int(r["codigo_ibge"]), r["variavel"]): r["resposta"] for r in q("select * from staging.ibge_munic")}
    D["adh"] = {(int(r["codigo"]), r["serie"], int(r["ano"])): float(r["valor"]) for r in q("select * from staging.ipea_adh")}
    D["defl"] = D["F"]["defl"][2022]
    P, R, G = defaultdict(dict), defaultdict(dict), {}
    for r in q("select * from staging.ibge_renda_2022"):
        c, v = int(r["codigo"]), float(r["valor"]) if r["valor"] else None
        if r["variavel"] == "13604":
            P[c][r["categoria"]] = v or 0
        elif r["variavel"] in ("13431", "13534"):
            R[c][("media" if r["variavel"] == "13431" else "mediana", r["categoria"])] = v * D["defl"]
        elif r["tabela"] == "10301":
            G[c] = v
    D["P"], D["R"], D["G"] = P, R, G
    dif = [gini(P[c]) - G[c] for c in G]
    D["vies"], D["erro"] = st.mean(dif), max(abs(x - st.mean(dif)) for x in dif)
    return D


def gini(faixas):
    """Gini de dados agrupados: entre faixas mais o de dentro, supondo renda uniforme em cada faixa."""
    n = [faixas.get(b[0], 0) for b in FX]
    x = [(a + b) / 2 for _, a, b in FX]
    N = sum(n)
    m = sum(a * b for a, b in zip(n, x)) / N
    ac = g = dentro = 0
    for (_, a, b), k, v in zip(FX, n, x):
        p, y = k / N, k * v / N / m
        g += p * (2 * ac + y)
        ac += y
        dentro += p * y * ((b - a) / (6 * v) if v else 0)
    return 1 - g + dentro


def ginim(D, c):
    return gini(D["P"][c]) - D["vies"]


def ate_meio(D, c):
    p = D["P"][c]
    return 100 * sum(p.get(b[0], 0) for b in FX[:3]) / sum(p.get(b[0], 0) for b in FX)


def sim(D, v):
    return sum((D["m"].get((c, v)) or "").startswith("Sim") for c in D["nome"])


def imoveis(D, c):
    try:
        return int(D["m"].get((c, "MREG0151"), ""))
    except ValueError:
        return None


def iptu_imovel(D, c):
    """IPTU mais recente declarado (R$ de 2025) ÷ imóveis do cadastro."""
    n = imoveis(D, c)
    for a in (2025, 2024):
        v = D["F"]["R"].get(c, {}).get(a, {}).get("iptu")
        if v and n:
            return v / n, a, v, n
    return None


def d2(v, n=2):
    return fmt(v, n)


def posicao(D, c, f):
    v = sorted((f(x) for x in D["nome"]), reverse=True)
    return v.index(f(c)) + 1


def diretor(D, c):
    f = [n for v, n in DIR if D["m"].get((c, v)) == "Sim"]
    if D["m"].get((c, "MEDU491")) == "Sim":
        f.append("concurso público")
    return " e ".join(f) if f else "não informado"


FONTES = """## Fontes

- IBGE, Pesquisa de Informações Básicas Municipais (MUNIC): [2021](https://ftp.ibge.gov.br/Perfil_Municipios/2021/Base_de_Dados/) (educação), [2023](https://ftp.ibge.gov.br/Perfil_Municipios/2023/Base_de_Dados/) (primeira infância) e [2025](https://ftp.ibge.gov.br/Perfil_Municipios/2025/Base_de_Dados/) (arrecadação).
- IBGE, Censo 2022, rendimento domiciliar por pessoa: tabelas [10295](https://sidra.ibge.gov.br/tabela/10295), [10296](https://sidra.ibge.gov.br/tabela/10296) e [10301](https://sidra.ibge.gov.br/tabela/10301).
- IDHM e Gini de 1991, 2000 e 2010: Atlas do Desenvolvimento Humano (PNUD, Ipea e Fundação João Pinheiro), séries do [Ipeadata](http://www.ipeadata.gov.br).
- IPTU: Siconfi, Declaração de Contas Anuais.
"""


def municipio(c, nome, saida):
    D = carregar()
    assert D["nome"].get(c) == nome, (c, D["nome"].get(c), nome)
    m, R, A = lambda v: D["m"].get((c, v), "—"), D["R"], D["adh"]
    ctx = f"Contexto: {nome}/AL (IBGE {c})."
    cr, tt = R[c]["mediana", "0 a 9 anos"], R[c]["mediana", "Total"]
    i, al = iptu_imovel(D, c), [x[0] for x in (iptu_imovel(D, k) for k in D["nome"] if k != c) if x]
    pares = {k: iptu_imovel(D, k) for k in CAPITAIS if k != 2704302} if c == 2704302 else None
    ref = st.median([x[0] for x in pares.values() if x]) if pares else st.median(al)
    refn = f"mediana de {sum(bool(x) for x in pares.values())} capitais do Nordeste" if pares else f"mediana de {len(al)} municípios de Alagoas com os dois dados"
    pgv = m("MREG04")
    pgvt = {"Não": "**não foi atualizada nos últimos 10 anos**", "Sim": f"foi atualizada nos últimos 10 anos ({m('MREG041')})"}.get(pgv, "não existe ou não foi informada")
    o = [f"# {nome} (AL): como a prefeitura se organiza, IPTU por imóvel, renda das crianças e desigualdade\n",
         f"{ctx} Junta o que a prefeitura **declarou ao IBGE** sobre a gestão da educação, da primeira infância e da arrecadação com a renda das famílias e o desenvolvimento humano. As declarações são de anos diferentes (2021, 2023 e 2025) e **podem ter mudado**.\n",
         "## Resumo para o prefeito e o secretário\n",
         f"- **IPTU:** a planta genérica de valores, que define quanto vale cada imóvel para o imposto, {pgvt}, segundo a prefeitura (2025)." + (f" O município arrecada cerca de **{fmt(i[0], rs=True)} por imóvel cadastrado** por ano; a {refn} é {fmt(ref, rs=True)}." if i else ""),
         f"- **Diretor de escola:** em 2021 a escolha era por **{diretor(D, c)}**. A forma de escolha conta no VAAR (condicionalidade I) e no índice de educação do ICMS: confirmar a regra atual.",
         f"- **As crianças são mais pobres que a média:** metade das crianças de 0 a 9 anos vive com até {fmt(cr, rs=True)} por pessoa por mês; na população toda, {fmt(tt, rs=True)} (Censo 2022, em R$ de 2025).",
         f"- **{fmt(ate_meio(D, c))}% dos moradores** vivem com até meio salário mínimo por pessoa; em Alagoas, {fmt(ate_meio(D, 27))}%; no Brasil, {fmt(ate_meio(D, 1))}%.\n",
         "## IPTU: cadastro e planta de valores\n", f"{ctx} MUNIC 2025, declarado pela prefeitura. Última coluna: quantos dos 102 municípios de Alagoas responderam \"sim\".\n",
         tab(["Instrumento", "Resposta", "Alagoas"], [[n, m(v) if m(v) != "-" else "não se aplica", f"{sim(D, v)} de 102"] for v, n in ARR] + [["Ano da lei do IPTU", m("MREG021"), "—"], ["Imóveis no cadastro", fmt(imoveis(D, c)), "—"]])]
    if i:
        o.append(f"- **IPTU por imóvel:** {fmt(i[2]/1e6, 1) if i[2] > 1e6 else fmt(i[2]/1e6, 2)} milhões em {i[1]} ÷ {fmt(i[3])} imóveis = {fmt(i[0], rs=True)} (R$ de 2025). Referência: {refn}, {fmt(ref, rs=True)}.")
        if i[0] < ref:
            o.append(f"- **Conta de referência:** chegar a esse valor por imóvel representaria cerca de {fmt((ref-i[0])*i[3]/1e6, 1) + " milhões" if (ref-i[0])*i[3] > 1e6 else fmt(round((ref-i[0])*i[3], -3), rs=True)} a mais por ano. **Não é meta nem previsão:** depende do valor dos imóveis, das isenções e de quem paga.")
        else:
            o.append("- O município já arrecada por imóvel tanto quanto a referência ou mais. O espaço para crescer está na atualização dos valores e na cobrança, não na comparação com os vizinhos.")
    if c == 2705507:
        o.append("- Não há IPTU declarado em 2025: o valor é de 2024. Conferir se foi erro de declaração (ver o arquivo de potencial de receita).")
        o.append("- **O valor é baixo em si**, mesmo perto da mediana: a maioria dos municípios de Alagoas arrecada pouco IPTU. A planta declarada é de 2016 e completa 10 anos em 2026.")
    if pares:
        o += ["", "### Comparação com as capitais do Nordeste\n", "Contexto: capitais do Nordeste, MUNIC 2025 e Siconfi (IPTU em R$ de 2025). Cadastro declarado por cada prefeitura.\n",
              tab(["Capital", "Imóveis no cadastro", "IPTU por imóvel", "Planta atualizada em 10 anos", "Cadastro georreferenciado"],
                  [[CAPITAIS[k], fmt(imoveis(D, k)), fmt(iptu_imovel(D, k)[0], rs=True) if iptu_imovel(D, k) else "—", D["m"].get((k, "MREG04"), "—") + (f" ({D['m'][k, 'MREG041']})" if D["m"].get((k, "MREG04")) == "Sim" else ""), D["m"].get((k, "MREG012"), "—")] for k in sorted(CAPITAIS, key=lambda k: CAPITAIS[k])])]
    o += ["- **Por que importa para a educação:** 25% da receita de impostos vai obrigatoriamente para o ensino. Cada R$ 1 milhão a mais de IPTU obriga a aplicar pelo menos R$ 250 mil em educação.",
          "- Atualizar a planta exige lei municipal e costuma ter custo político; o gestor pode prever transição e isenção para baixa renda.\n",
          "## Gestão da educação (2021)\n", f"{ctx} MUNIC 2021, **a edição mais recente com perguntas de educação**. Respondida pela prefeitura.\n",
          tab(["Instrumento", "Resposta em 2021", "Alagoas, \"sim\""], [["Plano Municipal de Educação", f"{m('MEDU14')} (Lei {m('MEDU141A')}/{m('MEDU141B')})", f"{sim(D, 'MEDU14')} de 102"]] + [[n, m(v), f"{sim(D, v)} de 102"] for v, n in EDU] +
              [["Como o diretor é escolhido", diretor(D, c), "—"], ["Quem ordena a despesa da educação", m("MEDU48"), "—"], ["Reuniões em 12 meses: educação, Fundeb, merenda", f"{m('MEDU24')}, {m('MEDU31')}, {m('MEDU37')}", "—"]]),
          "- **Diretor:** em Alagoas, " + ", ".join(f"{sim(D, v)} municípios declararam {n}" for v, n in DIR[:3]) + " (podem declarar mais de uma forma). Escolha só por indicação, sem critério técnico, não cumpre a condicionalidade I do VAAR. O FNDE habilitou o município para 2027, sinal de que a regra pode ter mudado depois de 2021: pedir a norma em vigor."]
    if "indicação" not in diretor(D, c):
        o[-1] = o[-1].replace("O FNDE habilitou o município para 2027, sinal de que a regra pode ter mudado depois de 2021: pedir a norma em vigor.", "O município está habilitado para 2027. Conferir se a eleição segue com critério técnico ou de desempenho e se vale para todas as escolas.")
    if m("MEDU47") == "Não":
        o.append("- **Conselhos escolares sem lei municipal** em 2021. O PDDE é pago ao conselho de cada escola: conselho irregular é dinheiro que não chega.")
    if m("MEDU51") == "Não":
        o.append("- **Demanda por creche sem consulta pública** em 2021. A meta de creche do PNE 2026–2036 é atender toda a demanda manifestada: sem lista de espera, não há como medir.")
    if m("MEDU37").isdigit() and int(m("MEDU37")) < 6:
        o.append(f"- **Conselho da merenda reuniu-se {m('MEDU37')} vezes em 12 meses.** Ele analisa a prestação de contas da merenda; conselho parado pode suspender repasse.")
    if c == 2704302:
        o.append("- **Lei do PME:** a prefeitura declarou a Lei 6.493/2015. É declaração ao IBGE; conferir no Diário Oficial antes de citar em documento.")
    o += ["", "## Primeira infância (2023)\n", f"{ctx} MUNIC 2023, declarado pela prefeitura.\n",
          tab(["Instrumento", "Resposta em 2023", "Alagoas, \"sim\""], [[n, m(v) + (f" (Lei {m('MPRI012A')}/{m('MPRI012B')})" if v == "MPRI01" and m("MPRI012A") not in ("-", "—") else ""), f"{sim(D, v)} de 102"] for v, n in INF]),
          "## Renda das famílias e das crianças\n", f"{ctx} Censo 2022, renda por pessoa do domicílio, por mês, em R$ de 2025. Mediana = metade vive com menos que isso.\n",
          tab(["Grupo", nome, "Alagoas", "Brasil"], [[g if g != "Total" else "População toda"] + [fmt(R[k]["mediana", g], rs=True) for k in (c, 27, 1)] for g in ("Total", "0 a 9 anos", "10 a 13 anos", "14 a 17 anos")]),
          tab(["Moradores por renda (salário mínimo de 2022, R$ 1.212)", nome, "Alagoas", "Brasil"],
              [[n] + [f"{fmt(100*sum(D['P'][k].get(FX[j][0], 0) for j in js)/sum(D['P'][k].get(b[0], 0) for b in FX), 1)}%" for k in (c, 27, 1)] for n, js in
               (("Sem renda ou até 1/4", (0, 1)), ("De 1/4 a 1/2", (2,)), ("De 1/2 a 1", (3,)), ("De 1 a 3", (4, 5)), ("Acima de 3", (6, 7, 8, 9, 10)))]),
          "- A escola pública costuma receber mais crianças da parte de baixo dessa tabela. Merenda, tempo integral e transporte pesam mais nessas famílias.\n",
          "## Desigualdade e desenvolvimento humano\n", f"{ctx} Gini: 0 = todos com a mesma renda; 1 = tudo com uma pessoa. IDHM: de 0 a 1, maior é melhor.\n",
          tab(["Indicador", "1991", "2000", "2010", "Alagoas 2010", "Brasil 2010"], [[n] + [d2(A[k, s, a], 2 if s == "ADH_GINI" else 3) for k, a in ((c, 1991), (c, 2000), (c, 2010), (27, 2010), (0, 2010))] for s, n in
              (("ADH_IDHM", "IDHM"), ("ADH_IDHM_E", "IDHM Educação"), ("ADH_IDHM_L", "IDHM Longevidade"), ("ADH_IDHM_R", "IDHM Renda"), ("ADH_GINI", "Gini da renda"))]),
          f"- **O IDHM é de 2010**, o último calculado por município: serve de retrato histórico, não da situação atual. Em 2010 o IDHM Educação era o {posicao(D, c, lambda x: A[x, 'ADH_IDHM_E', 2010])}º de 102 em Alagoas.",
          f"- **Gini de 2022, estimativa própria: cerca de {d2(ginim(D, c))}** (Alagoas {d2(D['G'][27])} e Brasil {d2(D['G'][1])}, oficiais). O IBGE só publica até o nível de estado; a conta usa as faixas de renda do Censo e, nos 27 estados, erra no máximo {d2(D['erro'], 3)}. No município o erro pode ser maior. **Não comparar com 2010**: a fonte e o conceito de renda mudaram.",
          "- Gini baixo não quer dizer renda boa: em município pobre, a renda pode ser parecida porque quase todos ganham pouco.\n",
          "## O que perguntar à prefeitura\n",
          "1. Qual norma define hoje a escolha dos diretores? Ela vale para todas as escolas?",
          "2. Há projeto para atualizar a planta de valores do IPTU? Quantos imóveis estão fora do cadastro?",
          "3. Quantas famílias esperam vaga de creche, e onde essa lista é publicada?",
          "4. Quantas vezes o conselho da merenda e o do Fundeb se reuniram em 2026?\n",
          "## Limites\n",
          "- A MUNIC é **declaração da prefeitura**, sem verificação. \"Sim\" mostra que o instrumento existe, não que funciona.",
          "- As perguntas de educação são de 2021, primeiro ano de gestão e ainda na pandemia.",
          "- O número de imóveis é o do cadastro municipal: cadastro incompleto aumenta o IPTU por imóvel.",
          "- A renda do Censo é a declarada pelos moradores.\n", FONTES]
    gravar(saida, o)
    print(nome, "gini22 %.3f" % ginim(D, c), "erro", round(D["erro"], 4), "vies", round(D["vies"], 4), "iptu/imovel", i, "ref", ref)


def estado(saida):
    D = carregar()
    N, A, R = D["nome"], D["adh"], D["R"]
    ordem = sorted(N, key=lambda c: unicodedata.normalize("NFD", N[c]).encode("ascii", "ignore"))
    so_ind = [c for c in N if diretor(D, c) == "indicação"]
    sem_atu = [c for c in ordem if D["m"].get((c, "MREG04")) == "Não"]
    sem_pgv = [c for c in ordem if D["m"].get((c, "MREG03")) == "Não"]
    sem_iptu = [c for c in ordem if D["m"].get((c, "MREG02")) == "Não"]
    ii = {c: iptu_imovel(D, c) for c in N}
    v = sorted(x[0] for x in ii.values() if x)
    ctx = "Contexto: Alagoas, 102 municípios."
    o = ["# Alagoas: como as prefeituras se organizam, IPTU, renda das crianças e desigualdade nos 102 municípios\n",
         f"{ctx} Declarações das prefeituras ao IBGE sobre educação (2021), primeira infância (2023) e arrecadação (2025), com a renda do Censo 2022 e o desenvolvimento humano de 2010.\n",
         "## Resumo para o governo e a Seduc\n",
         f"- **Diretor de escola:** em 2021, {len(so_ind)} dos 102 municípios escolhiam diretor **só por indicação**. Isso conta no VAAR (condicionalidade I) e no índice de educação do ICMS. Quase todos foram habilitados para 2027, então a regra pode ter mudado: vale conferir as normas em vigor.",
         f"- **IPTU:** {len(sem_iptu)} municípios declararam não cobrar, {len(sem_pgv)} não têm planta de valores e {len(sem_atu)} têm, mas sem atualizar há mais de 10 anos (2025).",
         f"- **Crianças de 0 a 9 anos:** renda mediana de {fmt(R[27]['mediana', '0 a 9 anos'], rs=True)} por pessoa, contra {fmt(R[27]['mediana', 'Total'], rs=True)} da população toda e {fmt(R[1]['mediana', '0 a 9 anos'], rs=True)} das crianças do Brasil (R$ de 2025).",
         f"- **Gini de Alagoas em 2022: {d2(D['G'][27], 3)}**, perto do Brasil ({d2(D['G'][1], 3)}) (oficial, IBGE).\n",
         "## Gestão da educação nos municípios (2021)\n", f"{ctx} MUNIC 2021, a edição mais recente com perguntas de educação.\n",
         tab(["Instrumento", "Municípios com \"sim\""], [["Plano Municipal de Educação", str(sim(D, "MEDU14"))]] + [[n, str(sim(D, x))] for x, n in EDU]),
         tab(["Como o diretor é escolhido", "Municípios"], [[k, str(n)] for k, n in Counter(diretor(D, c) for c in N).most_common()]),
         "- **Onde o apoio do Estado rende:** modelo de lei para escolha de diretor por critério técnico, modelo de lei de conselhos escolares e cadastro público da demanda por creche.\n",
         "## Primeira infância (2023)\n", f"{ctx} MUNIC 2023.\n", tab(["Instrumento", "Municípios com \"sim\""], [[n, str(sim(D, x))] for x, n in INF]),
         f"- Outros {sum(D['m'].get((c, 'MPRI01')) == 'Em elaboração' for c in N)} municípios declararam o plano da primeira infância em elaboração.\n",
         "## Arrecadação própria (2025)\n", f"{ctx} MUNIC 2025.\n", tab(["Instrumento", "Municípios com \"sim\""], [[n, str(sim(D, x))] for x, n in ARR]),
         f"- **Declararam não cobrar IPTU:** {', '.join(N[c] for c in sem_iptu)}.",
         f"- **Têm planta de valores sem atualização há mais de 10 anos:** {', '.join(N[c] for c in sem_atu)}.",
         f"- **IPTU por imóvel cadastrado** (R$ de 2025, {len(v)} municípios com os dois dados): mediana de {fmt(st.median(v), rs=True)}; um quarto arrecada até {fmt(st.quantiles(v)[0], rs=True)} e um quarto, {fmt(st.quantiles(v)[2], rs=True)} ou mais.\n",
         "## Município a município\n", f"{ctx} Ordem alfabética. Renda: mediana por pessoa das crianças de 0 a 9 anos, Censo 2022, R$ de 2025. Gini 2022: **estimativa própria** (erro de até {d2(D['erro'], 3)} nos estados; pode ser maior no município). IDHM: 2010. \"—\" = sem dado.\n",
         tab(["Município", "Renda das crianças", "Até meio salário mínimo", "Gini 2022 (estimativa)", "IDHM 2010", "IDHM Educação 2010", "Escolha do diretor (2021)", "Planta do IPTU atualizada (2025)", "IPTU por imóvel"],
             [[N[c], fmt(R[c]["mediana", "0 a 9 anos"], rs=True), f"{fmt(ate_meio(D, c))}%", d2(ginim(D, c)), d2(A[c, "ADH_IDHM", 2010], 3), d2(A[c, "ADH_IDHM_E", 2010], 3), diretor(D, c),
               "não tem planta" if D["m"].get((c, "MREG03")) == "Não" else D["m"].get((c, "MREG04"), "—"), fmt(ii[c][0], rs=True) if ii[c] else "—"] for c in ordem]),
         "## Limites\n", "- A MUNIC é declaração da prefeitura, sem verificação, e as respostas de educação são de 2021.",
         "- IPTU por imóvel depende do cadastro: cadastro incompleto ou desatualizado muda o resultado.",
         f"- Valor de IPTU por imóvel fora do comum ({', '.join(N[c] + ' ' + fmt(ii[c][0], rs=True) for c in ordem if ii[c] and ii[c][0] > 1500)}) sugere cadastro declarado incompleto; não usar como referência.",
         "- O Gini de 2022 por município não é publicado pelo IBGE; a estimativa não deve ser comparada com o Gini de 2010.",
         "- O IDHM não é calculado por município desde 2010.\n", FONTES]
    gravar(saida, o)
    print("so indicacao", len(so_ind), "iptu/imovel min/max", v[:3], v[-3:], [N[c] for c in N if ii[c] and ii[c][0] > 300])


if __name__ == "__main__":
    if sys.argv[1] == "municipio":
        municipio(int(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        estado(sys.argv[2])

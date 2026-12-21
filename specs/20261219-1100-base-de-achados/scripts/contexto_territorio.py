#!/usr/bin/env python3
"""Gera os .md de demografia e finanças (contexto do território) a partir de observatorio.contexto_municipio/contexto_uf.
Só leitura. Mesmos números das abas Demografia e Financiamento do Observatório.

Uso:
  contexto_territorio.py municipio IBGE "Nome" SAIDA.md [IBGE_VIZINHO ...]   # vizinhos: seção "municípios ao lado"
  contexto_territorio.py estado SAIDA.md                                      # Alagoas, Brasil, Nordeste e os 102 municípios
Regra: o par código/nome é conferido em observatorio.municipios (erro de 20/12/2026, Palmeira ≠ Rio Largo).
"""
import csv, io, statistics, subprocess, sys
from collections import defaultdict


def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))


def fmt(v, d=0, p=False, rs=False):
    if v is None:
        return "—"
    s = f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("R$ " if rs else "") + s + ("%" if p else "")


def serie(tabela, chave, valor):
    S = defaultdict(dict)
    for r in q(f"select indicador, ano_referencia, valor from observatorio.{tabela} where {chave}={valor} and valor is not null"):
        S[r["indicador"]][int(r["ano_referencia"])] = float(r["valor"])
    return S


DIC = {r["indicador"]: r for r in q("select * from observatorio.dicionario")}

# (indicador, rótulo, casas decimais, tipo) tipo: n número, p percentual, r reais
POPULACAO = [
    ("populacao", "População (Censo 2022)", 0, "n"), ("area_km2", "Área (km²)", 1, "n"), ("densidade", "Densidade (hab./km²)", 1, "n"),
    ("populacao_percentual_urbana", "População urbana", 1, "p"), ("populacao_percentual_rural", "População rural", 1, "p"),
    ("populacao_percentual_parda", "Parda", 1, "p"), ("populacao_percentual_preta", "Preta", 1, "p"), ("populacao_percentual_branca", "Branca", 1, "p"),
    ("populacao_percentual_indigena", "Indígena", 1, "p"), ("moradores_por_domicilio", "Moradores por domicílio", 2, "n"),
    ("favelas", "Favelas e comunidades urbanas (quantidade)", 0, "n"),
    ("populacao_2_mais_pessoa_com_deficiencia_percentual", "Pessoas com deficiência (2 anos ou mais)", 1, "p"),
    ("autismo_percentual", "População com diagnóstico de autismo", 2, "p"),
]
IDADE = [
    ("populacao_faixa_0_a_3_anos", "0 a 3 anos (creche)", 0, "n"), ("populacao_faixa_4_a_5_anos", "4 e 5 anos (pré-escola)", 0, "n"),
    ("populacao_faixa_6_a_14_anos", "6 a 14 anos (fundamental)", 0, "n"), ("populacao_faixa_15_a_17_anos", "15 a 17 anos (médio)", 0, "n"),
    ("populacao_faixa_18_a_24_anos", "18 a 24 anos", 0, "n"),
]
ESCOLA = [
    ("analfabetismo_taxa_total_total", "Analfabetismo, 15 anos ou mais", 1, "p"),
    ("anos_estudo_medio_25_anos_ou_mais_total", "Anos de estudo, 25 anos ou mais (média)", 1, "n"),
    ("instrucao_25_mais_sem_instrucao_e_fundamental_incompleto_percentual", "Adultos 25+: sem instrução ou fundamental incompleto", 1, "p"),
    ("instrucao_25_mais_fundamental_completo_e_medio_incompleto_percentual", "Adultos 25+: fundamental completo e médio incompleto", 1, "p"),
    ("instrucao_25_mais_medio_completo_e_superior_incompleto_percentual", "Adultos 25+: médio completo e superior incompleto", 1, "p"),
    ("instrucao_25_mais_superior_completo_percentual", "Adultos 25+: superior completo", 1, "p"),
    ("frequencia_escolar_0_a_3_anos", "Frequência à escola, 0 a 3 anos", 1, "p"), ("frequencia_escolar_4_a_5_anos", "Frequência à escola, 4 e 5 anos", 1, "p"),
    ("frequencia_escolar_6_a_14_anos", "Frequência à escola, 6 a 14 anos", 1, "p"), ("frequencia_escolar_15_a_17_anos", "Frequência à escola, 15 a 17 anos", 1, "p"),
    ("escolarizacao_taxa_6_a_14_anos_pessoa_com_deficiencia", "Escolarização 6 a 14 anos, com deficiência", 1, "p"),
    ("escolarizacao_taxa_6_a_14_anos_pessoa_sem_deficiencia", "Escolarização 6 a 14 anos, sem deficiência", 1, "p"),
    ("frequenta_ensino_medio_15_a_17_percentual", "15 a 17 anos no ensino médio regular", 1, "p"),
]
RENDA = [
    ("renda_domiciliar_per_capita_mediana_total_corrigido_ipca", "Renda por pessoa do domicílio, mediana (R$ de 2025)", 0, "r"),
    ("renda_domiciliar_per_capita_media_total_corrigido_ipca", "Renda por pessoa do domicílio, média (R$ de 2025)", 0, "r"),
    ("renda_domiciliar_per_capita_mediana_preta_corrigido_ipca", "Mediana, pessoas pretas (R$ de 2025)", 0, "r"),
    ("renda_domiciliar_per_capita_mediana_parda_corrigido_ipca", "Mediana, pessoas pardas (R$ de 2025)", 0, "r"),
    ("renda_domiciliar_per_capita_mediana_branca_corrigido_ipca", "Mediana, pessoas brancas (R$ de 2025)", 0, "r"),
    ("cadunico_pessoas_percentual_populacao", "Pessoas no Cadastro Único sobre a população", 1, "p"),
    ("transferencia_renda_familias_por_100_habitantes", "Famílias no Bolsa Família por 100 habitantes", 1, "n"),
    ("bpc_beneficiarios_percentual_populacao", "Beneficiários do BPC sobre a população", 2, "p"),
    ("bolsa_familia_frequencia_acompanhada_percentual", "Bolsa Família: frequência escolar acompanhada", 1, "p"),
]
DOMICILIO = [
    ("domicilios_com_internet", "Domicílios com internet", 1, "p"), ("domicilios_lixo_coletado", "Domicílios com lixo coletado", 1, "p"),
    ("domicilios_esgoto_rede_geral_rede_pluvial_ou_fossa_ligada_a_rede", "Esgoto por rede geral, pluvial ou fossa ligada à rede", 1, "p"),
    ("domicilios_agua_canalizada_ate_dentro_da_casa_apartamento_ou_habitacao", "Água canalizada dentro de casa", 1, "p"),
    ("domicilios_agua_sem_agua_canalizada", "Sem água canalizada", 1, "p"), ("domicilios_sem_banheiro", "Sem banheiro", 1, "p"),
]
FINANCAS = [
    ("pib_mil_reais_corrigido_ipca", "PIB (mil R$ de 2025)", 0, "n"),
    ("despesa_educacao_liquidada_corrigido_ipca", "Despesa liquidada em educação (R$ de 2025)", 0, "r"),
    ("despesa_educacao_percentual_pib", "Despesa em educação sobre o PIB", 2, "p"),
    ("gasto_aluno_tesouro_liquidado_corrigido_ipca", "Gasto por aluno, liquidado (R$ de 2025)", 0, "r"),
        ("despesa_saude_liquidada_corrigido_ipca", "Despesa liquidada em saúde (R$ de 2025)", 0, "r"),
    ("despesa_assistencia_liquidada_corrigido_ipca", "Despesa liquidada em assistência (R$ de 2025)", 0, "r"),
    ("vaar_valor_corrigido_ipca", "Complementação VAAR do Fundeb (R$ de 2025)", 0, "r"),
]
LIMITES = [
    ("aplicacao_mde_percentual", "Receita de impostos aplicada em ensino (mínimo 25%)", 2, "p"),
    ("fundeb_remuneracao_percentual", "Fundeb usado em remuneração (mínimo 70%)", 2, "p"),
]
VAAR = [("vaar_habilitado", "Habilitado ao VAAR"), ("vaar_saeb_80", "Atingiu 80% de participação no Saeb"),
        ("vaar_curriculo_bncc", "Currículo alinhado à BNCC"), ("vaar_gestor_por_criterio", "Diretor por mérito ou consulta"),
        ("vaar_reducao_desigualdade", "Reduziu desigualdades de aprendizagem")]
SERIES = [  # tabela anual do município, UF e Brasil
    ("nascidos_vivos", "Nascidos vivos (pela residência da mãe)", 0, "n"),
    ("cadunico_pessoas_percentual_populacao", "Pessoas no Cadastro Único sobre a população", 1, "p"),
    ("transferencia_renda_familias_por_100_habitantes", "Famílias no Bolsa Família por 100 habitantes", 1, "n"),
    ("pib_mil_reais_corrigido_ipca", "PIB (mil R$ de 2025)", 0, "n"),
    ("despesa_educacao_liquidada_corrigido_ipca", "Despesa liquidada em educação (R$ de 2025)", 0, "r"),
    ("gasto_aluno_tesouro_liquidado_corrigido_ipca", "Gasto por aluno, liquidado (R$ de 2025)", 0, "r"),
    ("vaar_valor_corrigido_ipca", "Complementação VAAR (R$ de 2025)", 0, "r"),
]


# Indicadores cuja linha de UF é do governo estadual (não comparável com município): ficam em branco na coluna Alagoas
ESTADUAL = {"despesa_educacao_liquidada_corrigido_ipca", "despesa_educacao_percentual_pib", "gasto_aluno_tesouro_liquidado_corrigido_ipca",
            "despesa_saude_liquidada_corrigido_ipca", "despesa_assistencia_liquidada_corrigido_ipca"}


def f(v, d, t):
    return fmt(v, d, p=(t == "p"), rs=(t == "r"))


def ultimo(S, ind):
    s = S.get(ind)
    if not s:
        return None, None
    a = max(s)
    return a, s[a]


def tabela_comparada(titulo, linhas, M, AL, BR, nome, nota=""):
    out = ["", f"### {titulo}", ""]
    if nota:
        out += [nota, ""]
    out += [f"| Indicador | {nome} | Alagoas | Brasil |", "|---|---|---|---|"]
    for ind, rot, d, t in linhas:
        a, v = ultimo(M, ind)
        if v is None:
            continue
        va, vb = AL.get(ind, {}).get(a), BR.get(ind, {}).get(a)
        if ind in ESTADUAL and nome != "Alagoas":
            va = None
        out.append(f"| {rot} | {f(v, d, t)} ({a}) | {f(va, d, t)} | {f(vb, d, t)} |")
    return out + [""]


def tabela_serie(titulo, linhas, M, AL, BR, nome, nota=""):
    anos = sorted({a for ind, *_ in linhas for a in M.get(ind, {})})
    out = ["", f"### {titulo}", ""]
    if nota:
        out += [nota, ""]
    out += ["| Indicador | Território | " + " | ".join(map(str, anos)) + " |", "|---|---|" + "---|" * len(anos)]
    for ind, rot, d, t in linhas:
        if ind not in M:
            continue
        for terr, S in ((nome, M), ("Alagoas", AL), ("Brasil", BR)):
            if terr == "Alagoas" and ind in ESTADUAL and nome != "Alagoas":
                continue
            if ind in S:
                out.append(f"| {rot if terr == nome else ''} | {terr} | " + " | ".join(f(S[ind].get(a), d, t) for a in anos) + " |")
    return out + [""]


def cuidados(inds):
    vistos, out = set(), []
    for i in inds:
        c = (DIC.get(i) or {}).get("cuidado", "")
        if c and c not in vistos:
            vistos.add(c)
            out.append(f"- {(DIC[i]['nome'])}: {c}")
    return out


def municipio(ibge, nome, saida, vizinhos):
    conf = q(f"select nome from observatorio.municipios where codigo_ibge={int(ibge)}")
    if not conf or conf[0]["nome"].lower() != nome.lower():
        sys.exit(f"Código {ibge} é '{conf[0]['nome'] if conf else '?'}', não '{nome}'. Conferir.")
    M, AL, BR = serie("contexto_municipio", "codigo_ibge", int(ibge)), serie("contexto_uf", "local", "'AL'"), serie("contexto_uf", "local", "'BR'")
    pop = M["populacao"][2022]
    V = carregar_al()
    ctx = f"Contexto: {nome}/AL (IBGE {ibge})."
    R = [f"# {nome} (AL): demografia e finanças do município", "",
         f"{ctx} Retrato do território e do dinheiro público do município, ao lado de Alagoas e do Brasil: quantas pessoas, quantas crianças em idade escolar, renda, escolaridade, programas sociais, despesa em educação e gasto por aluno. Serve para dimensionar demanda, contextualizar resultados e escrever o PME. Mesmos números das abas Demografia e Financiamento do Observatório.", "",
         "## Como ler", "",
         f"- {ctx} Cada tabela mostra o último ano disponível do município entre parênteses; Alagoas e Brasil são do mesmo ano.",
         "- Demografia vem do Censo 2022 (IBGE): é retrato de um momento, não explica mudança. Programas sociais (Cadastro Único, Bolsa Família, BPC) vêm de registros administrativos e usam a população de 2022 em todos os anos.",
         "- Dinheiro em **R$ de 2025, corrigido pelo IPCA**, para comparar anos. Despesa e gasto por aluno são **declarados pelo próprio município**: município que não declarou fica sem valor, e o gasto por aluno inclui inativos e outras despesas, não só o custo da escola.",
         "- A linha de Alagoas em despesa e gasto por aluno é do governo estadual e foi omitida das comparações; para comparar o município use a linha dos municípios somados.",
         "- \"—\" quer dizer sem dado, nunca zero.", "",
         ] + sec_peso(nome, ibge, M, V) + ["## Retrato demográfico"]
    R += tabela_comparada("População e território", POPULACAO, M, AL, BR, nome)
    R += [""] + sec_idade(nome, M, AL, BR)
    R += tabela_comparada("Escolaridade e frequência da população", ESCOLA, M, AL, BR, nome)
    R += tabela_comparada("Renda, pobreza e programas sociais", RENDA, M, AL, BR, nome,
                          "Renda do Censo 2022 (R$ de 2025 pelo IPCA). Programas sociais no ano mais recente disponível.")
    R += tabela_comparada("Domicílios", DOMICILIO, M, AL, BR, nome)
    R += sec_dentro_fora(nome, M, AL, BR) + sec_demanda(nome, M, AL) + sec_adultos(nome, M, AL, BR) + sec_equidade(nome, M, AL, BR) + sec_vulnerabilidade(nome, M, AL, BR)
    R += ["## Finanças públicas", ""]
    R += tabela_comparada("Despesa e gasto por aluno (último ano)", FINANCAS, M, AL, BR, nome,
                          "Despesa e gasto por aluno de Alagoas e do Brasil não entram na tabela: a linha da UF é do governo estadual e não se compara com o município (veja a linha dos municípios somados abaixo).")
    ms = "gasto_aluno_municipios_liquidado_corrigido_ipca"
    a_ms = max(AL.get(ms, {}), default=None)
    if a_ms:
        R += [f"Comparável com o município: gasto por aluno dos **municípios de Alagoas somados** em {a_ms}: {f(AL[ms][a_ms], 0, 'r')} (R$ de 2025); Brasil: {f(BR.get(ms, {}).get(a_ms), 0, 'r')}.", ""]
    R += tabela_comparada("Limites legais", LIMITES, M, AL, BR, nome, "Declarado pelo próprio município. Mínimos constitucionais: 25% da receita de impostos em ensino; 70% do Fundeb em remuneração dos profissionais.")
    a = max((a for i, _ in VAAR for a in M.get(i, {})), default=None)
    if a:
        R += ["### VAAR (complementação do Fundeb por resultado)", "", f"{ctx} Condicionalidades de {a}; 1 = cumpriu, 0 = não.", "", "| Condição | Situação |", "|---|---|"]
        for i, rot in VAAR:
            v = M.get(i, {}).get(a)
            R.append(f"| {rot} | {'sim' if v == 1 else 'não' if v == 0 else '—'} |")
        R += [""]
    R += sec_financas_critica(nome, M, AL, BR, V, ibge)
    R += ["## Séries anuais", ""]
    R += tabela_serie("Demanda e programas sociais, ano a ano", SERIES[:3], M, AL, BR, nome,
                      "Nascidos vivos servem para projetar a demanda de creche seis anos à frente; o último ano pode estar incompleto.")
    R += tabela_serie("Economia e dinheiro da educação, ano a ano", SERIES[3:], M, AL, BR, nome,
                      "R$ de 2025. Despesa e gasto por aluno só do município (a linha estadual não é comparável).")
    if vizinhos:
        R += vizinhos_secao(nome, M, vizinhos)
    cs = cuidados([i for g in (POPULACAO, ESCOLA, RENDA, DOMICILIO, FINANCAS, LIMITES) for i, *_ in g])
    R += ["## Cuidados com os dados (do dicionário)", ""] + cs + [""]
    R += ["## Fontes", "", "- IBGE (Censo 2022, PIB dos municípios, Registro Civil); MDS (Cadastro Único, Bolsa Família, BPC); Tesouro/SICONFI e SIOPE (despesa, gasto por aluno, limites); FNDE (VAAR). Detalhe de cada indicador em `dicionario.md`.", "- Outros arquivos de " + nome + ": síntese integrada, série histórica da rede, escolas, rankings, metas do PME, coortes e agregações.", ""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas")


# ---------------------------------------------------------------------------------------------
# Camada analítica: idade a idade, dentro e fora da escola, demanda futura, adultos e EJA, equidade,
# vulnerabilidade, finanças, peso no Estado. Tudo calculado a partir dos indicadores acima.
# ---------------------------------------------------------------------------------------------
AGE_KEYS = {0: "populacao_idade_menos_de_1_ano", 1: "populacao_idade_1_ano"}
for _i in range(2, 25):
    AGE_KEYS[_i] = f"populacao_idade_{_i}_anos"
ETAPAS_IDADE = [("Creche (0 a 3)", 0, 3), ("Pré-escola (4 e 5)", 4, 5), ("Anos iniciais, idade própria (6 a 10)", 6, 10),
                ("Anos finais, idade própria (11 a 14)", 11, 14), ("Ensino médio, idade própria (15 a 17)", 15, 17), ("18 a 24 anos", 18, 24)]
CHAVES_PESO = [("populacao", "População total", "n"), ("pop_0_3", "Crianças de 0 a 3 anos", "n"), ("pop_4_5", "Crianças de 4 e 5 anos", "n"),
               ("pop_6_14", "6 a 14 anos", "n"), ("pop_15_17", "15 a 17 anos", "n"),
               ("renda_domiciliar_per_capita_mediana_total_corrigido_ipca", "Renda mediana (maior = mais renda)", "r"),
               ("analfabetismo_taxa_total_total", "Analfabetismo 15+ (maior = pior)", "p"),
               ("populacao_percentual_rural", "População rural", "p"),
               ("cadunico_pessoas_percentual_populacao", "Cadastro Único sobre a população (maior = mais famílias de baixa renda)", "p"),
               ("atendimento_creche_matriculas_percentual", "Cobertura de creche (maior = melhor)", "p"),
               ("gasto_aluno_tesouro_liquidado_corrigido_ipca", "Gasto por aluno declarado", "r")]


def idades(S, ano=2022):
    return {i: S.get(k, {}).get(ano) for i, k in AGE_KEYS.items()}


def soma(A, a, b):
    vs = [A.get(i) for i in range(a, b + 1)]
    return None if any(v is None for v in vs) else sum(vs)


def derivados(S):
    """Acrescenta ao dicionário de séries as faixas somadas (pop_0_3 etc.) e PIB per capita, para uso em posição e perfil."""
    A = idades(S)
    D = {}
    for k, a, b in (("pop_0_3", 0, 3), ("pop_4_5", 4, 5), ("pop_6_14", 6, 14), ("pop_15_17", 15, 17)):
        v = soma(A, a, b)
        if v is not None:
            D[k] = {2022: v}
    return D


def carregar_al():
    """Último valor de cada município de AL nos indicadores usados (V[cod][ind] = (ano, valor))."""
    inds = [i for i, *_ in CHAVES_PESO if not i.startswith("pop_")] + ["populacao_faixa_0_a_3_anos", "populacao_faixa_4_a_5_anos",
            "populacao_faixa_6_a_14_anos", "populacao_faixa_15_a_17_anos", "atendimento_pre_escola_matriculas_percentual", "pib_mil_reais_corrigido_ipca", "bolsa_familia_pessoas_7_a_17"]
    V = defaultdict(dict)
    for r in q("select codigo_ibge, indicador, valor, ano_referencia from (select m.codigo_ibge, c.indicador, c.valor, c.ano_referencia, "
               "row_number() over (partition by m.codigo_ibge, c.indicador order by c.ano_referencia desc) rn from observatorio.contexto_municipio c "
               "join observatorio.municipios m using (codigo_ibge) where m.uf='AL' and c.valor is not null and c.indicador in ("
               + ",".join(f"'{i}'" for i in inds) + ")) t where rn=1"):
        V[int(r["codigo_ibge"])][r["indicador"]] = float(r["valor"])
    for cod, d in V.items():
        for k, src in (("pop_0_3", "populacao_faixa_0_a_3_anos"), ("pop_4_5", "populacao_faixa_4_a_5_anos"),
                       ("pop_6_14", "populacao_faixa_6_a_14_anos"), ("pop_15_17", "populacao_faixa_15_a_17_anos")):
            if src in d:
                d[k] = d[src]
    return V


def pct(a, b, d=1):
    return None if not b or a is None else 100 * a / b


def variacao(S, ind, a0, a1):
    s = S.get(ind, {})
    return pct(s[a1] - s[a0], s[a0]) if a0 in s and a1 in s and s[a0] else None


def sg(v):
    return "—" if v is None else ("+" if v > 0 else "") + fmt(v, 1, p=True)


def sec_peso(nome, ibge, M, V):
    if int(ibge) not in V:
        return []
    out = ["## Peso e posição no Estado", "",
           f"Contexto: {nome}/AL (IBGE {ibge}) entre os {len(V)} municípios de Alagoas. A posição diz onde o município está no conjunto (1 = maior valor); **não é ranking de desempenho** e depende do sentido do indicador, indicado em cada linha.", "",
           f"| Indicador | {nome} | Soma dos municípios de AL | Parte de {nome} | Posição entre os {len(V)} |", "|---|---|---|---|---|"]
    for ind, rot, t in CHAVES_PESO:
        v = V[int(ibge)].get(ind)
        if v is None:
            out.append(f"| {rot} | — | | | sem dado |")
            continue
        col = [d[ind] for d in V.values() if ind in d]
        pos = 1 + sum(1 for x in col if x > v)
        d = 1 if t == "p" else 0
        if t == "n":
            tot = sum(col)
            out.append(f"| {rot} | {fmt(v)} | {fmt(tot)} | {fmt(100 * v / tot, 1, p=True)} | {pos}º de {len(col)} |")
        else:
            out.append(f"| {rot} | {f(v, d, t)} | mediana dos municípios: {f(statistics.median(col), d, t)} | | {pos}º de {len(col)} |")
    return out + [""]


def sec_idade(nome, M, AL, BR):
    A = idades(M)
    if any(v is None for v in A.values()):
        return []
    pop = M["populacao"][2022]
    out = ["## Faixas etárias: quantas pessoas, em cada idade", "",
           f"Contexto: {nome}/AL, Censo 2022 (IBGE). Cada idade vira a etapa em que a pessoa deveria estar; a faixa de idade própria é aproximação (corte etário do 1º ano em 31 de março não aplicado), não é matrícula.", "",
           "| Etapa (idade própria) | Pessoas | % da população |", "|---|---|---|"]
    for rot, a, b in ETAPAS_IDADE:
        s = soma(A, a, b)
        out.append(f"| {rot} | {fmt(s)} | {fmt(100 * s / pop, 1, p=True)} |")
    p25 = pop - soma(A, 0, 24)
    out.append(f"| 25 anos ou mais | {fmt(p25)} | {fmt(100 * p25 / pop, 1, p=True)} |")
    out += ["", "Idade a idade (pessoas): " + "; ".join(f"{i} ano{'s' if i != 1 else ''}: {fmt(A[i])}" if i else f"menos de 1 ano: {fmt(A[0])}" for i in range(25)) + ".", ""]
    # perfil etário em relação a AL/BR
    pa, pb = AL.get("populacao", {}).get(2022), BR.get("populacao", {}).get(2022)
    linhas = []
    for rot, k in (("0 a 3 anos", "populacao_faixa_0_a_3_anos"), ("4 e 5 anos", "populacao_faixa_4_a_5_anos"), ("6 a 14 anos", "populacao_faixa_6_a_14_anos"),
                   ("15 a 17 anos", "populacao_faixa_15_a_17_anos"), ("18 a 24 anos", "populacao_faixa_18_a_24_anos")):
        v, va, vb = M.get(k, {}).get(2022), AL.get(k, {}).get(2022), BR.get(k, {}).get(2022)
        if v and va and vb and pa and pb:
            linhas.append(f"| {rot} | {fmt(100 * v / pop, 1, p=True)} | {fmt(100 * va / pa, 1, p=True)} | {fmt(100 * vb / pb, 1, p=True)} |")
    if linhas:
        out += ["Parte de cada faixa na população:", "", f"| Faixa | {nome} | Alagoas | Brasil |", "|---|---|---|---|"] + linhas + [""]
    return out


def sec_dentro_fora(nome, M, AL, BR):
    A = idades(M)
    g = lambda i, a=2025: M.get(i, {}).get(a)
    out = ["## Dentro e fora da escola, por etapa", "",
           f"Contexto: {nome}/AL. **Duas medidas diferentes, que não se misturam**: (1) matrículas de 2025 do Censo Escolar (Inep) sobre a população de 2022 (cobertura de oferta; matrículas de crianças da faixa em todas as redes); (2) frequência à escola declarada no Censo Demográfico 2022 (IBGE), a base para estimar quem está fora. A diferença de ano e de fonte explica parte da distância entre elas.", "",
           "| Etapa | População (2022) | Matrículas da faixa (2025) | Cobertura de oferta | Frequência declarada (2022) | Fora da escola (estimativa) |", "|---|---|---|---|---|---|"]
    linhas = [("Creche, 0 a 3 anos", soma(A, 0, 3), g("matriculas_creche_ate_3_anos"), "frequencia_escolar_0_a_3_anos"),
              ("Pré-escola, 4 e 5 anos", soma(A, 4, 5), g("matriculas_pre_escola_4_a_5_anos"), "frequencia_escolar_4_a_5_anos"),
              ("6 a 14 anos", soma(A, 6, 14), None, "frequencia_escolar_6_a_14_anos"),
              ("15 a 17 anos", soma(A, 15, 17), None, "frequencia_escolar_15_a_17_anos")]
    for rot, pop, mat, fk in linhas:
        fr = M.get(fk, {}).get(2022)
        fora = pop * (100 - fr) / 100 if fr is not None and pop else None
        fora_s = "não se aplica (creche não é obrigatória; ver metas)" if rot.startswith("Creche") else fmt(fora)
        out.append(f"| {rot} | {fmt(pop)} | {fmt(mat) if mat else '—'} | {fmt(pct(mat, pop), 1, p=True) if mat else '—'} | {fmt(fr, 1, p=True)} | {fora_s} |")
    out += ["", "Leitura crítica:"]
    cr, pr = pct(g("matriculas_creche_ate_3_anos"), soma(A, 0, 3)), pct(g("matriculas_pre_escola_4_a_5_anos"), soma(A, 4, 5))
    if cr is not None:
        n60 = 0.6 * soma(A, 0, 3) - g("matriculas_creche_ate_3_anos")
        n50 = 0.5 * soma(A, 0, 3) - g("matriculas_creche_ate_3_anos")
        out.append(f"- **Creche:** cobertura de {fmt(cr, 1, p=True)}. Chegar a 60% (meta do PNE 2026–2036 para o país, aqui só referência) pede cerca de {fmt(max(n60, 0))} matrículas a mais; a referência de 50% do PNE 2014 pedia cerca de {fmt(max(n50, 0))}. Pela frequência declarada ({fmt(M.get('frequencia_escolar_0_a_3_anos', {}).get(2022), 1, p=True)}) o quadro é parecido.")
    if pr is not None:
        out.append(f"- **Pré-escola:** cobertura de {fmt(pr, 1, p=True)}; a universalização (100% dos 4 e 5 anos, em vigor desde 2016) pede cerca de {fmt(max(soma(A, 4, 5) - g('matriculas_pre_escola_4_a_5_anos'), 0))} matrículas a mais. A frequência declarada em 2022 ({fmt(M.get('frequencia_escolar_4_a_5_anos', {}).get(2022), 1, p=True)}) é maior que a cobertura de matrículas: parte das crianças de 5 anos já está no 1º ano do fundamental (conta como frequência, não como pré-escola), e as fontes e os anos são diferentes. Ler a cobertura como piso e a frequência como teto.")
    fr1517 = M.get("frequencia_escolar_15_a_17_anos", {}).get(2022)
    if fr1517 is not None:
        out.append(f"- **15 a 17 anos:** cerca de {fmt(soma(A, 15, 17) * (100 - fr1517) / 100)} adolescentes fora da escola em 2022 ({fmt(100 - fr1517, 1, p=True)}). É a etapa em que o Estado é o principal responsável; " + (f"só {fmt(M.get('frequenta_ensino_medio_15_a_17_percentual', {}).get(2022), 1, p=True)} estão no médio regular, o resto está atrasado no fundamental, na EJA ou fora." if M.get('frequenta_ensino_medio_15_a_17_percentual', {}).get(2022) is not None else "parte está atrasada no fundamental ou na EJA.") + "")
    fr614 = M.get("frequencia_escolar_6_a_14_anos", {}).get(2022)
    if fr614 is not None:
        out.append(f"- **6 a 14 anos:** a frequência é alta ({fmt(fr614, 1, p=True)}), mas ainda deixa cerca de {fmt(soma(A, 6, 14) * (100 - fr614) / 100)} crianças fora; perto da universalização, cada ponto percentual restante é busca ativa, não vaga nova.")
    out += ["- Os números de fora da escola são **estimativas por porcentagem declarada no Censo 2022**, com erro de amostra em município pequeno; não são lista de crianças.", ""]
    # trajetória das matrículas
    anos = list(range(2019, 2026))
    trs = [("Creche (até 3 anos)", "matriculas_creche_ate_3_anos"), ("Pré-escola (4 e 5 anos)", "matriculas_pre_escola_4_a_5_anos"),
           ("Anos iniciais", "matriculas_anos_iniciais_total"), ("Anos finais", "matriculas_anos_finais_total"), ("Ensino médio", "matriculas_medio_total"),
           ("Educação profissional (parte já contada no médio e na EJA)", "matriculas_profissional_total"), ("EJA (fundamental e médio)", "matriculas_eja_total"),
           ("Educação especial em classes comuns (já contada nas etapas)", "matriculas_especial_classes_comuns_total"), ("Educação básica (total)", "matriculas_basica_total")]
    out += ["### Matrículas por etapa, todas as redes, 2019 a 2025", "", f"Contexto: {nome}/AL, Censo Escolar (Inep), todas as redes.", "",
            "| Etapa | " + " | ".join(map(str, anos)) + " | Variação 2019–2025 |", "|---|" + "---|" * (len(anos) + 1)]
    for rot, k in trs:
        if k in M:
            v = variacao(M, k, 2019, 2025)
            out.append(f"| {rot} | " + " | ".join(fmt(M[k].get(a)) for a in anos) + f" | {sg(v)} |")
    return out + [""]


def sec_demanda(nome, M, AL):
    n = M.get("nascidos_vivos", {})
    if not n or 2015 not in n or 2024 not in n:
        return []
    out = ["## Demanda futura: nascimentos que chegam às escolas", "",
           f"Contexto: {nome}/AL. Cada ano de nascimento (Registro Civil, IBGE, pela residência da mãe) entra na creche no próprio ano, na pré-escola quatro anos depois e no 1º ano seis anos depois. Não conta migração, mudança de rede ou criança que vem de fora.", "",
           "| Nasceram em | Nascidos vivos | Variação sobre 2015 | Entram na pré-escola em | Entram no 1º ano em |", "|---|---|---|---|---|"]
    for a in range(2015, 2025):
        if a in n:
            out.append(f"| {a} | {fmt(n[a])} | {sg(pct(n[a] - n[2015], n[2015]))} | {a + 4} | {a + 6} |")
    na = AL.get("nascidos_vivos", {})
    out += ["", "Leitura crítica:",
            f"- Entre 2015 e 2024 os nascimentos no município variaram {sg(pct(n[2024] - n[2015], n[2015]))}"
            + (f" (Alagoas: {sg(pct(na[2024] - na[2015], na[2015]))})." if 2015 in na and 2024 in na else "."),
            f"- A coorte nascida em 2024 ({fmt(n[2024])}) chega ao 1º ano em 2030 e à pré-escola em 2028; a de 2019 ({fmt(n.get(2019))}) entra no 1º ano em 2025.",
            "- Menos nascimentos **não reduzem automaticamente o custo**: a creche e a pré-escola ainda precisam crescer para cumprir as metas, e salas vazias em bairros que perdem crianças convivem com falta de vaga em outros. A redistribuição de vagas no território precisa de dado por bairro ou escola, que esta base não traz.",
            "- O último ano pode estar incompleto no Registro Civil; tratar 2024 como provisório.", ""]
    return out


def sec_adultos(nome, M, AL, BR):
    A = idades(M)
    if any(v is None for v in A.values()) or "populacao" not in M:
        return []
    pop = M["populacao"][2022]
    p25 = pop - soma(A, 0, 24)
    p15 = pop - soma(A, 0, 14)
    g = lambda k: M.get(k, {}).get(2022)
    sem = g("instrucao_25_mais_sem_instrucao_e_fundamental_incompleto_percentual")
    fund = g("instrucao_25_mais_fundamental_completo_e_medio_incompleto_percentual")
    anal = g("analfabetismo_taxa_total_total")
    a60 = g("analfabetismo_taxa_60_anos_ou_mais_total")
    eja = M.get("matriculas_eja_total", {}).get(2025)
    out = ["## Adultos, analfabetismo e EJA", "",
           f"Contexto: {nome}/AL, Censo 2022 e Censo Escolar 2025. O Estado e os municípios dividem a oferta de EJA; este bloco dimensiona o público que ela poderia atender. População de 25 anos ou mais = população total − 0 a 24 anos (cálculo próprio).", "",
           "| Medida | Valor |", "|---|---|", f"| População de 25 anos ou mais | {fmt(p25)} |"]
    if sem is not None:
        out.append(f"| Adultos 25+ sem instrução ou fundamental incompleto | {fmt(sem, 1, p=True)}, cerca de {fmt(p25 * sem / 100)} pessoas |")
    if sem is not None and fund is not None:
        out.append(f"| Adultos 25+ sem o ensino médio completo (sem instrução, fundamental incompleto ou completo, médio incompleto) | {fmt(sem + fund, 1, p=True)}, cerca de {fmt(p25 * (sem + fund) / 100)} pessoas |")
    if anal is not None:
        out.append(f"| Analfabetos de 15 anos ou mais | {fmt(anal, 1, p=True)}, cerca de {fmt(p15 * anal / 100)} pessoas (base de 15+: {fmt(p15)}) |")
    if a60 is not None:
        out.append(f"| Analfabetismo, 60 anos ou mais | {fmt(a60, 1, p=True)} |")
    if eja:
        out.append(f"| Matrículas de EJA em 2025 (todas as redes) | {fmt(eja)} ({fmt(variacao(M, 'matriculas_eja_total', 2019, 2025), 1, p=True)} desde 2019) |")
        if sem is not None:
            out.append(f"| EJA ÷ adultos 25+ sem fundamental completo | {fmt(100 * eja / (p25 * sem / 100), 1, p=True)} |")
    out += ["", "Leitura crítica:"]
    if eja and sem is not None:
        out.append(f"- A EJA atende uma fração pequena do público potencial ({fmt(100 * eja / (p25 * sem / 100), 1, p=True)} só dos adultos 25+ sem fundamental completo)" + (" e encolheu desde 2019" if (variacao(M, 'matriculas_eja_total', 2019, 2025) or 0) < 0 else " e cresceu desde 2019") + ". Por que a procura é baixa os dados não dizem (hipóteses a verificar: horário, trabalho, desmotivação, oferta longe de casa).")
    if a60 is not None and anal is not None and a60 > anal:
        out.append(f"- O analfabetismo é bem maior entre os mais velhos ({fmt(a60, 1, p=True)} aos 60+ contra {fmt(anal, 1, p=True)} aos 15+): a ação muda conforme a faixa (alfabetização de idosos, qualificação de 30 a 59 anos, retorno de jovens de 18 a 24).")
    out.append("")
    return out


def sec_equidade(nome, M, AL, BR):
    g = lambda k: M.get(k, {}).get(2022)
    out = ["## Equidade: cor ou raça e deficiência", "",
           f"Contexto: {nome}/AL, Censo 2022. Recortes pequenos (poucos moradores de uma cor ou raça no município) oscilam muito; a diferença entre grupos é um sinal, não uma causa.", "",
           "| Indicador | Pretos | Pardos | Brancos | Razão pretos/brancos |", "|---|---|---|---|---|"]
    linhas = [("Renda mediana por pessoa do domicílio (R$ de 2025)", "renda_domiciliar_per_capita_mediana_{}_corrigido_ipca", 0, "r"),
              ("Analfabetismo, 15 anos ou mais", "analfabetismo_taxa_total_{}", 1, "p"),
              ("Anos de estudo, 25 anos ou mais", "anos_estudo_medio_25_anos_ou_mais_{}", 1, "n"),
              ("Anos de estudo, 18 a 24 anos", "anos_estudo_medio_18_a_24_anos_{}", 1, "n"),
              ("Frequência à escola, 6 a 14 anos", "frequencia_escolar_6_a_14_anos_{}", 1, "p"),
              ("Frequência à escola, 15 a 17 anos", "frequencia_escolar_15_a_17_anos_{}", 1, "p")]
    for rot, mold, d, t in linhas:
        v = [g(mold.format(c)) for c in ("preta", "parda", "branca")]
        if all(x is None for x in v):
            continue
        r = f"{v[0] / v[2]:.2f}".replace(".", ",") if v[0] is not None and v[2] else "—"
        out.append(f"| {rot} | {f(v[0], d, t)} | {f(v[1], d, t)} | {f(v[2], d, t)} | {r} |")
    out += [""]
    pcd = g("populacao_2_mais_pessoa_com_deficiencia_percentual")
    pop = M.get("populacao", {}).get(2022)
    com, sem = g("escolarizacao_taxa_6_a_14_anos_pessoa_com_deficiencia"), g("escolarizacao_taxa_6_a_14_anos_pessoa_sem_deficiencia")
    out += ["### Pessoas com deficiência", ""]
    if pcd is not None and pop:
        out.append(f"- {fmt(pcd, 1, p=True)} da população de 2 anos ou mais tem deficiência, cerca de {fmt(pop * pcd / 100)} pessoas (aproximação sobre a população total).")
    if com is not None and sem is not None:
        out.append(f"- Escolarização de 6 a 14 anos: {fmt(com, 1, p=True)} com deficiência contra {fmt(sem, 1, p=True)} sem, diferença de {fmt(sem - com, 1)} pontos. Com a estimativa de 6 a 14 anos em {fmt(soma(idades(M), 6, 14))} pessoas, uma parcela ainda fora da escola é de crianças com deficiência.")
    ec = M.get("matriculas_especial_classes_comuns_total", {})
    if 2019 in ec and 2025 in ec:
        out.append(f"- Matrículas de educação especial em classes comuns (inclusão): {fmt(ec[2019])} em 2019 e {fmt(ec[2025])} em 2025 ({sg(pct(ec[2025] - ec[2019], ec[2019]))}), enquanto a matrícula total da educação básica caiu. É provável que a demanda por apoio (profissional de apoio, sala de recursos, acessibilidade) cresça no mesmo ritmo; o Censo Escolar não mede se esse apoio existe.")
    return out + [""]


def sec_vulnerabilidade(nome, M, AL, BR):
    g = lambda k: (max(M[k].items())[1] if M.get(k) else None)
    ga = lambda k: (max(M[k]) if M.get(k) else None)
    A = idades(M)
    out = ["## Vulnerabilidade e território", "",
           f"Contexto: {nome}/AL. Registros administrativos (Cadastro Único, Bolsa Família, BPC) e Censo 2022. A população de referência é a de 2022 em todos os anos, então percentuais recentes podem passar de 100% de um grupo se a população mudou; ler tendência, não valor exato.", "",
           "| Medida | Valor |", "|---|---|"]
    fam, pob, meio = g("cadunico_familias"), g("cadunico_familias_pobreza"), g("cadunico_familias_ate_meio_salario")
    if fam:
        out.append(f"| Famílias no Cadastro Único ({ga('cadunico_familias')}) | {fmt(fam)} |")
        if pob:
            out.append(f"| Famílias em pobreza no Cadastro | {fmt(pob)} ({fmt(100 * pob / fam, 1, p=True)} do Cadastro) |")
        if meio:
            out.append(f"| Famílias com renda até meio salário por pessoa | {fmt(meio)} ({fmt(100 * meio / fam, 1, p=True)} do Cadastro) |")
    bf = g("bolsa_familia_pessoas_7_a_17")
    p717 = soma(A, 7, 17) if all(v is not None for v in A.values()) else None
    if bf and p717:
        out.append(f"| Pessoas de 7 a 17 anos no Bolsa Família ({ga('bolsa_familia_pessoas_7_a_17')}) | {fmt(bf)}, cerca de {fmt(100 * bf / p717, 0, p=True)} da população de 7 a 17 anos |")
    fa = g("bolsa_familia_frequencia_acompanhada_percentual")
    if fa is not None:
        out.append(f"| Frequência escolar acompanhada (Bolsa Família) | {fmt(fa, 1, p=True)}: mede o acompanhamento feito, não a frequência |")
    bpc, bpcd = g("bpc_beneficiarios"), g("bpc_beneficiarios_deficiencia")
    if bpc:
        out.append(f"| Beneficiários do BPC | {fmt(bpc)}" + (f", dos quais {fmt(bpcd)} com deficiência" if bpcd else "") + " |")
    rural = g("populacao_percentual_rural")
    if rural is not None:
        out.append(f"| População rural | {fmt(rural, 1, p=True)} |")
    fav = M.get("favelas", {}).get(2022)
    if fav is not None:
        out.append(f"| Favelas e comunidades urbanas | {fmt(fav)} |")
    des = [M.get(k, {}).get(2022) for k in ("deslocamento_trabalho_mais_de_uma_hora_ate_duas_horas", "deslocamento_trabalho_mais_de_duas_horas_ate_quatro_horas", "deslocamento_trabalho_mais_de_quatro_horas")]
    if all(v is not None for v in des):
        out.append(f"| Ida ao trabalho com mais de 1 hora (% de quem trabalha fora de casa) | {fmt(sum(des), 1, p=True)} |")
    for r, k in (("Matrículas rurais, anos iniciais", "matriculas_anos_iniciais_rural"), ("Matrículas rurais, anos finais", "matriculas_anos_finais_rural"), ("Matrículas rurais, ensino médio", "matriculas_medio_rural")):
        v = M.get(k, {}).get(2025)
        if v is not None:
            out.append(f"| {r} (2025) | {fmt(v)} |")
    out += ["", "Leitura crítica:",
            "- Bolsa Família e Cadastro Único indicam **onde a rede escolar também é rede de proteção**: alimentação, material e busca ativa pesam mais onde a parte de crianças de famílias cadastradas é alta.",
            "- Esta base não traz transporte escolar, nem a distância da casa à escola; só a parte rural e o deslocamento ao trabalho (aproximação, não é o trajeto escolar).", ""]
    return out


def sec_financas_critica(nome, M, AL, BR, V, ibge):
    out = ["## Finanças: leitura crítica", "",
           f"Contexto: {nome}/AL. Cálculos próprios sobre despesa declarada pelo município (Tesouro/SICONFI e SIOPE) e PIB do IBGE. Valores em R$ de 2025 (IPCA).", ""]
    linhas = []
    pop = M.get("populacao", {}).get(2022)
    des = M.get("despesa_educacao_liquidada_corrigido_ipca", {})
    gal = M.get("gasto_aluno_tesouro_liquidado_corrigido_ipca", {})
    saude = M.get("despesa_saude_liquidada_corrigido_ipca", {})
    pib = M.get("pib_mil_reais_corrigido_ipca", {})
    if 2019 in des and 2025 in des:
        linhas.append(f"- Despesa liquidada em educação: {fmt(des[2019] / 1e6, 1)} milhões (2019) → {fmt(des[2025] / 1e6, 1)} milhões (2025), {sg(pct(des[2025] - des[2019], des[2019]))} em termos reais.")
    if 2019 in gal and 2025 in gal:
        linhas.append(f"- Gasto por aluno: {f(gal[2019], 0, 'r')} → {f(gal[2025], 0, 'r')} ({sg(pct(gal[2025] - gal[2019], gal[2019]))}). Como o gasto inclui inativos e outras despesas, e o aluno do denominador é o da rede, mudança grande de matrícula distorce o número; não use como custo de uma vaga.")
    ms = AL.get("gasto_aluno_municipios_liquidado_corrigido_ipca", {})
    if 2025 in gal and 2025 in ms:
        linhas.append(f"- Contra os municípios de Alagoas somados em 2025 ({f(ms[2025], 0, 'r')}), o gasto por aluno do município está {sg(pct(gal[2025] - ms[2025], ms[2025]))} em relação a eles.")
    if pop and 2025 in des:
        linhas.append(f"- Despesa em educação por habitante (população de 2022): {f(des[2025] / pop, 0, 'r')} ao ano.")
    if 2025 in des and 2025 in saude:
        linhas.append(f"- Educação gasta {fmt(des[2025] / saude[2025], 2)} vez(es) a despesa em saúde (liquidada, 2025).")
    if pop and 2023 in pib:
        pc = pib[2023] * 1000 / pop
        pa = AL.get("pib_mil_reais_corrigido_ipca", {}).get(2023)
        popal = AL.get("populacao", {}).get(2022)
        linhas.append(f"- PIB por habitante (2023, população de 2022): {f(pc, 0, 'r')}" + (f"; Alagoas: {f(pa * 1000 / popal, 0, 'r')}" if pa and popal else "") + ".")
    mde = M.get("aplicacao_mde_percentual", {})
    if mde:
        a = max(mde)
        linhas.append(f"- Aplicação em ensino: {fmt(mde[a], 2, p=True)} em {a}, **{fmt(mde[a] - 25, 2)} ponto(s) acima do mínimo de 25%**" + (" (margem muito estreita: uma pequena revisão de receita ou despesa muda a conclusão)." if mde[a] - 25 < 1.5 else "."))
    fr = M.get("fundeb_remuneracao_percentual", {})
    if fr:
        a = max(fr)
        linhas.append(f"- Fundeb em remuneração: {fmt(fr[a], 2, p=True)} em {a} (mínimo 70%).")
    va = M.get("vaar_valor_corrigido_ipca", {})
    if va and des:
        a = max(a for a in va if a in des) if any(a in des for a in va) else None
        if a:
            linhas.append(f"- Complementação VAAR de {a}: {f(va[a], 0, 'r')}, {fmt(100 * va[a] / des[a], 1, p=True)} da despesa em educação do ano.")
    out += linhas + ["",
            "- **Capacidade fiscal total não está aqui**: faltam receita própria, transferências e Fundeb/VAAF por município. Sem elas não se sabe o quanto do gasto é esforço do município e quanto é transferência.",
            "- Município que não declarou despesa fica sem valor: ausência não é zero.", ""]
    return out



def sec_porte(V):
    faixas = [("até 10 mil", 0, 10000), ("10 a 20 mil", 10000, 20000), ("20 a 50 mil", 20000, 50000), ("50 a 100 mil", 50000, 100000), ("100 mil ou mais", 100000, 1e12)]
    tot = sum(d.get("populacao", 0) for d in V.values())
    out = ["## Perfil por porte do município", "",
           "Contexto: Alagoas (UF 27), 102 municípios agrupados por população do Censo 2022. Percentuais são ponderados pela população do grupo (não média simples). Serve para ver onde estão as crianças e onde estão as carências: o desenho da assistência do Estado muda conforme o porte.", "",
           "| Porte | Municípios | População | % do Estado | 0 a 3 | 4 e 5 | 6 a 14 | 15 a 17 | Rural | Analfabet. 15+ | Cadastro Único | Cobertura de creche | Gasto/aluno (mediana) | Sem gasto declarado |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    def pond(ds, ind, peso):
        xs = [(d[ind], d[peso]) for d in ds if ind in d and peso in d]
        return sum(a * b for a, b in xs) / sum(b for _, b in xs) if xs else None
    for rot, lo, hi in faixas:
        ds = [d for d in V.values() if lo <= d.get("populacao", 0) < hi]
        if not ds:
            continue
        pp = sum(d["populacao"] for d in ds)
        g = sorted(d["gasto_aluno_tesouro_liquidado_corrigido_ipca"] for d in ds if "gasto_aluno_tesouro_liquidado_corrigido_ipca" in d)
        out.append(f"| {rot} | {len(ds)} | {fmt(pp)} | {fmt(100 * pp / tot, 1, p=True)} | {fmt(sum(d.get('pop_0_3', 0) for d in ds))} | {fmt(sum(d.get('pop_4_5', 0) for d in ds))} | {fmt(sum(d.get('pop_6_14', 0) for d in ds))} | {fmt(sum(d.get('pop_15_17', 0) for d in ds))} | "
                   f"{fmt(pond(ds, 'populacao_percentual_rural', 'populacao'), 1, p=True)} | {fmt(pond(ds, 'analfabetismo_taxa_total_total', 'populacao'), 1, p=True)} | {fmt(pond(ds, 'cadunico_pessoas_percentual_populacao', 'populacao'), 0, p=True)} | "
                   f"{fmt(pond(ds, 'atendimento_creche_matriculas_percentual', 'pop_0_3'), 1, p=True)} | {f(statistics.median(g), 0, 'r') if g else '—'} | {len(ds) - len(g)} |")
    ordem = sorted((d.get("populacao", 0), cod) for cod, d in V.items())[::-1]
    out += ["", "### Concentração da demanda", ""]
    for k in (1, 5, 10, 20):
        cods = [c for _, c in ordem[:k]]
        linha = []
        for ind, rot in (("populacao", "população"), ("pop_0_3", "crianças de 0 a 3"), ("pop_6_14", "6 a 14 anos"), ("pop_15_17", "15 a 17 anos")):
            tt = sum(d.get(ind, 0) for d in V.values())
            linha.append(f"{fmt(100 * sum(V[c].get(ind, 0) for c in cods) / tt, 0, p=True)} da {rot}" if ind == "populacao" else f"{fmt(100 * sum(V[c].get(ind, 0) for c in cods) / tt, 0, p=True)} de {rot}")
        out.append(("- O maior município" if k == 1 else f"- Os {k} maiores municípios") + " (por população) concentra" + ("" if k == 1 else "m") + " " + ", ".join(linha) + ".")
    out += ["", "Leitura crítica:",
            "- A maior parte dos municípios é pequena, mas a maior parte das crianças está nos maiores: ação em escala (creche, médio, EJA) e ação sobre carência (rural, analfabetismo, renda) apontam para listas de municípios diferentes.",
            "- Cobertura de creche alta em município pequeno deve ser lida com cautela: matrículas de 2025 sobre população de 2022, com poucas crianças, e matrículas de crianças mais velhas na creche inflam o percentual.",
            "- Município pequeno tem rede pequena: poucas escolas, indicadores que oscilam de um ano para outro e pouca equipe técnica; pede apoio de gestão, mais que de vagas.",
            "- Gasto por aluno e despesa são declarados pelo município; onde faltam, a comparação some. A coluna \"Sem gasto declarado\" mostra quantos.", ""]
    return out


def tabelas_municipios(V, nomes):
    lab1 = [("populacao", "População", 0, "n"), ("pop_0_3", "0 a 3", 0, "n"), ("pop_4_5", "4 e 5", 0, "n"), ("pop_6_14", "6 a 14", 0, "n"), ("pop_15_17", "15 a 17", 0, "n"),
            ("atendimento_creche_matriculas_percentual", "Cobertura creche", 1, "p"), ("atendimento_pre_escola_matriculas_percentual", "Cobertura pré", 1, "p")]
    lab2 = [("populacao", "População", 0, "n"), ("populacao_percentual_rural", "Rural", 0, "p"), ("renda_domiciliar_per_capita_mediana_total_corrigido_ipca", "Renda mediana (R$ 2025)", 0, "r"),
            ("analfabetismo_taxa_total_total", "Analfabet. 15+", 1, "p"), ("cadunico_pessoas_percentual_populacao", "Cadastro Único", 0, "p"),
            ("gasto_aluno_tesouro_liquidado_corrigido_ipca", "Gasto/aluno (R$ 2025)", 0, "r")]
    out = []
    for tit, lab, nota in (("Os 102 municípios: crianças por faixa e cobertura de creche e pré-escola", lab1, "Cobertura = matrículas da faixa (Censo Escolar, todas as redes) sobre a população do Censo 2022."),
                           ("Os 102 municípios: carências e gasto", lab2, "Gasto por aluno é declarado pelo município (vazio onde não declarou) e inclui inativos e outras despesas; não use para ranquear.")):
        out += ["", f"## {tit}", "", f"Contexto: Alagoas (UF 27). Ordem alfabética, não é ranking. Último ano de cada município. {nota}", "",
                "| Município | IBGE | " + " | ".join(c[1] for c in lab) + " |", "|---|---|" + "---|" * len(lab)]
        for cod in sorted(nomes, key=lambda c: nomes[c]):
            out.append(f"| {nomes[cod]} | {cod} | " + " | ".join(f(V.get(int(cod), {}).get(i), d, t) for i, _, d, t in lab) + " |")
    return out + [""]



def vizinhos_secao(nome, M, codigos):
    cols = [("populacao", "População", 0, "n"), ("densidade", "Hab./km²", 0, "n"), ("populacao_percentual_rural", "Rural", 0, "p"),
            ("populacao_faixa_0_a_3_anos", "0 a 3 anos", 0, "n"), ("populacao_faixa_4_a_5_anos", "4 e 5 anos", 0, "n"),
            ("populacao_faixa_6_a_14_anos", "6 a 14 anos", 0, "n"),
            ("renda_domiciliar_per_capita_mediana_total_corrigido_ipca", "Renda mediana (R$ 2025)", 0, "r"),
            ("analfabetismo_taxa_total_total", "Analfabet. 15+", 1, "p"),
            ("cadunico_pessoas_percentual_populacao", "Cadastro Único", 0, "p"),
            ("gasto_aluno_tesouro_liquidado_corrigido_ipca", "Gasto/aluno (R$ 2025)", 0, "r")]
    ids = ",".join(str(int(c)) for c in codigos)
    nomes = {int(r["codigo_ibge"]): r["nome"] for r in q(f"select codigo_ibge, nome from observatorio.municipios where codigo_ibge in ({ids})")}
    out = ["## Municípios ao lado (Região Metropolitana)", "",
           f"Contexto: {nome}/AL e municípios vizinhos menores da Região Metropolitana de Maceió, mesmos indicadores, último ano de cada um. A comparação mostra o tamanho relativo e o perfil: parte da demanda de Maceió (renda, programas sociais) se parece mais com a dos vizinhos do que com a das outras capitais. Cada município vizinho tem rede própria; aqui só entra o retrato do território.", "",
           "| Município | " + " | ".join(c[1] for c in cols) + " |", "|---|" + "---|" * len(cols)]
    for cod in [None] + list(codigos):
        S = M if cod is None else serie("contexto_municipio", "codigo_ibge", int(cod))
        rot = nome if cod is None else nomes[int(cod)]
        out.append(f"| {rot} | " + " | ".join(f(ultimo(S, i)[1], d, t) for i, _, d, t in cols) + " |")
    out += ["", "Gasto por aluno: declarado pelo município, sem dado onde não declarou; não use para ranquear (inclui inativos e outras despesas).", ""]
    return out


def estado(saida):
    AL, BR = serie("contexto_uf", "local", "'AL'"), serie("contexto_uf", "local", "'BR'")
    ctx = "Contexto: Alagoas (UF 27) e o Brasil."
    R = ["# Alagoas: demografia e finanças do estado, do Nordeste e do Brasil", "",
         f"{ctx} Retrato do estado ao lado do Brasil e dos estados do Nordeste, e uma tabela com os 102 municípios. Serve para situar cada município no conjunto e para dimensionar o estado. Mesmos números das abas Demografia e Financiamento do Observatório.", "",
         "## Como ler", "",
         "- Censo 2022 é retrato de um momento. Dinheiro em R$ de 2025 (IPCA). Despesa e gasto por aluno dos estados vêm da rede estadual, incluindo ensino superior estadual: **não compare com municípios**. A linha dos municípios somados de Alagoas compara com o município.",
         "- Percentuais do estado e do Brasil nunca são média dos municípios. \"—\" é sem dado, nunca zero.", "",
         "## Alagoas e Brasil"]
    linhas = POPULACAO + IDADE + ESCOLA + RENDA + DOMICILIO + FINANCAS + LIMITES
    out = ["", "| Indicador | Alagoas | Brasil |", "|---|---|---|"]
    for ind, rot, d, t in linhas:
        a, v = ultimo(AL, ind)
        if v is None:
            continue
        out.append(f"| {rot} | {f(v, d, t)} ({a}) | {f(BR.get(ind, {}).get(a), d, t)} |")
    R += out + [""]
    R += tabela_serie("Séries anuais de Alagoas e do Brasil", SERIES, {k: v for k, v in AL.items()}, AL, BR, "Alagoas")
    # Nordeste
    ne = ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"]
    col = [("populacao", "População", 0, "n"), ("densidade", "Hab./km²", 1, "n"), ("renda_domiciliar_per_capita_mediana_total_corrigido_ipca", "Renda mediana (R$ 2025)", 0, "r"),
           ("analfabetismo_taxa_total_total", "Analfabet. 15+", 1, "p"), ("instrucao_25_mais_superior_completo_percentual", "Superior completo 25+", 1, "p"),
           ("cadunico_pessoas_percentual_populacao", "Cadastro Único", 0, "p"), ("domicilios_com_internet", "Com internet", 1, "p"),
           ("atendimento_creche_matriculas_percentual", "Creche", 1, "p"), ("atendimento_pre_escola_matriculas_percentual", "Pré-escola", 1, "p")]
    U = {u: serie("contexto_uf", "local", f"'{u}'") for u in ne + ["BR"]}
    R += ["## Alagoas entre os estados do Nordeste", "", f"{ctx} Último ano de cada indicador.", "",
          "| Estado | " + " | ".join(c[1] for c in col) + " |", "|---|" + "---|" * len(col)]
    for u in ne + ["BR"]:
        R.append(f"| {'Brasil' if u == 'BR' else u} | " + " | ".join(f(ultimo(U[u], i)[1], d, t) for i, _, d, t in col) + " |")
    R += [""]
    V = carregar_al()
    nomes = {int(r["codigo_ibge"]): r["nome"] for r in q("select codigo_ibge, nome from observatorio.municipios where uf='AL'")}
    R += sec_idade("Alagoas", AL, AL, BR) + sec_dentro_fora("Alagoas", AL, AL, BR) + sec_demanda("Alagoas", AL, AL) + sec_adultos("Alagoas", AL, AL, BR) + sec_equidade("Alagoas", AL, AL, BR)
    R += sec_porte(V) + tabelas_municipios(V, nomes)
    R += ["", "## Cuidados com os dados (do dicionário)", ""] + cuidados([i for g in (POPULACAO, ESCOLA, RENDA, DOMICILIO, FINANCAS, LIMITES) for i, *_ in g]) + [""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas")


if __name__ == "__main__":
    if sys.argv[1] == "municipio":
        municipio(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    else:
        estado(sys.argv[2])

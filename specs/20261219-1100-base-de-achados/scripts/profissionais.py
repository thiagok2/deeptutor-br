#!/usr/bin/env python3
"""Profissionais da educação (docentes, formação, vínculo, salário RAIS) em .md. Só leitura. Mesmos indicadores do catálogo (grupos
"Formação e vínculo dos docentes" e "Salário e vínculos (RAIS)").

Uso:
  profissionais.py municipio IBGE "Nome" SAIDA.md
  profissionais.py estado SAIDA.md
"""
import os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contexto_territorio import q, fmt, serie, DIC  # noqa: E402

ETAPAS = [("creche", "Creche"), ("pre_escola", "Pré-escola"), ("anos_iniciais", "Anos iniciais"), ("anos_finais", "Anos finais"), ("medio", "Ensino médio"), ("eja", "EJA")]
FORM_ETAPAS = [("educacao_infantil", "Educação infantil"), ("anos_iniciais", "Anos iniciais"), ("anos_finais", "Anos finais"), ("medio", "Ensino médio"),
               ("eja_fundamental", "EJA fundamental"), ("eja_medio", "EJA médio")]
VINC = [("efetivo", "Efetivo"), ("temporario", "Temporário"), ("terceirizado", "Terceirizado"), ("clt", "CLT")]
RAIS_CAT = [("rais_professores", "Professores (todas as etapas)"), ("rais_professores_infantil", "Professores da educação infantil"),
            ("rais_professores_fundamental", "Professores do fundamental e da EJA"), ("rais_professores_medio", "Professores do ensino médio"),
            ("rais_professores_especial", "Professores de alunos com deficiência"), ("rais_pedagogico_gestao", "Pedagógico e gestão"),
            ("rais_apoio_estudante", "Apoio ao estudante")]
ANOS = list(range(2019, 2026))


def f(v, d=0, t="n"):
    return fmt(v, d, p=(t == "p"), rs=(t == "r"))


def g(S, ind, a):
    return S.get(ind, {}).get(a)


def sg(v, d=1):
    return "—" if v is None else ("+" if v > 0 else "") + fmt(v, d, p=True)


def pct_var(S, ind, a0, a1):
    x0, x1 = g(S, ind, a0), g(S, ind, a1)
    return None if not x0 or x1 is None else 100 * (x1 - x0) / x0


def comuns(nome, ctx):
    return [f"- Contexto: {ctx}. Docentes e formação: Censo Escolar (Inep). Vínculo: Censo Escolar 2024 (Sinopse). Salário e vínculos: RAIS/CAGED (base do NEES). Dinheiro em R$ de 2025 (IPCA).",
            "- **Docente é contado em cada etapa em que leciona**: a soma das etapas passa do total, e \"alunos por docente\" calculado aqui **subestima** a razão real quando há docente em mais de uma etapa.",
            "- **Formação adequada** é percentual de **docências** (professor × turma × disciplina), não de professores. \"Adequada\" é a definição do Inep (licenciatura ou bacharelado com complementação pedagógica na disciplina); \"sem superior\" é a docência sem curso superior.",
            "- **Vínculo** (efetivo, temporário, terceirizado, CLT) vem do Censo 2024 e só existe para a rede municipal; um professor pode ter mais de um vínculo.",
            "- **Salário da RAIS não é o piso do magistério nem a tabela da rede**: mistura rede pública e privada, conta o vínculo no município do empregador (a rede estadual pode aparecer na capital) e tem **quebra de série a partir de 2022** (a rede pública passou a ser declarada de forma mais completa, hipótese não confirmada). Compare municípios no mesmo ano; **não leia 2022 em diante como tendência**. \"Vínculos\" da RAIS não são pessoas nem docentes do Censo.",
            "- \"—\" é sem dado, nunca zero. Município com menos de 5 vínculos na RAIS fica sem salário (sigilo)."]


def tab_docentes(nome, ctx, M):
    out = ["### Docentes por etapa e rede, 2019 a 2025", "", f"Contexto: {ctx}, Censo Escolar. Docentes da rede municipal; entre parênteses, o total de todas as redes em 2025.", "",
           "| Etapa | " + " | ".join(map(str, ANOS)) + " | Variação 2019–2025 | Total 2025 |", "|---|" + "---|" * (len(ANOS) + 2)]
    for k, rot in ETAPAS:
        ind = f"docentes_{k}_municipal"
        if ind in M and any(g(M, ind, a) for a in ANOS):
            out.append(f"| {rot} | " + " | ".join(f(g(M, ind, a)) for a in ANOS) + f" | {sg(pct_var(M, ind, 2019, 2025))} | {f(g(M, f'docentes_{k}_total', 2025))} |")
    ind = "docentes_basica_municipal"
    out.append(f"| **Educação básica** | " + " | ".join(f(g(M, ind, a)) for a in ANOS) + f" | {sg(pct_var(M, ind, 2019, 2025))} | {f(g(M, 'docentes_basica_total', 2025))} |")
    return out + [""]


def tab_razao(nome, ctx, M, AL, BR):
    out = ["### Alunos por docente (rede municipal)", "",
           f"Contexto: {ctx}. Matrículas da rede municipal ÷ docentes da rede municipal na etapa, Censo Escolar 2025 (2019 entre parênteses). Subestima onde o docente atua em mais de uma etapa. Alagoas e Brasil: o mesmo cálculo com as redes municipais somadas.", "",
           f"| Etapa | {nome} 2025 (2019) | Alagoas 2025 | Brasil 2025 |", "|---|---|---|---|"]
    for k, rot in ETAPAS:
        def r(S, a):
            d, m = g(S, f"docentes_{k}_municipal", a), g(S, f"matriculas_{k}_municipal", a)
            return m / d if d and m is not None else None
        v, v0 = r(M, 2025), r(M, 2019)
        if v is not None:
            out.append(f"| {rot} | {fmt(v, 1)} ({fmt(v0, 1)}) | {fmt(r(AL, 2025), 1)} | {fmt(r(BR, 2025), 1)} |")
    return out + [""]


def tab_formacao(nome, ctx, M, AL, BR):
    out = ["### Formação dos docentes (percentual de docências)", "", f"Contexto: {ctx}, Censo Escolar, 2025 (série 2023–2025 entre parênteses para a rede municipal).", "",
           f"| Etapa | Rede | Formação adequada | Sem curso superior | Alagoas, adequada (municipal) | Brasil, adequada (municipal) |", "|---|---|---|---|---|---|"]
    for k, rot in FORM_ETAPAS:
        for rede, rl in (("municipal", "Municipal"), ("estadual", "Estadual")):
            a, s = f"formacao_adequada_{k}_{rede}_percentual", f"formacao_sem_superior_{k}_{rede}_percentual"
            if g(M, a, 2025) is None and g(M, s, 2025) is None:
                continue
            ser = " → ".join(fmt(g(M, a, y), 1, p=True) for y in (2023, 2024, 2025) if g(M, a, y) is not None)
            out.append(f"| {rot} | {rl} | {fmt(g(M, a, 2025), 1, p=True)} ({ser}) | {fmt(g(M, s, 2025), 1, p=True)} | "
                       f"{fmt(g(AL, a, 2025), 1, p=True) if rede == 'municipal' else '—'} | {fmt(g(BR, a, 2025), 1, p=True) if rede == 'municipal' else '—'} |")
    return out + [""]


def tab_vinculo(nome, ctx, M, AL, BR):
    out = ["### Vínculo dos professores da rede municipal (Censo 2024)", "", f"Contexto: {ctx}, rede municipal, 2024. Um professor pode ter mais de um vínculo; percentuais não somam 100%. **Alagoas e Brasil não têm esse indicador nesta base** (só municípios); para o conjunto dos municípios de Alagoas, ver o arquivo estadual de profissionais.", "",
           f"| Etapa | " + " | ".join(r for _, r in VINC) + " |", "|---|" + "---|" * len(VINC)]
    for k, rot in [("creche", "Creche"), ("pre_escola", "Pré-escola"), ("anos_iniciais", "Anos iniciais"), ("anos_finais", "Anos finais"), ("medio", "Ensino médio"), ("basica", "**Educação básica**")]:
        vs = [g(M, f"vinculo_{k}_{v}_percentual", 2024) for v, _ in VINC]
        if all(x is None for x in vs):
            continue
        out.append(f"| {rot} | " + " | ".join(fmt(x, 1, p=True) for x in vs) + " |")
    return out + [""]


def tab_rais(nome, ctx, M, AL, BR):
    out = ["### Salário e vínculos na RAIS", "", f"Contexto: {ctx}. Salário médio mensal normalizado para 40 horas, R$ de 2025 (IPCA), ponderado pelos vínculos estáveis; rede pública e privada juntas. **Série com quebra a partir de 2022.**", "",
           f"| Categoria | {nome} 2025 | Vínculos 2025 | Alagoas 2025 | Brasil 2025 | {nome} 2018 | {nome} 2021 | {nome} 2022 |", "|---|---|---|---|---|---|---|---|"]
    for k, rot in RAIS_CAT:
        s40 = f"{k}_salario_40h_corrigido_ipca"
        if s40 not in M and f"{k}_vinculos" not in M:
            continue
        out.append(f"| {rot} | {f(g(M, s40, 2025), 0, 'r')} | {f(g(M, f'{k}_vinculos', 2025))} | {f(g(AL, s40, 2025), 0, 'r')} | {f(g(BR, s40, 2025), 0, 'r')} | {f(g(M, s40, 2018), 0, 'r')} | {f(g(M, s40, 2021), 0, 'r')} | {f(g(M, s40, 2022), 0, 'r')} |")
    out += ["", "Salário médio em jornada de 25 horas (professores, R$ de 2025): " + "; ".join(f"{a}: {f(g(M, 'rais_professores_salario_25h_corrigido_ipca', a), 0, 'r')}" for a in range(2018, 2026)) + ".", ""]
    # outros profissionais (contagem)
    outros = [("rais_cbo_239405", "Coordenador pedagógico"), ("rais_cbo_239410", "Orientador educacional"), ("rais_cbo_239415", "Pedagogo"), ("rais_cbo_239425", "Psicopedagogo"),
              ("rais_cbo_251505", "Psicólogo educacional"), ("rais_cbo_261425", "Intérprete de língua de sinais"), ("rais_cbo_331110", "Auxiliar de desenvolvimento infantil"),
              ("rais_cbo_334110", "Inspetor de alunos"), ("rais_cbo_334115", "Monitor de transporte escolar"), ("rais_cbo_131310", "Diretor de instituição educacional pública"),
              ("rais_cbo_239430", "Supervisor de ensino"), ("rais_cbo_261205", "Bibliotecário")]
    linhas = []
    for k, rot in outros:
        v = g(M, f"{k}_vinculos", 2025)
        if v is not None:
            linhas.append(f"| {rot} | {f(v)} | {f(g(M, f'{k}_salario_40h_corrigido_ipca', 2025), 0, 'r')} | {f(g(AL, f'{k}_salario_40h_corrigido_ipca', 2025), 0, 'r')} | {f(g(BR, f'{k}_salario_40h_corrigido_ipca', 2025), 0, 'r')} |")
    if linhas:
        out += ["### Outros profissionais da educação (RAIS, 2025)", "", f"Contexto: {ctx}. Vínculos da RAIS (não são pessoas) e salário médio de 40 horas em R$ de 2025. Ocupação genérica de apoio (merenda, limpeza, segurança) ficou de fora da base.", "",
                f"| Ocupação | Vínculos {nome} | Salário {nome} | Alagoas | Brasil |", "|---|---|---|---|---|"] + linhas + [""]
    return out


def leitura(nome, M, AL, BR):
    out = ["## Leitura crítica", ""]
    d19, d25 = g(M, "docentes_basica_municipal", 2019), g(M, "docentes_basica_municipal", 2025)
    m19 = g(M, "matriculas_basica_municipal", 2019) or sum(g(M, f"matriculas_{k}_municipal", 2019) or 0 for k, _ in ETAPAS)
    m25 = g(M, "matriculas_basica_municipal", 2025) or sum(g(M, f"matriculas_{k}_municipal", 2025) or 0 for k, _ in ETAPAS)
    if d19 and d25 and m19 and m25:
        out.append(f"- **Quadro e matrículas:** docentes da rede municipal {sg(100 * (d25 - d19) / d19)} entre 2019 e 2025 ({f(d19)} → {f(d25)}); matrículas da rede municipal (soma das etapas) {sg(100 * (m25 - m19) / m19)}. Crescer o quadro mais que as matrículas é compatível com mais turmas pequenas de educação infantil e com mais apoio à inclusão; **os dados não separam as causas**.")
    ef, tp, te = (g(M, f"vinculo_basica_{k}_percentual", 2024) for k in ("efetivo", "temporario", "terceirizado"))
    if ef is not None:
        out.append(f"- **Vínculo:** {fmt(ef, 1, p=True)} dos professores da rede municipal são efetivos, {fmt(tp, 1, p=True)} temporários e {fmt(te, 1, p=True)} terceirizados (2024; um professor pode ter mais de um vínculo). Não há referência de Alagoas nem do Brasil nesta base; compare com a mediana dos municípios de Alagoas no arquivo estadual. A estratégia 18.1 do PNE 2014 pedia ao menos 90% do magistério em cargo efetivo; conferir o que o PME do município fixou.")
        for k, rot in (("creche", "creche"), ("pre_escola", "pré-escola"), ("anos_iniciais", "anos iniciais"), ("anos_finais", "anos finais")):
            v = g(M, f"vinculo_{k}_efetivo_percentual", 2024)
            t = g(M, f"vinculo_{k}_temporario_percentual", 2024)
            if v is not None and t is not None and t >= 30:
                out.append(f"  - {'Na' if k in ('creche', 'pre_escola') else 'Nos'} {rot} os temporários chegam a {fmt(t, 1, p=True)}: é onde a rede mais depende de contratos temporários; os dados não dizem se a expansão recente se apoiou neles.")
    fa = g(M, "formacao_adequada_anos_iniciais_municipal_percentual", 2025)
    if fa is not None:
        out.append(f"- **Formação adequada nos anos iniciais:** {fmt(fa, 1, p=True)} (Alagoas {fmt(g(AL, 'formacao_adequada_anos_iniciais_municipal_percentual', 2025), 1, p=True)}; Brasil {fmt(g(BR, 'formacao_adequada_anos_iniciais_municipal_percentual', 2025), 1, p=True)}). Cerca de {fmt(100 - fa, 1, p=True)} das docências são dadas por quem não tem a formação adequada à disciplina: é o tamanho da demanda de formação continuada e de complementação pedagógica.")
    s, sa, sb = (g(S, "rais_professores_salario_40h_corrigido_ipca", 2025) for S in (M, AL, BR))
    if s is not None:
        out.append(f"- **Salário (RAIS, 40 h, R$ de 2025):** {f(s, 0, 'r')} contra {f(sa, 0, 'r')} em Alagoas e {f(sb, 0, 'r')} no Brasil" + (f" (município {fmt(100 * (s - sb) / sb, 1, p=True)} em relação ao Brasil)" if sb else "") + ". Mistura redes pública e privada e conta o empregador no município: **não é o salário da tabela da rede nem o piso**. Para a meta 17 (equiparar com profissionais de mesma escolaridade), falta o salário de outras profissões do mesmo município, que esta base não tem.")
    v, d = g(M, "rais_professores_vinculos", 2025), g(M, "docentes_basica_total", 2025)
    if v and d:
        out.append(f"- **Vínculos da RAIS ÷ docentes do Censo:** {fmt(v / d, 2)} em 2025 ({f(v)} vínculos para {f(d)} docentes). " + ("Razão fora de 0,8 a 1,3: o dado de RAIS reflete outro conjunto de empregadores (o município conta a secretaria estadual e outros órgãos); **não usar o número de vínculos como tamanho do quadro**." if not 0.8 <= v / d <= 1.3 else "Razão próxima de 1."))
    out += ["- O que a base **não** tem: carga horária de planejamento (a Lei do Piso limita a dois terços da jornada em sala), plano de carreira em vigor, remuneração por nível, absenteísmo, rotatividade, concurso previsto, professores cedidos. O pedido de dados à Secretaria deve cobrir esses itens (folha por cargo e regime).", ""]
    return out


def municipio(ibge, nome, saida):
    conf = q(f"select nome from observatorio.municipios where codigo_ibge={int(ibge)}")
    if not conf or conf[0]["nome"].lower() != nome.lower():
        sys.exit(f"Código {ibge} é '{conf[0]['nome'] if conf else '?'}', não '{nome}'. Conferir.")
    M, AL, BR = serie("contexto_municipio", "codigo_ibge", int(ibge)), serie("contexto_uf", "local", "'AL'"), serie("contexto_uf", "local", "'BR'")
    ctx = f"{nome}/AL (IBGE {ibge})"
    R = [f"# {nome} (AL): profissionais da educação", "", f"Contexto: {ctx}. Quantos docentes, com que formação, com que vínculo e com que salário trabalham na rede, ao lado de Alagoas e do Brasil. Serve para dimensionar o quadro, planejar formação e concurso e escrever as metas de valorização dos profissionais (17 e 18 do PNE 2014; equivalentes no PME e no PNE 2026).", "",
         "## Como ler", ""] + comuns(nome, ctx) + [""]
    R += ["## Quadro de docentes", ""] + tab_docentes(nome, ctx, M) + tab_razao(nome, ctx, M, AL, BR)
    R += ["## Formação e vínculo", ""] + tab_formacao(nome, ctx, M, AL, BR) + tab_vinculo(nome, ctx, M, AL, BR)
    R += ["## Salário e outros profissionais (RAIS)", ""] + tab_rais(nome, ctx, M, AL, BR)
    R += leitura(nome, M, AL, BR)
    R += ["## Fontes", "", "- Inep, Censo Escolar (docentes, formação, vínculo 2024); RAIS e CAGED pela base do NEES; IPCA (IBGE). Detalhe e cuidados de cada indicador em `dicionario.md`.", ""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas")


def estado(saida):
    AL, BR = serie("contexto_uf", "local", "'AL'"), serie("contexto_uf", "local", "'BR'")
    ctx = "Alagoas (UF 27)"
    nomes = {int(r["codigo_ibge"]): r["nome"] for r in q("select codigo_ibge, nome from observatorio.municipios where uf='AL'")}
    inds = ["vinculo_basica_efetivo_percentual", "vinculo_basica_temporario_percentual", "formacao_adequada_anos_iniciais_municipal_percentual",
            "formacao_adequada_anos_finais_municipal_percentual", "formacao_adequada_educacao_infantil_municipal_percentual", "rais_professores_salario_40h_corrigido_ipca",
            "docentes_basica_municipal", "docentes_basica_total", "rais_professores_vinculos"]
    V = {}
    for r in q("select codigo_ibge c, indicador, ano_referencia a, valor from observatorio.contexto_municipio where codigo_ibge in (select codigo_ibge from observatorio.municipios where uf='AL') and valor is not null and indicador in ("
               + ",".join(f"'{i}'" for i in inds) + ") and ano_referencia in (2024, 2025)"):
        V.setdefault(int(r["c"]), {}).setdefault(r["indicador"], {})[int(r["a"])] = float(r["valor"])
    def col(ind, a):
        return {c: d[ind][a] for c, d in V.items() if ind in d and a in d[ind]}
    R = ["# Alagoas: profissionais da educação, o Estado e os municípios", "",
         f"Contexto: {ctx}. Retrato do quadro docente, formação, vínculo e salário nos municípios e no Estado, para dimensionar a assistência técnica e financeira do Estado às redes municipais. Mesmos indicadores do arquivo de cada município.", "",
         "## Como ler", ""] + comuns("Alagoas", ctx) + [""]
    R += ["## Alagoas e Brasil, redes municipais somadas", "", f"Contexto: {ctx}, 2025 (vínculo: 2024).", "", "| Indicador | Alagoas | Brasil |", "|---|---|---|"]
    for ind, rot, d, t in [("docentes_basica_municipal", "Docentes das redes municipais", 0, "n"), ("docentes_basica_estadual", "Docentes da rede estadual", 0, "n"),
                           ("formacao_adequada_educacao_infantil_municipal_percentual", "Formação adequada, educação infantil, municipal", 1, "p"),
                           ("formacao_adequada_anos_iniciais_municipal_percentual", "Formação adequada, anos iniciais, municipal", 1, "p"),
                           ("formacao_adequada_anos_finais_municipal_percentual", "Formação adequada, anos finais, municipal", 1, "p"),
                           ("formacao_adequada_anos_finais_estadual_percentual", "Formação adequada, anos finais, estadual", 1, "p"),
                           ("formacao_adequada_medio_estadual_percentual", "Formação adequada, ensino médio, estadual", 1, "p"),
                           ("rais_professores_salario_40h_corrigido_ipca", "Salário médio de professores, 40 h, R$ de 2025 (RAIS)", 0, "r")]:
        a = 2024 if ind.startswith("vinculo") else 2025
        R.append(f"| {rot} | {f(g(AL, ind, a), d, t)} | {f(g(BR, ind, a), d, t)} |")
    R += [""]
    R += ["## Os municípios entre si", "",
          f"Contexto: {ctx}, entre os municípios com dado. Quartis só descrevem a dispersão; **não é ranking**. Município pequeno oscila muito.", "",
          "| Indicador | Municípios com dado | Mínimo | 1º quartil | Mediana | 3º quartil | Máximo |", "|---|---|---|---|---|---|---|"]
    for ind, rot, a, d, t in [("vinculo_basica_efetivo_percentual", "Professores efetivos (2024)", 2024, 1, "p"), ("vinculo_basica_temporario_percentual", "Professores temporários (2024)", 2024, 1, "p"),
                              ("formacao_adequada_educacao_infantil_municipal_percentual", "Formação adequada, infantil (2025)", 2025, 1, "p"),
                              ("formacao_adequada_anos_iniciais_municipal_percentual", "Formação adequada, anos iniciais (2025)", 2025, 1, "p"),
                              ("formacao_adequada_anos_finais_municipal_percentual", "Formação adequada, anos finais (2025)", 2025, 1, "p"),
                              ("rais_professores_salario_40h_corrigido_ipca", "Salário médio de professores, 40 h (2025)", 2025, 0, "r")]:
        vs = sorted(col(ind, a).values())
        if len(vs) >= 4:
            qs = statistics.quantiles(vs, n=4)
            R.append(f"| {rot} | {len(vs)} | {f(vs[0], d, t)} | {f(qs[0], d, t)} | {f(statistics.median(vs), d, t)} | {f(qs[2], d, t)} | {f(vs[-1], d, t)} |")
    t = col("vinculo_basica_temporario_percentual", 2024)
    ef = col("vinculo_basica_efetivo_percentual", 2024)
    R += ["", "## Leitura crítica", ""]
    if t:
        n40 = sum(1 for v in t.values() if v >= 40)
        R.append(f"- **Contratos temporários:** em {n40} dos {len(t)} municípios com dado os temporários são 40% ou mais dos professores (2024); em {sum(1 for v in t.values() if v < 10)} são menos de 10%. O temporário é a regra, não a exceção, e a mediana de efetivos é de {f(statistics.median(ef.values()), 1, 'p')}: a meta de efetivos do PNE 2014 está longe na maioria das redes, e o desenho de concurso e de plano de carreira muda muito de um município para outro.")
    ra = col("rais_professores_salario_40h_corrigido_ipca", 2025)
    if ra:
        R.append(f"- **Salário (RAIS):** mediana entre municípios de {f(statistics.median(ra.values()), 0, 'r')}; valores extremos em município pequeno podem incluir pagamentos fora do salário comum (rateio de precatórios do Fundef, hipótese não confirmada) ou ser efeito de poucos vínculos. **Não montar lista de maiores e menores a partir deste campo.**")
    fa = col("formacao_adequada_anos_iniciais_municipal_percentual", 2025)
    if fa:
        R.append(f"- **Formação:** {sum(1 for v in fa.values() if v < 60)} municípios têm menos de 60% das docências dos anos iniciais com formação adequada; é onde o Estado pode concentrar formação e complementação pedagógica. Cuidado: percentual de docências, e município pequeno tem poucas.")
    R += ["- Atenção ao Estado como empregador: os docentes da rede estadual (ensino médio e anos finais) estão nos municípios e a RAIS os conta no município do empregador; para comparar valorização entre redes é preciso a folha e o plano de carreira de cada rede (pedido de dados).", ""]
    R += ["## Os 102 municípios", "", f"Contexto: {ctx}. Ordem alfabética, não é ranking. Docentes da rede municipal em 2025; vínculo em 2024; formação e salário em 2025.", "",
          "| Município | Docentes (rede municipal) | Efetivos | Temporários | Formação adequada, anos iniciais | Formação adequada, anos finais | Salário médio, professores 40 h (RAIS) |", "|---|---|---|---|---|---|---|"]
    for c in sorted(nomes, key=lambda x: nomes[x]):
        d = V.get(c, {})
        gg = lambda i, a: d.get(i, {}).get(a)
        R.append(f"| {nomes[c]} | {f(gg('docentes_basica_municipal', 2025))} | {f(gg('vinculo_basica_efetivo_percentual', 2024), 1, 'p')} | {f(gg('vinculo_basica_temporario_percentual', 2024), 1, 'p')} | "
                 f"{f(gg('formacao_adequada_anos_iniciais_municipal_percentual', 2025), 1, 'p')} | {f(gg('formacao_adequada_anos_finais_municipal_percentual', 2025), 1, 'p')} | {f(gg('rais_professores_salario_40h_corrigido_ipca', 2025), 0, 'r')} |")
    R += [""]
    open(saida, "w", encoding="utf-8").write("\n".join(R))
    print(saida, len(R), "linhas")


if __name__ == "__main__":
    if sys.argv[1] == "municipio":
        municipio(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        estado(sys.argv[2])

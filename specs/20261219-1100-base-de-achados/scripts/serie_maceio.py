#!/usr/bin/env python3
"""Séries históricas de Maceió (rede municipal) para o .md de síntese. Só leitura. Uso: serie_maceio.py SAIDA.md"""
import csv, io, subprocess, sys
from collections import defaultdict
IBGE = 2704302
def q(sql):
    out = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(out)))
C = defaultdict(dict)
for r in q(f"select indicador, ano_referencia, valor from observatorio.contexto_municipio where codigo_ibge={IBGE}"):
    C[r["indicador"]][int(r["ano_referencia"])] = float(r["valor"])
def fmt(v, d=0, p=False):
    if v is None: return "—"
    s = f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s + ("%" if p else "")
def linha(nome, ind, anos, d=0, p=False):
    return f"| {nome} | " + " | ".join(fmt(C[ind].get(a), d, p) for a in anos) + " |"
def tab(titulo, linhas, anos, nota=""):
    h = ["", f"### {titulo}", "", "Contexto: Maceió/AL (IBGE 2704302), série histórica, rede municipal salvo indicação. " + nota, "",
         "| Indicador | " + " | ".join(map(str, anos)) + " |", "|---|" + "---|" * len(anos)]
    return h + linhas + [""]
A = list(range(2019, 2026))
R = ["# Maceió (AL): série histórica e síntese da rede municipal", "",
 "Contexto: Maceió/AL (IBGE 2704302), rede municipal de ensino. Séries do Censo Escolar, Ideb e finanças públicas (Observatório). Este arquivo reúne os números para analisar o que mudou e subsidiar a escrita do próximo PME. Cada tabela repete o contexto.", "",
 "## Como ler", "- \"Municipal\" é a rede da prefeitura; \"total\" soma todas as redes. Matrículas e docentes: Censo Escolar (Inep). Despesa: balanço municipal, valores corrigidos pelo IPCA do Observatório.", "- Mudança entre anos não prova causa. Quebras de série (ex.: mudança de metodologia do Censo) podem aparecer.", ""]
R += ["## Síntese: o que os números mostram", "",
"Contexto: Maceió/AL (IBGE 2704302), rede municipal, síntese de 2019 a 2025 (Ideb desde 2009). Todos os números estão nas tabelas abaixo.", "",
"1. **A rede municipal cresceu enquanto a educação básica total encolheu.** A rede municipal passou de 49.344 matrículas (2019) para 59.315 (2025), alta de 20%. Todas as redes somadas caíram de 210.431 para 185.987 (queda de 12%). A fatia da rede municipal subiu de 23% para 32%.",
"2. **O crescimento veio da educação infantil, com unidades novas.** Creche municipal: 2.978 → 6.379 matrículas (mais que o dobro); pré-escola: 6.177 → 9.217. O salto de creche foi de 2023 para 2024 (3.693 → 6.566), junto com mais docentes (271 → 461) e mais tempo integral (32,7% → 63,3%). No Censo, **9 unidades municipais que não tinham creche em 2023 registraram 2.983 matrículas de creche em 2024** (as maiores: CMEI Professora Maria Elisabete dos Santos Vasconcelos, 877; CMEI Professora Anne Cleide Pimentel Bezerra, 844; CMEI Professora Zaira Nascimento de Oliveira, 460). As 50 unidades que já tinham creche ficaram estáveis (3.657 → 3.583). Ou seja, o salto é expansão de unidades, não crescimento das antigas. A Prefeitura atribui a expansão ao programa **Gigantinhos** (educação infantil em tempo integral, lançado em março de 2024; a oferta de vagas na educação infantil teria passado de cerca de 9 mil em 2020-2021 para cerca de 22 mil em 2026, segundo comunicados da própria Prefeitura, noticiados pela imprensa local e sem verificação independente). **Os dados do Censo não identificam quais unidades são Gigantinhos**, e o número de unidades varia entre as notícias (19 em maio de 2026, 22 em agosto de 2026); a ligação entre as nove unidades acima e o programa é por época e por comunicado, não por registro. Há indícios a favor: a imprensa informa que a maior parte das vagas de 2024 ficou em Antares e Santos Dumont, e as duas maiores unidades novas ficam nesses bairros (Anne Cleide, em Antares; Maria Elisabete, em Santos Dumont); a terceira, Zaira Nascimento, fica no Chá da Jaqueira, bairro de uma unidade Gigantinhos citada na imprensa. Oito das nove declaram toda a creche em tempo integral (a exceção é o CMEI Professora Albene Clarindo Duarte). Em 2025 a creche recuou levemente (6.566 → 6.379).",
"3. **Atendimento ainda longe das metas.** Creche 20,0% e pré-escola 59,5% em 2025 (matrículas de todas as redes sobre a população do Censo 2022). O PNE 2026 pede ao menos 60% na creche, no país, e pré-escola universal.",
"4. **Ideb: melhora longa, mas sem vantagem sobre a rede estadual.** Anos iniciais da rede municipal: 3,8 (2009) → 5,6 (2025), contra 5,7 da rede estadual na cidade. Anos finais: 2,6 → 4,3, contra 4,5 da rede estadual. Em 2021 a rede ficou abaixo da meta nos anos iniciais (4,8 contra 5,4). **As metas do Ideb deixaram de ser divulgadas depois de 2021**, então a leitura de 2023 e 2025 é contra a série própria e contra a rede estadual.",
"5. **Boa parte da melhoria passa por fluxo.** Aprovação nos anos iniciais: 84,0% (2015) → 95,9% (2025); nos anos finais: 71,3% → 90,8%. O Ideb combina nota e aprovação, então parte do ganho é de aprovação; só os dados do Saeb por escola (nos blocos de cada escola) mostram o que é aprendizagem.",
"6. **Distorção idade-série nos anos finais é alta e quase parada.** Rede municipal: 36,5% (2023) → 35,4% (2025), contra 28,6% na rede estadual em 2025. Nos anos iniciais caiu de 21,7% para 17,4%.",
"7. **Alfabetização no 2º ano subiu, mas está longe da meta.** 39,2% (2023) → 50,0% (2025), abaixo da meta anual do Inep nos dois anos com meta (2024: 41,0% contra 45,6%; 2025: 50,0% contra 52,1%). A meta nacional chega a 80% em 2030, e o PNE 2026 pede 80% ao fim do 2º ano.",
"8. **Docentes cresceram mais que alunos.** Docentes da educação básica municipal: 1.987 → 2.690 (+35%) contra matrículas +20%. Alunos por docente (conta aproximada): de 24,8 para 22,0. A formação adequada nos anos finais é 68,2% (2025), menor que em 2024 (70,1%).",
"9. **Despesa em educação cresceu.** Liquidada, corrigida pelo IPCA: R$ 467 milhões (2019) → R$ 776 milhões (2025), com pico de R$ 835 milhões em 2022. Aplicação em manutenção e desenvolvimento do ensino: 25,17% (2024), pouco acima do mínimo constitucional de 25%. Não há dado aqui sobre eficiência do gasto.",
"10. **O que os números não mostram:** causas, qualidade da gestão, resultados por raça e renda dentro da rede, situação dos profissionais por vínculo (efetivos e temporários) e salário. Esses pontos precisam de dados da Secretaria.", ""]
R += ["## Matrículas, docentes e tempo integral"]
R += tab("Matrículas da rede municipal por etapa, 2019 a 2025", [linha("Creche", "matriculas_creche_municipal", A), linha("Pré-escola", "matriculas_pre_escola_municipal", A), linha("Anos iniciais", "matriculas_anos_iniciais_municipal", A), linha("Anos finais", "matriculas_anos_finais_municipal", A), linha("EJA", "matriculas_eja_municipal", A), linha("Educação básica, total da rede municipal", "matriculas_basica_municipal", A), linha("Educação básica, todas as redes", "matriculas_basica_total", A)], A)
R += tab("Docentes da rede municipal por etapa, 2019 a 2025", [linha("Creche", "docentes_creche_municipal", A), linha("Pré-escola", "docentes_pre_escola_municipal", A), linha("Anos iniciais", "docentes_anos_iniciais_municipal", A), linha("Anos finais", "docentes_anos_finais_municipal", A), linha("Educação básica", "docentes_basica_municipal", A)], A, "Docente conta por etapa em que atua; a soma das etapas pode superar o total.")
R += tab("Tempo integral na rede municipal (% das matrículas da etapa), 2019 a 2025", [linha("Creche", "matriculas_tempo_integral_creche_municipal_percentual", A, 1, True), linha("Pré-escola", "matriculas_tempo_integral_pre_escola_municipal_percentual", A, 1, True), linha("Anos iniciais", "matriculas_tempo_integral_anos_iniciais_municipal_percentual", A, 1, True), linha("Anos finais", "matriculas_tempo_integral_anos_finais_municipal_percentual", A, 1, True)], A)
R += ["## Acesso, fluxo e formação"]
R += tab("Atendimento em creche e pré-escola (todas as redes), 2019 a 2025", [linha("Creche (matrículas ÷ população de 0 a 3 anos, Censo 2022)", "atendimento_creche_matriculas_percentual", A, 1, True), linha("Pré-escola (matrículas ÷ população de 4 e 5 anos, Censo 2022)", "atendimento_pre_escola_matriculas_percentual", A, 1, True)], A, "Denominador fixo do Censo 2022; não é taxa de frequência (Pnad).")
A2 = [2023, 2024, 2025]
R += tab("Distorção idade-série na rede municipal, 2023 a 2025", [linha("Anos iniciais", "distorcao_idade_serie_anos_iniciais_municipal_percentual", A2, 1, True), linha("Anos finais", "distorcao_idade_serie_anos_finais_municipal_percentual", A2, 1, True), linha("Ensino fundamental", "distorcao_idade_serie_fundamental_municipal_percentual", A2, 1, True)], A2)
R += tab("Formação dos docentes da rede municipal, 2019 a 2025", [linha("Formação adequada, educação infantil", "formacao_adequada_educacao_infantil_municipal_percentual", A, 1, True), linha("Formação adequada, anos iniciais", "formacao_adequada_anos_iniciais_municipal_percentual", A, 1, True), linha("Formação adequada, anos finais", "formacao_adequada_anos_finais_municipal_percentual", A, 1, True), linha("Sem superior, anos iniciais", "formacao_sem_superior_anos_iniciais_municipal_percentual", A, 1, True), linha("Sem superior, anos finais", "formacao_sem_superior_anos_finais_municipal_percentual", A, 1, True)], A, "Indicador de adequação da formação do Inep (docente com licenciatura na área que leciona).")
A3 = [2023, 2025]
R += tab("Alfabetização no 2º ano (Inep, rede municipal)", [linha("Alunos alfabetizados (> 743 pontos Saeb)", "alfabetizacao_alunos_percentual", [2023, 2024, 2025], 1, True), linha("Meta do Inep para o ano", "alfabetizacao_meta_percentual", [2023, 2024, 2025], 1, True), linha("Participação na avaliação", "alfabetizacao_participacao_percentual", [2023, 2024, 2025], 1, True)], [2023, 2024, 2025], "Ano de aplicação do indicador; o 3º ano usado em PMEs de 2015 é outra medida.")
R += ["## Finanças"]
R += tab("Despesa em educação do município, valores corrigidos pelo IPCA (R$), 2019 a 2025", [linha("Empenhada", "despesa_educacao_empenhada_corrigido_ipca", A), linha("Liquidada", "despesa_educacao_liquidada_corrigido_ipca", A)], A, "Valores em reais; a correção usa o IPCA do Observatório.")
# Ideb
I = q(f"select rede, etapa, edicao, ideb, meta_ideb, rendimento from observatorio.ideb_do_municipio where codigo_ibge={IBGE} and edicao>=2009 and rede in ('MUNICIPAL','ESTADUAL','PUBLICA') order by 1,2,3")
ED = sorted({int(r["edicao"]) for r in I})
R += ["## Ideb do município", ""]
for et, rot in (("ANOS_INICIAIS", "anos iniciais"), ("ANOS_FINAIS", "anos finais")):
    L = ["| Rede | " + " | ".join(map(str, ED)) + " |", "|---|" + "---|" * len(ED)]
    for rede in ("MUNICIPAL", "ESTADUAL", "PUBLICA"):
        d = {int(r["edicao"]): r for r in I if r["rede"] == rede and r["etapa"] == et}
        if d:
            L.append(f"| {rede.capitalize().replace('Publica','Pública (todas)')} | " + " | ".join(fmt(float(d[e]["ideb"]) if e in d and d[e]["ideb"] else None, 1) for e in ED) + " |")
    d = {int(r["edicao"]): r for r in I if r["rede"] == "MUNICIPAL" and r["etapa"] == et}
    L.append("| Meta (rede municipal) | " + " | ".join(fmt(float(d[e]["meta_ideb"]) if e in d and d[e]["meta_ideb"] else None, 1) for e in ED) + " |")
    L.append("| Aprovação (rede municipal) | " + " | ".join(fmt(float(d[e]["rendimento"]) * (100 if float(d[e]["rendimento"]) <= 1 else 1) if e in d and d[e]["rendimento"] else None, 1, True) for e in ED) + " |")
    R += [f"### Ideb, {rot}, Maceió, por rede, {ED[0]} a {ED[-1]}", "", f"Contexto: Maceió/AL, Ideb dos {rot}. Metas divulgadas só até 2021.", ""] + L + [""]
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(R))
print(len(R), "linhas")

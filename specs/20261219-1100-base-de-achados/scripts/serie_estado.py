#!/usr/bin/env python3
"""Série histórica da rede estadual de Alagoas (Seduc). Só leitura. Uso: serie_estado.py SAIDA.md [SINTESE.md]"""
import csv, io, subprocess, sys
from collections import defaultdict
def q(sql):
    o = subprocess.run(["psql", "-d", "edutrilha", "--csv", "-c", sql], capture_output=True, text=True, check=True).stdout
    return list(csv.DictReader(io.StringIO(o)))
C = defaultdict(dict)
for r in q("select indicador, ano_referencia, valor from observatorio.contexto_uf where local='AL'"):
    C[r["indicador"]][int(r["ano_referencia"])] = float(r["valor"])
def fmt(v, d=0, p=False):
    if v is None: return "—"
    s = f"{v:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s + ("%" if p else "")
def linha(nome, ind, anos, d=0, p=False): return f"| {nome} | " + " | ".join(fmt(C[ind].get(a), d, p) for a in anos) + " |"
def calc(nome, fn, anos, d=1, p=True):
    out = []
    for a in anos:
        try: out.append(fmt(fn(a), d, p))
        except (KeyError, ZeroDivisionError, TypeError): out.append("—")
    return f"| {nome} | " + " | ".join(out) + " |"
def tab(titulo, linhas, anos, nota=""):
    return ["", f"### {titulo}", "", "Contexto: Alagoas, rede estadual de ensino (Seduc), série histórica. " + nota, "",
            "| Indicador | " + " | ".join(map(str, anos)) + " |", "|---|" + "---|" * len(anos)] + linhas + [""]
A = list(range(2019, 2026)); A3 = [2023, 2024, 2025]
R = ["# Alagoas: rede estadual (Seduc), série histórica e síntese", "",
     "Contexto: Alagoas, rede estadual de ensino (Secretaria de Estado da Educação, Seduc). Séries do Censo Escolar, Ideb e finanças do Estado (Observatório). Cada tabela repete o contexto.", "",
     "## Como ler", "- \"Estadual\" é a rede do Estado; \"total\" soma todas as redes. Matrículas e docentes: Censo Escolar (Inep). Despesa: balanço do Estado, valores corrigidos pelo IPCA do Observatório.",
     "- Mudança entre anos não prova causa. Quebras de série (mudança de metodologia do Censo ou de registro) podem aparecer.", ""]
if len(sys.argv) > 2: R += [open(sys.argv[2], encoding="utf-8").read(), ""]
R += ["## Matrículas, docentes e tempo integral"]
R += tab("Matrículas da rede estadual por etapa, 2019 a 2025", [linha("Ensino médio", "matriculas_medio_estadual", A), linha("Anos finais", "matriculas_anos_finais_estadual", A), linha("Anos iniciais", "matriculas_anos_iniciais_estadual", A), linha("Pré-escola", "matriculas_pre_escola_estadual", A), linha("Creche", "matriculas_creche_estadual", A), linha("EJA", "matriculas_eja_estadual", A), linha("Educação básica, rede estadual", "matriculas_basica_estadual", A), linha("Educação profissional (rede estadual)", "matriculas_profissional_estadual", A), linha("Educação especial em classes comuns (rede estadual)", "matriculas_especial_classes_comuns_estadual", A)], A, "Educação profissional e EJA podem se sobrepor às etapas; não somar linhas.")
R += tab("Posição da rede estadual no ensino médio e na EJA de Alagoas, 2019 a 2025", [calc("Ensino médio estadual ÷ ensino médio, todas as redes", lambda a: C["matriculas_medio_estadual"][a] / C["matriculas_medio_total"][a] * 100, A), calc("EJA estadual ÷ EJA, todas as redes", lambda a: C["matriculas_eja_estadual"][a] / C["matriculas_eja_total"][a] * 100, A), calc("Educação profissional estadual ÷ educação profissional, todas as redes", lambda a: C["matriculas_profissional_estadual"][a] / C["matriculas_profissional_total"][a] * 100, A)], A)
R += tab("Docentes da rede estadual, 2019 a 2025", [linha("Ensino médio", "docentes_medio_estadual", A), linha("Anos finais", "docentes_anos_finais_estadual", A), linha("Anos iniciais", "docentes_anos_iniciais_estadual", A), linha("EJA", "docentes_eja_estadual", A), linha("Educação básica", "docentes_basica_estadual", A)], A, "Docente conta por etapa em que atua; a soma das etapas pode superar o total.")
R += tab("Escolas estaduais e tempo integral, 2019 a 2025", [linha("Estabelecimentos da educação básica (rede estadual)", "estabelecimentos_basica_estadual", A), linha("Matrículas de ensino médio em tempo integral (rede estadual)", "matriculas_tempo_integral_medio_estadual", A), calc("Ensino médio estadual em tempo integral (% das matrículas, cálculo próprio)", lambda a: C["matriculas_tempo_integral_medio_estadual"][a] / C["matriculas_medio_estadual"][a] * 100, A), linha("Estabelecimentos sem nenhuma matrícula integral", "estabelecimentos_tempo_integral_nenhuma_estadual", A)], A, "O indicador pronto de percentual de tempo integral do ensino médio estadual do Observatório não é usado aqui por apresentar valores acima de 100%.")
R += ["## Fluxo, formação e alfabetização"]
R += tab("Distorção idade-série na rede estadual, 2023 a 2025", [linha("Anos iniciais", "distorcao_idade_serie_anos_iniciais_estadual_percentual", A3, 1, True), linha("Anos finais", "distorcao_idade_serie_anos_finais_estadual_percentual", A3, 1, True), linha("Ensino médio", "distorcao_idade_serie_medio_estadual_percentual", A3, 1, True)], A3)
R += tab("Formação dos docentes da rede estadual, 2023 a 2025", [linha("Formação adequada, ensino médio", "formacao_adequada_medio_estadual_percentual", A3, 1, True), linha("Formação adequada, anos finais", "formacao_adequada_anos_finais_estadual_percentual", A3, 1, True), linha("Formação adequada, anos iniciais", "formacao_adequada_anos_iniciais_estadual_percentual", A3, 1, True), linha("Formação adequada, EJA (médio)", "formacao_adequada_eja_medio_estadual_percentual", A3, 1, True), linha("Sem curso superior, ensino médio", "formacao_sem_superior_medio_estadual_percentual", A3, 1, True), linha("Sem curso superior, anos finais", "formacao_sem_superior_anos_finais_estadual_percentual", A3, 1, True)], A3, "Indicador de adequação da formação do Inep (docente com licenciatura na área que leciona).")
R += tab("Alfabetização no 2º ano em Alagoas (Inep, rede pública do Estado)", [linha("Alunos alfabetizados (> 743 pontos Saeb)", "alfabetizacao_alunos_percentual", A3, 1, True), linha("Meta do Inep para o ano", "alfabetizacao_meta_percentual", A3, 1, True)], A3, "Indicador de toda a rede pública do Estado (não só a rede estadual); em 2023 e 2024 vem de sistemas estaduais de avaliação, segundo o Inep; a origem de 2025 não foi confirmada.")
R += ["## Finanças"]
R += tab("Despesa em educação do Estado, valores corrigidos pelo IPCA (R$), 2019 a 2025", [linha("Empenhada", "despesa_educacao_empenhada_corrigido_ipca", A), linha("Liquidada", "despesa_educacao_liquidada_corrigido_ipca", A)], A, "Valores em reais.")
I = q("select rede, etapa, edicao, ideb, meta_ideb, rendimento from observatorio.ideb_do_territorio where nivel='UF' and codigo_territorio=27 and rede in ('ESTADUAL','PUBLICA','TOTAL','PRIVADA') and edicao>=2009 order by 1,2,3")
ED = sorted({int(r["edicao"]) for r in I})
R += ["## Ideb de Alagoas", ""]
for et, rot in (("ANOS_INICIAIS", "anos iniciais"), ("ANOS_FINAIS", "anos finais"), ("ENSINO_MEDIO", "ensino médio")):
    L = ["| Rede | " + " | ".join(map(str, ED)) + " |", "|---|" + "---|" * len(ED)]
    for rede, nome in (("ESTADUAL", "Estadual"), ("PUBLICA", "Pública (todas)"), ("PRIVADA", "Privada"), ("TOTAL", "Total")):
        d = {int(r["edicao"]): r for r in I if r["rede"] == rede and r["etapa"] == et}
        if d: L.append(f"| {nome} | " + " | ".join(fmt(float(d[e]["ideb"]) if e in d and d[e]["ideb"] else None, 1) for e in ED) + " |")
    d = {int(r["edicao"]): r for r in I if r["rede"] == "ESTADUAL" and r["etapa"] == et}
    L.append("| Meta (rede estadual) | " + " | ".join(fmt(float(d[e]["meta_ideb"]) if e in d and d[e]["meta_ideb"] else None, 1) for e in ED) + " |")
    L.append("| Aprovação (rede estadual) | " + " | ".join(fmt(float(d[e]["rendimento"]) * 100 if e in d and d[e]["rendimento"] else None, 1, True) for e in ED) + " |")
    R += [f"### Ideb, {rot}, Alagoas, por rede, {ED[0]} a {ED[-1]}", "", f"Contexto: Alagoas, Ideb do {rot}. Metas divulgadas só até 2021.", ""] + L + [""]
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(R))
print(len(R), "linhas")

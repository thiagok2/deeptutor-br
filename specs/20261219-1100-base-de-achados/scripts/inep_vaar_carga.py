#!/usr/bin/env python3
"""Carga (banco de desenvolvimento): planilhas oficiais do Inep com os indicadores do VAAR por ente, exercícios de 2025 a 2027.

Uso: inep_vaar_carga.py PASTA   (baixa em PASTA o que faltar)
Página: https://www.gov.br/inep/pt-br/areas-de-atuacao/pesquisas-estatisticas-e-indicadores/fundeb/bases-de-dados/indicadores-da-complementacao-vaar (uma aba por ano)
Tabela: staging.inep_vaar, uma linha por ente e exercício. `ini` e `fim` são os dois anos comparados: aprendizagem 2019 e 2023 (exercícios 2025 e 2026) ou 2023 e 2025
(exercício 2027); atendimento, os dois Censos anteriores. Em 2025 a fórmula era outra (proporção de inadequado, equidade por razão): só entram adequado, participação e decisões.
"""
import subprocess, sys, zipfile
from pathlib import Path
import openpyxl
from munic_idhm_carga import copiar

U = "https://download.inep.gov.br/fundeb/"
ARQ = {(2025, "c3"): "2025/resultados_condicionalidade_III_vaar_fundeb_financeiro_2025_v1_1.zip", (2025, "ap"): "2025/resultados_indicador_aprendizagem_vaar_fundeb_financeiro_2025_v5.xlsx",
       (2025, "at"): "2025/resultados_indicador_atendimento_vaar_fundeb_financeiro_2025_v2.xlsx", (2026, "c3"): "2026/tabela_publica_condicionalidade_III_VAAR_fundeb_2026.xlsx",
       (2026, "ap"): "2026/tabela_publica_vaar_aprendizagem_fundeb_financeiro_2026_v2_1.xlsx", (2026, "at"): "2026/tabela_publica_vaar_atendimento_fundeb_financeiro_2026_v2_1.xlsx",
       (2027, "c3"): "2027/tabela_publica_condicionalidade_iii_vaar_fundeb_financeiro_2027_v1.xlsx", (2027, "ap"): "2027/tabela_publica_vaar_aprendizagem_fundeb_financeiro_2027_v1.xlsx",
       (2027, "at"): "2027/tabela_publica_vaar_atendimento_fundeb_financeiro_2027_v1.xlsx"}
# coluna de destino: nomes no arquivo de 2025, 2026 e 2027 (minúsculas); None = não comparável
CAMPOS = {
    "ap": [("adeq_ini", "adeq_saeb_19", "prop_adeq_2019", "prop_adeq_2023"), ("adeq_fim", "adeq_saeb_23", "prop_adeq_2023", "prop_adeq_2025"), ("tap_ini", "aprov_censo_19", "tap_2019", "tap_2023"),
           ("tap_fim", "aprov_censo_23", "tap_2023", "tap_2025"), ("ind_ini", "ind_19", "ind_2019", "ind_2023"), ("ind_fim", "ind_23", "ind_2023", "ind_2025"), ("inad", None, None, "inad_2025"),
           ("part_ini", "ipsaeb_19", "ipsaeb_2019", "ipsaeb_2023"), ("part_fim", "ipsaeb_23", "ipsaeb_2023", "ipsaeb_2025"), ("eq_ini", None, "indequi_2019", "indequi_2023"),
           ("eq_fim", None, "indequi_2023", "indequi_2025"), ("nse_ini", None, "ine_s_2019", "ine_s_2023"), ("nse_fim", None, "ine_s_2023", "ine_s_2025"), ("ppi_ini", None, "ine_r_2019", "ine_r_2023"),
           ("ppi_fim", None, "ine_r_2023", "ine_r_2025"), ("ind_aprend", None, "indicador_vaar_aprendizagem", "indicador_vaar_aprendizagem"), ("delta_aprend", "delta_vaar_aprend", "delta_vaar", "delta_vaar")],
    "at": [("mat_ini", "nu_est_censo_22", "total_estudantes_23", "total_estudantes_2024"), ("mat_fim", "nu_est_censo_23", "total_estudantes_24", "total_estudantes_2025"),
           ("aband_ini", "nu_est_aband_censo_22", "total_abandono_23", "estudantes_abandonaram_2024"), ("aband_fim", "nu_est_aband_censo_23", "total_abandono_24", "estudantes_abandonaram_2025"),
           ("sir_ini", "nu_est_sir_censo_22", "total_nr_23", "estudantes_sem_informacao_2024"), ("sir_fim", "nu_est_sir_censo_23", "total_nr_24", "estudantes_sem_informacao_2025"),
           ("atend_ini", None, "vaar_atend_23", "vaar_atendimento_2024"), ("atend_fim", None, "vaar_atend_24", "vaar_atendimento_2025"), ("delta_atend", None, "delta_vaar_atend_26", "delta_vaar_atendimento")],
    "c3": [("alunos_ini", "nu_est_saeb_19", "total_estudantes_2019", "total_estudantes_2023"), ("alunos_fim", "nu_est_saeb_23", "total_estudantes_2023", "total_estudantes_2025")]}
TXT = {"ap": [("melhorou_aprend", "melhorou_vaar_aprend", "melhorou_na_aprendizagem", "melhorou_na_aprendizagem"), ("hab5", "hab_5_cond", "hab_5_cond", "hab_5_cond"),
              ("recebe_aprend", "recebe_vaar_aprend", "recebe_vaar_aprend", "recebe_aprendizagem")],
       "at": [("melhorou_atend", "melhorou_vaar_atend", "melhorou_no_atendimento", "melhorou_atendimento"), ("recebe_atend", "recebe_vaar_atend", "recebe_vaar_atend", "recebe_atendimento")],
       "c3": [("cond3", "hab_cond_iii", "habilitado_cond3", "habilitado_cond3"), ("cond3_motivo", "cond_iii_motivo", "motivo", "motivo")]}


def ler(pasta, ano, t):
    p = Path(pasta) / ARQ[(ano, t)].split("/")[-1]
    if not p.exists():
        subprocess.run(["curl", "-fsSLm", "110", "-A", "Mozilla/5.0", "-o", str(p), U + ARQ[(ano, t)]], check=True)
    f = p
    if p.suffix == ".zip":
        z = zipfile.ZipFile(p); f = z.open(next(n for n in z.namelist() if n.lower().endswith(".xlsx")))
    ws = next(w for w in openpyxl.load_workbook(f, read_only=True, data_only=True).worksheets if "esultado" in w.title)
    L = list(ws.iter_rows(values_only=True, max_col=40))
    cab = [str(x).strip().lower() for x in L[8]]  # a 9ª linha tem os nomes técnicos
    i = ano - 2024
    cols = [(c[0], cab.index(c[i]) if c[i] else None, False) for c in CAMPOS[t]] + [(c[0], cab.index(c[i]), True) for c in TXT[t]]
    out = {}
    for r in L[9:]:
        if isinstance(r[0], int):
            out[r[0]] = {"nome": r[1], **{n: None if k is None else (str(r[k]).strip() if s else r[k] if isinstance(r[k], (int, float)) else None) for n, k, s in cols}}
    return out


if __name__ == "__main__":
    nomes = [c[0] for t in ("ap", "at", "c3") for c in CAMPOS[t]]; textos = [c[0] for t in ("ap", "at", "c3") for c in TXT[t]]
    linhas = []
    for ano in (2025, 2026, 2027):
        P = {t: ler(sys.argv[1], ano, t) for t in ("ap", "at", "c3")}
        assert set(P["ap"]) == set(P["at"]) == set(P["c3"]), "entes diferentes entre as planilhas"
        for c in P["ap"]:
            x = {**P["ap"][c], **P["at"][c], **P["c3"][c]}
            linhas.append([ano, c, x["nome"]] + [x[n] for n in nomes + textos])
        print(ano, len(P["ap"]), "entes")
    copiar("staging.inep_vaar", "exercicio int, codigo_ibge int, nome text, " + ", ".join(f"{n} double precision" for n in nomes) + ", " + ", ".join(f"{n} text" for n in textos) + ", primary key (exercicio, codigo_ibge)", linhas)

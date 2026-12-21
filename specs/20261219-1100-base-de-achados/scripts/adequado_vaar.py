#!/usr/bin/env python3
"""Percentual de alunos no nível adequado do Saeb (cortes do Inep para o VAAR) e indicador de aprendizagem aproximado, por rede. Só leitura.

Os níveis do banco têm 25 pontos. O limite foi conferido reconstruindo a média de cada município pela distribuição: o nível 0 vai até 125 no 5º ano,
200 no 9º ano e 225 no ensino médio (erro mediano de até 3 pontos em cerca de 147 mil resultados de 2019 a 2025). Os cortes da Nota Técnica 2/2026 do Inep
(LP 200/275/300 e MT 225/300/350) caem em divisas de nível, por isso o percentual sai por soma, sem interpolação.

Aproximações: aprovação da rede sem o desconto por aluno sem informação; peso de 5º e 9º ano pelas matrículas da etapa (o arquivo de participação do Inep mascara a escola e não
separa a rede); sem equidade (IndEqui) e sem participação de 2025. Aprovação só está carregada para Alagoas: fora daqui, `validar` compara só o percentual de adequado.
Uso: adequado_vaar.py validar
"""
import statistics as st, sys
from collections import defaultdict
from financiamento_potencial import q

INI = {(5, "LP"): 4, (5, "MT"): 5, (9, "LP"): 4, (9, "MT"): 5, (12, "LP"): 4, (12, "MT"): 6}
CORTE = {(5, "LP"): 200, (5, "MT"): 225, (9, "LP"): 275, (9, "MT"): 300, (12, "LP"): 300, (12, "MT"): 350}


def carregar_adequado(rede="municipal", so_uf=None):
    """ad[(ibge, ano)][(serie, comp)] = % adequado; apr[(ibge, ano)] = (AI, AF, matr. AI, matr. AF)."""
    ad = defaultdict(dict)
    for r in q(f"select codigo_ibge c, ano_referencia a, serie s, componente k, niveis from observatorio.saeb_do_municipio where rede='{rede}' and media is not null"):
        n = [0.0 if x in ("NULL", "") else float(x) for x in r["niveis"].strip("{}").split(",")]
        if 97 < sum(n) < 103:
            ad[(int(r["c"]), int(r["a"]))][(int(r["s"]), r["k"])] = 100 * sum(n[INI[(int(r["s"]), r["k"])]:]) / sum(n)
    apr = {(int(r["c"]), int(r["ano"])): tuple(float(r[k]) if r[k] else None for k in ("ai", "af", "mi", "mf")) for r in q(f"""
        select m.codigo_ibge c, r.ano, sum(r.aprovacao_anos_iniciais*c.matriculas_anos_iniciais)/nullif(sum(c.matriculas_anos_iniciais) filter (where r.aprovacao_anos_iniciais is not null),0) ai,
               sum(r.aprovacao_anos_finais*c.matriculas_anos_finais)/nullif(sum(c.matriculas_anos_finais) filter (where r.aprovacao_anos_finais is not null),0) af,
               sum(c.matriculas_anos_iniciais) mi, sum(c.matriculas_anos_finais) mf
        from observatorio.rendimento_da_instituicao r join observatorio.instituicoes i on i.codigo_inep=r.codigo_inep join observatorio.municipios m on m.id=i.municipio_id
        join observatorio.censo_da_instituicao c on c.codigo_inep=r.codigo_inep and c.edicao=2025 where i.rede='{rede.upper()}' and r.ano in (2023,2025) group by 1,2""")}
    return ad, apr


def indicador(ad, apr, c, a):
    """(P médio % adequado, aprovação %, IND 0 a 10) aproximados para a rede municipal; None se faltar dado. Usa as séries com dado em 2023 e 2025."""
    com = [s for s in (5, 9) if all((s, k) in ad.get((c, y), {}) for k in ("LP", "MT") for y in (2023, 2025))]
    ap = apr.get((c, a))
    if not com or not ap:
        return None
    w = {5: (ap[2] or 0) / 5, 9: (ap[3] or 0) / 4}  # alunos por série, aproximado pelas matrículas da etapa em 2025
    if not all(w[s] for s in com):
        w = {s: 1.0 for s in com}
    p = sum(w[s] * (ad[(c, a)][(s, "LP")] + ad[(c, a)][(s, "MT")]) / 2 for s in com) / sum(w[s] for s in com)
    xs = [(t, m) for t, m in ((ap[0], ap[2]), (ap[1], ap[3])) if t is not None and m]
    if not xs:
        return None
    t = sum(x * m for x, m in xs) / sum(m for _, m in xs)
    return p, t, p * t / 1000


def grupo(d):
    if "não apresentou" in d:
        return "cumpriu as 5, sem evolução"
    if d.startswith("Hab"):
        return "atendimento e aprendizagem" if "aprendizagem" in d and "atendimento" in d else "só aprendizagem" if "aprendizagem" in d else "só atendimento"
    return "não cumpriu a III" if "III" in d else "não cumpriu I, II ou V"


def validar():
    """Compara a variação 2023-2025 do % adequado (média simples das séries e componentes) com a decisão do FNDE para 2027, no país."""
    ad, _ = carregar_adequado()
    g = defaultdict(list)
    for r in q("select codigo_ibge c, decisao from staging.fnde_vaar where ano_referencia=2027"):
        x, y = ad.get((int(r["c"]), 2023), {}), ad.get((int(r["c"]), 2025), {})
        com = [k for k in x if k in y and k[0] in (5, 9)]
        if com:
            g[grupo(r["decisao"])].append(st.mean(y[k] - x[k] for k in com))
    for k, v in sorted(g.items(), key=lambda t: -len(t[1])):
        print(f"{k:30s} n={len(v):5d}  variação mediana {st.median(v):+.1f} p.p.  subiu em {100 * sum(a > 0 for a in v) / len(v):.0f}%")


if __name__ == "__main__":
    validar()

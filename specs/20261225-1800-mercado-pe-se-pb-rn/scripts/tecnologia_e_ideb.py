import psycopg2, statistics as st
from psycopg2.extras import RealDictCursor
con = psycopg2.connect("postgresql://thiagooliveira@localhost:5432/edutrilha"); cur = con.cursor(cursor_factory=RealDictCursor)
UFS = (24, 25, 26, 27, 28)
cur.execute("""SELECT codigo_ibge, ano_referencia a, valor::float8 v, indicador FROM observatorio.contexto_municipio
 WHERE codigo_ibge/100000 = ANY(%s) AND indicador IN ('despesa_educacao_tecnologia','despesa_educacao_tecnologia_percentual','matriculas_basica_municipal','despesa_educacao_liquidada')""", [list(UFS)])
d = {}
for r in cur.fetchall(): d.setdefault(r["codigo_ibge"], {}).setdefault(r["indicador"], {})[r["a"]] = r["v"]
cur.execute("""SELECT codigo_ibge, etapa, edicao, ideb::float8 i FROM observatorio.ideb_do_municipio WHERE rede='MUNICIPAL' AND ideb IS NOT NULL
 AND etapa IN ('ANOS_INICIAIS','ANOS_FINAIS') AND edicao IN (2019,2021,2023,2025) AND codigo_ibge/100000 = ANY(%s)""", [list(UFS)])
ideb = {}
for r in cur.fetchall(): ideb[(r["codigo_ibge"], r["etapa"], r["edicao"])] = r["i"]
print("anos de tecnologia por UF:")
cur.execute("""SELECT codigo_ibge/100000 uf, min(ano_referencia), max(ano_referencia), count(DISTINCT codigo_ibge) FROM observatorio.contexto_municipio
 WHERE indicador='despesa_educacao_tecnologia_percentual' AND codigo_ibge/100000 = ANY(%s) GROUP BY 1""", [list(UFS)]); print(cur.fetchall())
for etapa in ("ANOS_INICIAIS", "ANOS_FINAIS"):
  rows = []
  for c, x in d.items():
    pct = x.get("despesa_educacao_tecnologia_percentual", {})
    if not all(a in pct for a in (2023, 2024)): continue
    tec = x.get("despesa_educacao_tecnologia", {}); mat = x.get("matriculas_basica_municipal", {})
    m = mat.get(2024) or mat.get(2023)
    a0, a1 = ideb.get((c, etapa, 2023)), ideb.get((c, etapa, 2025))
    if not (m and a0 and a1): continue
    por_aluno = (tec.get(2023, 0) + tec.get(2024, 0)) / 2 / m
    rows.append((c, por_aluno, a0, a1 - a0))
  # grupos: sem gasto, gasto baixo, gasto alto (mediana dos que gastam)
  com = sorted(r[1] for r in rows if r[1] > 0); med = st.median(com) if com else 0
  grupos = {"sem gasto": [r for r in rows if r[1] == 0], "até a mediana": [r for r in rows if 0 < r[1] <= med], "acima da mediana": [r for r in rows if r[1] > med]}
  print(f"\n{etapa}: {len(rows)} redes com MSC 2023-24 e Ideb 2023 e 2025; mediana de quem gasta R$ {med:.1f}/aluno/ano")
  for g, rs in grupos.items():
    if rs: print(f"  {g:17s} n={len(rs):3d}  Ideb 2023 médio {st.mean(r[2] for r in rs):.2f}  variação 2023→25 média {st.mean(r[3] for r in rs):+.2f}  mediana {st.median(r[3] for r in rs):+.2f}")
  # controle pelo ponto de partida: comparar dentro de faixas de Ideb 2023
  print("  mesmo ponto de partida (faixa de Ideb 2023): variação média sem gasto | com gasto")
  for lo, hi in ((0, 4.5), (4.5, 5.5), (5.5, 6.5), (6.5, 10)):
    s = [r[3] for r in rows if lo <= r[2] < hi and r[1] == 0]; g = [r[3] for r in rows if lo <= r[2] < hi and r[1] > 0]
    if s and g: print(f"    {lo}-{hi}: {st.mean(s):+.2f} (n={len(s)}) | {st.mean(g):+.2f} (n={len(g)})")
  # correlação entre gasto por aluno e variação, entre quem gasta
  xs = [r[1] for r in rows if r[1] > 0]; ys = [r[3] for r in rows if r[1] > 0]
  if len(xs) > 5: print(f"  correlação gasto/aluno × variação (quem gasta): {st.correlation(xs, ys):+.2f}; com o Ideb 2023: {st.correlation([r[2] for r in rows if r[1]>0], ys):+.2f}")

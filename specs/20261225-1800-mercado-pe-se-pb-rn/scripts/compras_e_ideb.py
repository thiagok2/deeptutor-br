import psycopg2, statistics as st
from psycopg2.extras import RealDictCursor
con = psycopg2.connect("postgresql://thiagooliveira@localhost:5432/edutrilha"); cur = con.cursor(cursor_factory=RealDictCursor)
GRUPOS = {"tecnologia pedagógica": ("software: educação", "plataforma e conteúdo digital", "robótica e tecnologia"),
          "material e programa pedagógico": ("sistema de ensino, apostila e livro", "programa pedagógico", "avaliação e simulado", "alfabetização e reforço", "formação de professores")}
cur.execute("""SELECT codigo_ibge, categoria, sum(valor)::float8 v FROM observatorio.compras_solucoes WHERE uf='AL' AND esfera='municipal' AND ano IN (2023,2024) GROUP BY 1,2""")
comp = {}
for r in cur.fetchall(): comp.setdefault(r["codigo_ibge"], {})[r["categoria"]] = r["v"]
cur.execute("""SELECT DISTINCT ON (codigo_ibge) codigo_ibge, valor::float8 m FROM observatorio.contexto_municipio WHERE indicador='matriculas_basica_municipal' AND codigo_ibge/100000=27 AND ano_referencia<=2024 ORDER BY codigo_ibge, ano_referencia DESC""")
mat = {r["codigo_ibge"]: r["m"] for r in cur.fetchall()}
for etapa in ("ANOS_INICIAIS", "ANOS_FINAIS"):
  cur.execute("""SELECT a.codigo_ibge, a.ideb::float8 i0, b.ideb::float8 i1 FROM observatorio.ideb_do_municipio a JOIN observatorio.ideb_do_municipio b
     ON b.codigo_ibge=a.codigo_ibge AND b.rede=a.rede AND b.etapa=a.etapa AND b.edicao=2025 WHERE a.rede='MUNICIPAL' AND a.etapa=%s AND a.edicao=2023
     AND a.codigo_ibge/100000=27 AND a.ideb IS NOT NULL AND b.ideb IS NOT NULL""", [etapa])
  rows = cur.fetchall()
  print(f"\nAL {etapa}: {len(rows)} redes")
  for g, cats in GRUPOS.items():
    com = [r for r in rows if sum(comp.get(r["codigo_ibge"], {}).get(c) or 0 for c in cats) / max(1, mat.get(r["codigo_ibge"], 1)) > 20]  # > R$ 20/aluno em 2 anos
    sem = [r for r in rows if r not in com]
    f = lambda rs: f"n={len(rs):3d} Ideb23 {st.mean(r['i0'] for r in rs):.2f} var {st.mean(r['i1']-r['i0'] for r in rs):+.2f}" if rs else "—"
    print(f"  {g:32s} comprou (>R$20/aluno): {f(com)} | não: {f(sem)}")

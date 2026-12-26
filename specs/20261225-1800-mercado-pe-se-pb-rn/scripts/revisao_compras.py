import re, psycopg2, collections
from psycopg2.extras import RealDictCursor
cur = psycopg2.connect("postgresql://thiagooliveira@localhost:5432/edutrilha").cursor(cursor_factory=RealDictCursor)
cur.execute("""SELECT c.*, m.nome, (SELECT valor FROM observatorio.contexto_municipio x WHERE x.codigo_ibge=c.codigo_ibge AND indicador='matriculas_basica_municipal' ORDER BY ano_referencia DESC LIMIT 1) mat
  FROM observatorio.compras_solucoes c LEFT JOIN observatorio.municipios m USING (codigo_ibge) WHERE c.uf=%s AND c.esfera='municipal' AND c.categoria NOT LIKE 'software:%%'""", [__import__('sys').argv[1] if len(__import__('sys').argv) > 1 else 'AL'])
cs = [dict(r) for r in cur.fetchall()]
ok = [c for c in cs if not (c["mat"] and c["valor"] and float(c["valor"])/float(c["mat"]) > 3000)]
print(len(cs), "compras pedagógicas AL;", len(ok), "sem valor fora do comum; total R$", round(sum(float(c['valor'] or 0) for c in ok)/1e6,1), "mi")
MAT = re.compile(r"livro|apostila|material did|did[áa]tic|kit|cole[çc][ãa]o|sistema (estruturado )?de ensino|m[óo]dulo|caderno|impresso", re.I)
SERV = re.compile(r"forma[çc][ãa]o|capacita|assessor|consultor|acompanhamento|mentoria|monitoramento|avalia[çc]|plataforma|digital|licen[çc]a|acesso|online|treinamento|implanta", re.I)
casada = [c for c in ok if MAT.search(c["objeto"] or "") and SERV.search(c["objeto"] or "")]
print("\nMATERIAL + SERVIÇO no mesmo objeto:", len(casada), "compras, R$", round(sum(float(c['valor'] or 0) for c in casada)/1e6,1), "mi,", len({c['codigo_ibge'] for c in casada}), "redes")
print("  modalidades:", collections.Counter(c["modalidade"] for c in casada).most_common())
for c in sorted(casada, key=lambda c: -float(c["valor"] or 0))[:12]:
    print(f"  {c['nome'][:18]:18s} {c['ano']} R${float(c['valor'] or 0)/1e6:6.2f}mi {c['modalidade'] or '':16s} {(c['fornecedor'] or '')[:28]:28s} | {(c['objeto'] or '')[:150]}")
mat_fund = [c for c in ok if c["categoria"] == "sistema de ensino, apostila e livro"]
print("\nSISTEMA DE ENSINO / APOSTILA / LIVRO:", len(mat_fund), "R$", round(sum(float(c['valor'] or 0) for c in mat_fund)/1e6,1), "mi,", len({c['codigo_ibge'] for c in mat_fund}), "redes")
print("  modalidades:", collections.Counter(c["modalidade"] for c in mat_fund).most_common())
print("  com ata de registro:", sum(1 for c in mat_fund if c["ata_de_registro"]))
ETAPA = re.compile(r"fundamental|anos iniciais|anos finais|1[ºo°] ao 5|6[ºo°] ao 9|1[ºo°] ao 9", re.I)
print("  citam o ensino fundamental (etapa com livro do PNLD):", sum(1 for c in mat_fund if ETAPA.search(c["objeto"] or "")))
f = collections.defaultdict(lambda: [0.0, set(), 0]); NOME = {}
for c in mat_fund:
    k = (c["cnpj"] or "")[:8] or c["fornecedor"] or "?"; f.setdefault(k, [0.0, set(), 0]); NOME[k] = c["fornecedor"] or "?"; f[k][0] += float(c["valor"] or 0); f[k][1].add(c["nome"]); f[k][2] += 1
print("  fornecedores:")
for k, v in sorted(f.items(), key=lambda kv: -kv[1][0])[:12]:
    print(f"    {NOME[k][:40]:40s} R${v[0]/1e6:6.2f}mi {v[2]:3d} compras {len(v[1]):2d} redes")
print("\nINEXIGIBILIDADE por categoria (valor, compras):")
ine = collections.defaultdict(lambda: [0.0, 0])
for c in ok:
    if c["modalidade"] and "inexig" in c["modalidade"].lower():
        ine[c["categoria"]][0] += float(c["valor"] or 0); ine[c["categoria"]][1] += 1
tot = collections.defaultdict(float)
for c in ok: tot[c["categoria"]] += float(c["valor"] or 0)
for k, v in sorted(ine.items(), key=lambda kv: -kv[1][0]):
    print(f"  {k:38s} R${v[0]/1e6:6.1f}mi de R${tot[k]/1e6:6.1f}mi ({100*v[0]/tot[k]:.0f}%), {v[1]} compras")
print("\nMESMO FORNECEDOR (raiz do CNPJ) EM 3+ REDES, material e serviço:")
g = collections.defaultdict(list)
for c in ok:
    if c["cnpj"]: g[c["cnpj"][:8]].append(c)
for k, l in sorted(g.items(), key=lambda kv: -sum(float(c['valor'] or 0) for c in kv[1])):
    redes = sorted({c['nome'] for c in l})
    if len(redes) < 3: continue
    print(f"  {l[0]['fornecedor'][:32]:32s} {len(redes):2d} redes R${sum(float(c['valor'] or 0) for c in l)/1e6:5.1f}mi atas={sum(1 for c in l if c['ata_de_registro'])} inex={sum(1 for c in l if 'inexig' in (c['modalidade'] or '').lower())} cats={sorted({c['categoria'] for c in l})}")

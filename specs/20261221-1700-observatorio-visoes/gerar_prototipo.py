"""Gera prototipo.html com dados reais do banco local (só leitura). Uso: .venv/bin/python specs/20261221-1700-observatorio-visoes/gerar_prototipo.py"""
import json
import statistics as st
import subprocess
from pathlib import Path

AQUI = Path(__file__).parent
REDES = [("m2704302", "Maceió · rede municipal"), ("m2706307", "Palmeira dos Índios · rede municipal"), ("m2705507", "Murici · rede municipal"), ("e27", "Alagoas · rede estadual")]


def consulta(sql: str) -> list[dict]:
    r = subprocess.run(["psql", "edutrilha", "-XAt", "-v", "ON_ERROR_STOP=1", "-c", f"select coalesce(json_agg(t),'[]') from ({sql}) t"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def reta(pares):
    r = st.linear_regression([a for a, _ in pares], [b for _, b in pares])
    desvio = st.pstdev([b - (r.slope * a + r.intercept) for a, b in pares])
    return {"a": round(r.slope, 4), "b": round(r.intercept, 4), "faixa": round(desvio / 2, 2), "n": len(pares)}


ESCOLA = """observatorio.ideb_da_instituicao b join observatorio.instituicoes i using(codigo_inep) join observatorio.municipios m on m.id=i.municipio_id"""
CHAVE = "case when i.rede='MUNICIPAL' then 'm'||m.codigo_ibge else 'e27' end"
DELAS = "((i.rede='MUNICIPAL' and m.codigo_ibge in (2704302,2705507,2706307)) or (i.rede='ESTADUAL' and m.codigo_ibge/100000=27))"
escolas = consulta(f"""select {CHAVE} r, b.etapa e, i.nome, m.nome mun, round(x.inse_media,2) inse, round(b.nota_padronizada,2) n, round(b.rendimento,4) p, b.ideb,
   round(q.nota_padronizada,2) n0, round(q.rendimento,4) p0, q.ideb ideb0,
   case b.etapa when 'ANOS_INICIAIS' then s.matriculas_anos_iniciais when 'ANOS_FINAIS' then s.matriculas_anos_finais else s.matriculas_ensino_medio end al
 from {ESCOLA} left join observatorio.indicadores_da_instituicao x on x.codigo_inep=b.codigo_inep and x.edicao=2023
 left join observatorio.ideb_da_instituicao q on q.codigo_inep=b.codigo_inep and q.etapa=b.etapa and q.edicao=2023
 left join observatorio.censo_da_instituicao s on s.codigo_inep=b.codigo_inep and s.edicao=2025
 where b.edicao=2025 and b.nota_padronizada is not null and {DELAS} order by i.nome""")
faixas = consulta(f"select {CHAVE} r, b.etapa e, b.edicao a, i.nome, round(b.nota_padronizada,2) n from {ESCOLA} where b.edicao>=2013 and b.nota_padronizada is not null and {DELAS}")
pais = consulta(f"""select b.etapa e, x.inse_media x, b.nota_padronizada n from {ESCOLA} join observatorio.indicadores_da_instituicao x on x.codigo_inep=b.codigo_inep and x.edicao=2023
 where b.edicao=2025 and b.nota_padronizada is not null and x.inse_media is not null and i.rede in ('MUNICIPAL','ESTADUAL','FEDERAL')""")
retas = {e: reta([(d["x"], d["n"]) for d in pais if d["e"] == e]) for e in ("ANOS_INICIAIS", "ANOS_FINAIS", "ENSINO_MEDIO")}
caminho = consulta("""select 'm'||codigo_ibge r, etapa e, edicao a, round(nota_padronizada,2) n, round(rendimento,4) p, ideb from observatorio.ideb_do_municipio
   where codigo_ibge in (2704302,2705507,2706307) and rede='MUNICIPAL' and nota_padronizada is not null and rendimento is not null
 union all select case nivel when 'UF' then 'e'||codigo_territorio else 'BR' end, etapa, edicao, round(nota_padronizada,2), round(rendimento,4), ideb from observatorio.ideb_do_territorio
   where ((nivel='UF' and rede='ESTADUAL') or (nivel='BRASIL' and rede='PUBLICA')) and nota_padronizada is not null and rendimento is not null and etapa<>'ENSINO_MEDIO_INTEGRADO' order by 3""")
estados = consulta("""select u.sigla s, u.nome, b.etapa e, 'e'||u.codigo_ibge r, round(b.nota_padronizada,2) n, b.ideb, q.ideb ideb19, g.g25, g.g19, k.inse, k.al
 from observatorio.ideb_do_territorio b join observatorio.ufs u on u.codigo_ibge=b.codigo_territorio
 left join observatorio.ideb_do_territorio q on q.nivel='UF' and q.codigo_territorio=b.codigo_territorio and q.rede=b.rede and q.etapa=b.etapa and q.edicao=2019
 left join (select local, round(max(valor) filter (where ano_referencia=2025)) g25, round(max(valor) filter (where ano_referencia=2019)) g19 from observatorio.contexto_uf
   where indicador='gasto_aluno_tesouro_liquidado_corrigido_ipca' group by 1) g on g.local=u.sigla
 left join (select m.codigo_ibge/100000 uf, t.e, round((sum(x.inse_media*t.al)/nullif(sum(t.al),0))::numeric,3) inse, sum(t.al) al from observatorio.censo_da_instituicao s
   join observatorio.instituicoes i using(codigo_inep) join observatorio.municipios m on m.id=i.municipio_id join observatorio.indicadores_da_instituicao x on x.codigo_inep=s.codigo_inep and x.edicao=2023
   cross join lateral (values ('ANOS_FINAIS',s.matriculas_anos_finais),('ENSINO_MEDIO',s.matriculas_ensino_medio)) t(e,al)
   where s.edicao=2025 and i.rede='ESTADUAL' and x.inse_media is not null and t.al>0 group by 1,2) k on k.uf=u.codigo_ibge and k.e=b.etapa
 where b.nivel='UF' and b.rede='ESTADUAL' and b.edicao=2025 and b.etapa in ('ANOS_FINAIS','ENSINO_MEDIO') order by u.nome""")
retas_uf = {e: reta([(d["inse"], d["n"]) for d in estados if d["e"] == e]) for e in ("ANOS_FINAIS", "ENSINO_MEDIO")}
# A conta fecha: diferença do Ideb = parte da nota + parte da aprovação, com as duas edições pesando igual.
for d in escolas:
    if d["n0"] and d["p0"] and d["p"]:
        assert abs((d["n"] - d["n0"]) * (d["p"] + d["p0"]) / 2 + (d["p"] - d["p0"]) * (d["n"] + d["n0"]) / 2 - (d["n"] * d["p"] - d["n0"] * d["p0"])) < 1e-9
        assert abs(d["n"] * d["p"] - d["ideb"]) < 0.12, d
print(len(escolas), "escolas,", sum(d["inse"] is None for d in escolas), "sem nível socioeconômico;", len(faixas), "pontos na faixa;", len(caminho), "no caminho;", len(estados), "estados")
print("retas", retas, retas_uf)
for r, nome in REDES:
    for e in retas:
        l = [d for d in escolas if d["r"] == r and d["e"] == e and d["inse"]]
        if l:
            dif = [d["n"] - retas[e]["a"] * d["inse"] - retas[e]["b"] for d in l]
            print(nome, e, len(l), "acima", sum(x > retas[e]["faixa"] for x in dif), "perto", sum(abs(x) <= retas[e]["faixa"] for x in dif), "abaixo", sum(x < -retas[e]["faixa"] for x in dif))
D = {"redes": REDES, "escolas": escolas, "faixas": faixas, "caminho": caminho, "estados": estados, "retas": retas, "retasUf": retas_uf}
(AQUI / "prototipo.html").write_text((AQUI / "prototipo.modelo.html").read_text().replace("/*DADOS*/", "const D=" + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + ";"))

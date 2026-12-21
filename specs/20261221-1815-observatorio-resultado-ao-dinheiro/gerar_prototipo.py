"""Gera prototipo.html com dados reais do banco local (só leitura). Uso: .venv/bin/python specs/20261221-1815-observatorio-resultado-ao-dinheiro/gerar_prototipo.py"""
import json
import statistics as st
import subprocess
from pathlib import Path

AQUI = Path(__file__).parent


def consulta(sql: str) -> list[dict]:
    r = subprocess.run(["psql", "edutrilha", "-XAt", "-v", "ON_ERROR_STOP=1", "-c", f"select coalesce(json_agg(t),'[]') from ({sql}) t"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


redes = consulta("""select v.exercicio a, v.codigo_ibge c, coalesce(m.nome, u2.nome) nome, coalesce(u.sigla, u2.sigla) uf, round(v.mat_fim) al, round(v.delta_aprend::numeric,2) d,
    left(v.melhorou_aprend,3)='Sim' ma, v.melhorou_atend='Sim' mt, v.hab5='Sim' h, v.cond3='Sim' c3, v.recebe_aprend='Sim' ra, v.recebe_atend='Sim' rt, round(f.valor) v,
    regexp_replace(p.decisao, '^Não Habilitado \\.\\s*', '') dec
  from staging.inep_vaar v left join observatorio.municipios m on m.codigo_ibge=v.codigo_ibge left join observatorio.ufs u on u.codigo_ibge=v.codigo_ibge/100000
  left join observatorio.ufs u2 on u2.codigo_ibge=v.codigo_ibge
  left join staging.fnde_vaar_valor f on f.codigo_ibge=v.codigo_ibge and f.ano_referencia=v.exercicio and f.valor>0
  left join staging.fnde_vaar p on p.codigo_ibge=v.codigo_ibge and p.ano_referencia=v.exercicio and p.decisao like 'Não%' order by nome""")
for d in redes:
    n = d["ra"] + d["rt"]
    # g: 2 = as duas parcelas; 1 = uma; M = melhorou a aprendizagem e foi zerada por uma condição; Z = zerada, sem melhorar; C = cumpriu e nada melhorou.
    # A permanência não entra no "melhorou": o Inep conta ali quem só se manteve, e daria 97% das redes.
    d["g"] = str(n) if n else "C" if d["h"] else "M" if d["ma"] else "Z"
    assert n == 0 or d["h"], d
    assert d["v"] is None or n > 0, d
antes = consulta("select codigo_ibge c, ano_referencia a, round(valor) v from staging.fnde_vaar_valor where ano_referencia in (2023,2024) and valor>0")
ref = {}
for ano in (2025, 2026):
    pa = lambda f: sorted(d["v"] / d["al"] for d in redes if d["a"] == ano and d["c"] > 100 and d["v"] and d["al"] and f(d))
    duas, so_a, so_t = pa(lambda d: d["ra"] and d["rt"]), pa(lambda d: d["ra"] and not d["rt"]), pa(lambda d: d["rt"] and not d["ra"])
    q = st.quantiles(duas, n=10)
    ref[ano] = {"duas": round(st.median(duas)), "de": round(q[0]), "ate": round(q[8]), "aprend": round(st.median(so_a)), "atend": round(st.median(so_t))}
    print(ano, ref[ano])
for ano in (2025, 2026, 2027):
    m = [d for d in redes if d["a"] == ano and d["c"] > 100]
    print(ano, len(m), {g: sum(d["g"] == g for d in m) for g in "21MZC"}, "soma mi", round(sum(d["v"] or 0 for d in m) / 1e6))
    print("   sem cumprir por causa da III:", sum(not d["h"] and not d["c3"] for d in m), "| por outra:", sum(not d["h"] and d["c3"] for d in m))
campos = ["a", "c", "nome", "uf", "al", "d", "ma", "mt", "h", "c3", "g", "v", "dec"]
D = {"campos": campos, "redes": [[d[k] if not isinstance(d[k], bool) else int(d[k]) for k in campos] for d in redes], "antes": [[d["c"], d["a"], d["v"]] for d in antes], "ref": ref}
(AQUI / "prototipo.html").write_text((AQUI / "prototipo.modelo.html").read_text().replace("/*DADOS*/", "const D=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"))

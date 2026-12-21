"""Gera prototipo.html com dados reais do banco local (só leitura). Uso: .venv/bin/python specs/20261221-1615-observatorio-quadrantes/gerar_prototipo.py"""
import json
import subprocess
from pathlib import Path

AQUI = Path(__file__).parent


def consulta(sql: str) -> list[dict]:
    r = subprocess.run(["psql", "edutrilha", "-XAt", "-c", f"select coalesce(json_agg(t),'[]') from ({sql}) t"], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


CAMPOS = """round((b.rendimento*100)::numeric,1) aprov, round(b.nota_padronizada::numeric,2) nota, round(b.ideb::numeric,1) ideb, round(b.proficiencia_lp::numeric) lp,
 round(b.proficiencia_mt::numeric) mt, round((b.nota_padronizada-p.nota_padronizada)::numeric,2) evol"""
escolas = consulta(f"""select m.codigo_ibge c, b.etapa e, i.nome, {CAMPOS},
   case b.etapa when 'ANOS_INICIAIS' then s.matriculas_anos_iniciais else s.matriculas_anos_finais end alunos
 from observatorio.ideb_da_instituicao b join observatorio.instituicoes i using(codigo_inep) join observatorio.municipios m on m.id=i.municipio_id
 left join observatorio.ideb_da_instituicao p on p.codigo_inep=b.codigo_inep and p.etapa=b.etapa and p.edicao=2023
 left join observatorio.censo_da_instituicao s on s.codigo_inep=b.codigo_inep and s.edicao=2025
 where b.edicao=2025 and b.ideb is not null and i.rede='MUNICIPAL' and b.etapa in ('ANOS_INICIAIS','ANOS_FINAIS') and m.codigo_ibge in (2704302,2705507,2706307,2700300)""")
redes = consulta(f"""select b.codigo_ibge c, m.nome, b.etapa e, {CAMPOS} from observatorio.ideb_do_municipio b join observatorio.municipios m using(codigo_ibge)
 left join observatorio.ideb_do_municipio p on p.codigo_ibge=b.codigo_ibge and p.rede=b.rede and p.etapa=b.etapa and p.edicao=2023
 where b.edicao=2025 and b.rede='MUNICIPAL' and b.etapa in ('ANOS_INICIAIS','ANOS_FINAIS') and b.codigo_ibge in (2704302,2705507,2706307,2700300)""")
estados = consulta(f"""select coalesce(u.sigla,'BR') s, coalesce(u.nome,'Brasil') nome, b.etapa e, {CAMPOS},
   (select sum(valor) from observatorio.contexto_uf x where x.local=u.sigla and x.ano_referencia=2025 and x.indicador in (lower('matriculas_'||b.etapa)||'_estadual', lower('matriculas_'||b.etapa)||'_municipal')) alunos
 from observatorio.ideb_do_territorio b left join observatorio.ufs u on b.nivel='UF' and u.codigo_ibge=b.codigo_territorio
 left join observatorio.ideb_do_territorio p on p.nivel=b.nivel and p.codigo_territorio=b.codigo_territorio and p.rede=b.rede and p.etapa=b.etapa and p.edicao=2023
 where b.nivel in ('UF','BRASIL') and b.edicao=2025 and b.rede='PUBLICA' and b.etapa in ('ANOS_INICIAIS','ANOS_FINAIS')""")
print(len(escolas), "escolas;", len(redes), "redes;", len(estados), "estados e Brasil;", sum(1 for e in escolas if not e["alunos"]), "escolas sem matrícula")
modelo = (AQUI / "prototipo.modelo.html").read_text()
(AQUI / "prototipo.html").write_text(modelo.replace("/*DADOS*/", "const D=" + json.dumps({"escolas": escolas, "redes": redes, "estados": estados}, ensure_ascii=False).replace("</", "<\\/") + ";"))

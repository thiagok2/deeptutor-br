"""Relatório de cobertura de questões por descritor (spec 20261228-1400, D1). Sem IA; o banco só é lido.

    set -a; source .env; set +a
    .venv/bin/python scripts/cobertura_questoes.py --ano "9º ano" --componente MT
    .venv/bin/python scripts/cobertura_questoes.py --todos            # anos de prova
    .venv/bin/python scripts/cobertura_questoes.py --todos --leves    # anos leves
Grava ``especialistas/questoes/cobertura/<comp>-<n>ano.md`` e ``.json``. Recusa banco que não seja local (P4).
"""

import argparse
import json
from pathlib import Path

from deeptutor.edutrilha.banco_questoes import cobertura, repositorio

SAIDA = Path(__file__).resolve().parents[1] / "especialistas" / "questoes" / "cobertura"

ap = argparse.ArgumentParser()
ap.add_argument("--ano")
ap.add_argument("--componente", choices=("MT", "LP"))
ap.add_argument("--todos", action="store_true")
ap.add_argument("--leves", action="store_true")
a = ap.parse_args()

repositorio.exigir_banco_local()
if a.todos:
    anos = cobertura.ANOS_LEVES if a.leves else cobertura.ANOS_DE_PROVA
    pares = [(c, f"{n}º ano") for n in anos for c in ("MT", "LP")]
else:
    if not (a.ano and a.componente):
        ap.error("use --ano e --componente, ou --todos")
    pares = [(a.componente, a.ano)]

SAIDA.mkdir(parents=True, exist_ok=True)
for comp, ano in pares:
    questoes = repositorio.ativas(comp, ano) + cobertura.externas(comp, ano)
    mapa = cobertura.niveis_do_mapa(comp, ano)
    linhas, fora = cobertura.relatorio(comp, ano, questoes, mapa=mapa)
    n = cobertura.numero_do_ano(ano)
    nome = f"{comp.lower()}-{n}ano"
    sem_mapa = n in cobertura.ANOS_DE_PROVA and not mapa
    (SAIDA / f"{nome}.md").write_text(cobertura.texto_md(comp, ano, linhas, fora, sem_mapa), encoding="utf-8")
    (SAIDA / f"{nome}.json").write_text(
        json.dumps(cobertura.para_json(linhas, fora), ensure_ascii=False, indent=1), encoding="utf-8"
    )
    zero = sum(1 for ln in linhas if ln.distintas == 0)
    print(f"{comp} {ano}: {len(linhas)} na base, {zero} sem questão, "
          f"{sum(1 for ln in linhas if ln.faltam)} abaixo da meta, faltam {sum(ln.faltam for ln in linhas)}")

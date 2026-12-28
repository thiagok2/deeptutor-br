#!/usr/bin/env python3
"""Copia para produção as questões desta spec que estão no banco local (tutor.questoes). Só insere: nada é apagado.

  .venv/bin/python specs/20261227-1700-especialistas-por-ano/scripts/copiar_questoes_prod.py [--executar]

Entra: as do 5º desta spec (sementes EDUTRILHA e variantes TUTOR_VARIANTE) e as TUTOR_NOVO dos anos leves (3º, 4º, 6º,
7º e 8º). Não entram as TUTOR_NOVO do 5º e do 9º (são da spec 20261228-1400). Origem: EDUTRILHA_DATABASE_URL do .env do
repositório (local). Destino: POSTGRES_* do .env do workspace (produção). Sem --executar, a conexão de produção é só de
leitura e o script mostra o que entraria e o que já existe lá. Ids que já existem em produção ficam como estão.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

RAIZ = Path(__file__).resolve().parents[3]
FILTRO = """removido_em is null and (
  (ano_avaliado = '5º ano' and origem in ('EDUTRILHA', 'TUTOR_VARIANTE'))
  or (ano_avaliado in ('3º ano', '4º ano', '6º ano', '7º ano', '8º ano') and origem = 'TUTOR_NOVO'))"""
# Sementes antes das variantes (semente_id aponta para elas).
ORDEM = "case origem when 'EDUTRILHA' then 0 else 1 end, ano_avaliado, componente, id"


def ler_env(caminho: Path) -> dict[str, str]:
    env = {}
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        if "=" in linha and not linha.lstrip().startswith("#"):
            k, v = linha.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--executar", action="store_true")
    a = ap.parse_args()
    local = ler_env(RAIZ / ".env")["EDUTRILHA_DATABASE_URL"]
    p = ler_env(RAIZ.parent / ".env")
    prod = dict(host=p["POSTGRES_HOST"], port=p.get("POSTGRES_PORT") or "5432", user=p["POSTGRES_USER"],
                password=p["POSTGRES_PASSWORD"], dbname=p["POSTGRES_DB"])

    with psycopg.connect(local, row_factory=dict_row) as c:
        linhas = c.execute(f"select * from tutor.questoes where {FILTRO} order by {ORDEM}").fetchall()
    colunas = [k for k in linhas[0] if k not in ("usos",)]

    opcoes = "" if a.executar else "-c default_transaction_read_only=on"
    with psycopg.connect(**prod, options=opcoes, row_factory=dict_row) as c:
        ja = {r["id"] for r in c.execute("select id from tutor.questoes where id = any(%s)",
                                         ([r["id"] for r in linhas],)).fetchall()}
        novas = [r for r in linhas if r["id"] not in ja]
        resumo: dict[tuple, int] = {}
        for r in novas:
            k = (r["ano_avaliado"], r["componente"], r["origem"])
            resumo[k] = resumo.get(k, 0) + 1
        print(f"local: {len(linhas)} da spec; já em produção: {len(ja)}; entram: {len(novas)}")
        for k, n in sorted(resumo.items()):
            print(f"   {k[0]} {k[1]} {k[2]}: {n}")
        if not a.executar or not novas:
            return 0
        sql = (f"insert into tutor.questoes ({', '.join(colunas)}) values ({', '.join(['%s'] * len(colunas))}) "
               "on conflict (id) do nothing")
        with c.transaction(), c.cursor() as cur:
            cur.executemany(sql, [[Jsonb(r[k]) if isinstance(r[k], (dict, list)) else r[k] for k in colunas]
                                  for r in novas])
        n = c.execute("select count(*) n from tutor.questoes where id = any(%s)",
                      ([r["id"] for r in linhas],)).fetchone()["n"]
        print(f"gravado; em produção agora: {n} de {len(linhas)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

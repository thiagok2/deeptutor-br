#!/usr/bin/env python3
"""Copia para produção as questões novas da spec 20261228-1400 (cobertura) que estão no banco local. Só insere.

  .venv/bin/python specs/20261228-1400-cobertura-de-questoes/scripts/copiar_questoes_prod.py [--executar]

Entra: todas as TUTOR_NOVO ativas do 3º ao 9º ano (MT e LP). As que já existem em produção (carga de 28/12 da spec
20261227-1700) ficam como estão. Os itens externos (livros/questoes-externas) não estão no banco e não entram.
Origem: EDUTRILHA_DATABASE_URL do .env do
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
FILTRO = """removido_em is null and origem = 'TUTOR_NOVO'
  and ano_avaliado in ('3º ano', '4º ano', '5º ano', '6º ano', '7º ano', '8º ano', '9º ano')"""
ORDEM = "ano_avaliado, componente, id"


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

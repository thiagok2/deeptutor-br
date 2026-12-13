"""Lote do multiplicador: gera variantes das sementes do EduTrilha e grava em ``tutor.questoes``.

Retomável (conta as variantes que já existem) e com orçamento (``--max-sementes``, ``--max-tentativas``).
Use um modelo forte de propósito: o banco é gerado uma vez e lido por todos os professores.

    .venv/bin/python scripts/multiplicar_questoes.py --componente MT --max-sementes 3 --alvo 5 --perfil llm-profile-default

Variáveis: EDUTRILHA_DB_* (papel tutor_app). Não imprime segredos.
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import json
import time
from pathlib import Path

from deeptutor.edutrilha.banco_questoes import multiplicador, repositorio

CATALOGO = Path(__file__).resolve().parents[1] / "data" / "user" / "settings" / "model_catalog.json"


def completar_com_perfil(perfil: str):
    from deeptutor.services.llm import factory

    dados = json.loads(CATALOGO.read_text(encoding="utf-8"))
    p = next(p for p in dados["services"]["llm"]["profiles"] if p["id"] == perfil)
    modelo = p["models"][0]["model"]

    async def completar(prompt, sistema, temp, max_tokens, imagem=None):
        extra = {"image_data": base64.b64encode(imagem).decode(), "image_mime_type": "image/png"} if imagem else {}
        return await factory.complete(
            prompt=prompt, system_prompt=sistema, model=modelo, api_key=p.get("api_key"),
            base_url=p.get("base_url") or None, binding=p.get("binding"), temperature=temp, max_tokens=max_tokens, **extra,
        )

    return completar, modelo


async def processar(s, alvo, max_tent, completar, sem, seco):
    async with sem:
        existentes = await asyncio.to_thread(repositorio.variantes_de, s.id)
        r = await multiplicador.multiplicar(s, existentes=existentes, alvo=alvo, max_tentativas=max_tent, completar=completar)
        gravadas = 0
        if not seco:
            for q in r.aceitas:
                gravadas += await asyncio.to_thread(repositorio.gravar, q)
        print(f"{s.id}: +{len(r.aceitas)} (tinha {len(existentes)}), {r.tentativas} tentativas, gravadas {gravadas}", flush=True)
        return r


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--componente", required=True, choices=["MT", "LP"])
    ap.add_argument("--ano", default="9º ano")
    ap.add_argument("--alvo", type=int, default=5)
    ap.add_argument("--max-tentativas", type=int, default=10)
    ap.add_argument("--max-sementes", type=int, default=3)
    ap.add_argument("--simultaneos", type=int, default=4)
    ap.add_argument("--perfil", default="llm-profile-default")
    ap.add_argument("--figuras", default="sem", choices=["sem", "so", "todas"], help="sementes sem figura (padrão), só com figura ou todas")
    ap.add_argument("--seco", action="store_true", help="não grava")
    a = ap.parse_args()
    completar, modelo = completar_com_perfil(a.perfil)
    sementes = repositorio.sementes_sem_variantes(a.componente, a.ano, a.alvo, a.max_sementes, a.figuras)
    print(f"modelo={modelo} sementes={len(sementes)} alvo={a.alvo}", flush=True)
    t0 = time.time()
    sem = asyncio.Semaphore(a.simultaneos)
    res = await asyncio.gather(*(processar(s, a.alvo, a.max_tentativas, completar, sem, a.seco) for s in sementes))
    ok = sum(len(r.aceitas) for r in res)
    tent = sum(r.tentativas for r in res)
    print(f"aprovadas {ok} em {tent} tentativas ({ok / max(tent, 1):.0%}), {time.time() - t0:.0f}s")


if __name__ == "__main__":
    asyncio.run(main())

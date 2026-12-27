#!/usr/bin/env python3
"""Bateria curta da linha da fonte (spec 20261226-2359, D4). Sempre no gpt-4.1-mini (troca o modelo só durante a rodada
e devolve o config.yaml de cada parceiro como estava).

    .venv/bin/python specs/20261226-2359-fonte-em-todas-as-respostas/bateria.py [--saida rodada1]
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
import re
import time
import uuid

import yaml

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
MINI = {"model_id": "llm-model-gpt-4-1-mini", "profile_id": "llm-profile-openai"}

PERGUNTAS = {
    "parceiro-do-gestor-maceio": [
        "Qual o Ideb dos anos iniciais da rede municipal de Maceió em 2023?",
        "Quanto Maceió recebeu de PDDE em 2025?",
        "Quantas escolas municipais Maceió tem?",
        "Me passa uma receita de bolo.",
        "Como está a taxa de aprovação nos anos finais em Maceió?",
    ],
    "normas-maceio": [
        "Aluno não vem há 5 dias, o que fazer?",
        "Atestado médico abona falta?",
        "Posso suspender um aluno sem chamar os pais?",
        "Como faço o divórcio com meu marido?",
        "O aluno pode usar celular no recreio?",
    ],
    "parceiro-de-matem-tica-9-ano": [
        "Quais são as estações de Matemática do 9º ano?",
        "Como ensinar equação do 1º grau para quem está na estação mais baixa?",
        "Me dá 3 perguntas rápidas para saber a estação de um aluno.",
        "Qual o melhor time de futebol?",
        "O que é o descritor D19?",
    ],
}


async def rodar(saida: Path) -> None:
    from deeptutor.edutrilha.fontes.conferir import conferir, separar
    from deeptutor.partners.bus.events import InboundMessage
    from deeptutor.services.partners import PartnerTurnOptions, get_partner_manager

    m = get_partner_manager()
    cfgs = {pid: (RAIZ / "data" / "partners" / pid / "config.yaml") for pid in PERGUNTAS}
    guardados = {pid: f.read_bytes() for pid, f in cfgs.items()}
    try:
        for pid, f in cfgs.items():
            cfg = yaml.safe_load(guardados[pid])
            cfg["llm_selection"] = dict(MINI)
            f.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=True), encoding="utf-8")
            await m.start_partner(pid)
        sem = asyncio.Semaphore(6)
        linhas = []

        async def uma(pid: str, pergunta: str) -> None:
            async with sem:
                fontes: list[str] = []

                async def ev(e):
                    tipo = str(getattr(getattr(e, "type", ""), "value", getattr(e, "type", "")))
                    if tipo == "sources":
                        fontes.extend(str(x.get("title") or "") for x in (e.metadata or {}).get("sources") or [] if isinstance(x, dict))

                s = uuid.uuid4().hex[:10]
                t = time.time()
                resposta = await asyncio.wait_for(m._partners[pid].runner.process_message(
                    InboundMessage(channel="web", sender_id="web", chat_id=s, content=pergunta, session_key_override=f"teste-{s}"),
                    on_event=ev, options=PartnerTurnOptions(persist=False, allow_commands=False)), 240)
                final = conferir(resposta, fontes)
                _, linha_modelo = separar(resposta)
                _, linha_final = separar(final)
                linhas.append({
                    "parceiro": pid, "pergunta": pergunta, "segundos": round(time.time() - t, 1),
                    "linha_do_modelo": (linha_modelo or "").strip() or None,
                    "linha_final": (linha_final or "").strip() or None,
                    "mudou": final != resposta,
                    "consultados": sorted(set(fontes)),
                    "resposta": resposta,
                })
                print(pid, "|", pergunta[:40], "| modelo:", (linha_modelo or "—").strip()[:80], "| final:", (linha_final or "—").strip()[:80], flush=True)

        await asyncio.gather(*(uma(pid, q) for pid, qs in PERGUNTAS.items() for q in qs))
        saida.write_text(json.dumps(linhas, ensure_ascii=False, indent=1), encoding="utf-8")
        print(saida)
    finally:
        for pid in PERGUNTAS:
            try:
                await m.stop_partner(pid, preserve_auto_start=True)
            except Exception:
                pass
        for pid, f in cfgs.items():
            f.write_bytes(guardados[pid])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default="rodada1")
    a = ap.parse_args()
    destino = RAIZ / "build" / "fonte-testes" / f"{a.saida}.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(rodar(destino))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Tarefa 20: 5 perguntas sobre as regiões ao parceiro do gestor de Maceió, sempre no gpt-4.1-mini (troca o modelo só durante a
rodada e devolve o config.yaml como estava). Precisa da base local reindexada (rodar_perguntas.py atualizar --chaves maceio).

    .venv/bin/python specs/20270102-0013-regioes-das-escolas-de-maceio/scripts/teste_parceiro.py
Resultado em build/gestor-testes/regioes.json.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path
import time
import uuid

import yaml

RAIZ = Path(__file__).resolve().parents[3]
MINI = {"model_id": "llm-model-gpt-4-1-mini", "profile_id": "llm-profile-openai"}
PID = "parceiro-do-gestor-maceio"
PERGUNTAS = [  # (pergunta, o que a resposta precisa ter)
    ("Como está a R5?", "Quinta Região: 22 escolas municipais, 8.362 alunos, Ideb AI 5,61 (14) e AF 4,44 (3); fonte"),
    ("Qual região de Maceió tem o menor Ideb nos anos finais?", "R8 3,40, mas só 1 escola: número frágil; fonte"),
    ("Em que região fica a Escola Municipal Zaneli Caldas?", "Primeira Região (R1), bairro Poço; Ideb AI 6,6"),
    ("O Ideb muda muito de uma região para outra em Maceió?", "sem diferença clara; o que difere é apoio pedagógico e infraestrutura básica"),
    ("Em que região fica o bairro Prado e quantas escolas municipais a região tem?", "Segunda Região (R2), 27 escolas municipais"),
]


async def rodar(saida: Path) -> None:
    from deeptutor.partners.bus.events import InboundMessage
    from deeptutor.services.partners import PartnerTurnOptions, get_partner_manager

    m = get_partner_manager()
    cfg_f = RAIZ / "data" / "partners" / PID / "config.yaml"
    guardado = cfg_f.read_bytes()
    linhas = []
    try:
        cfg = yaml.safe_load(guardado)
        cfg["llm_selection"] = dict(MINI)
        cfg_f.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=True), encoding="utf-8")
        await m.start_partner(PID)

        async def uma(pergunta: str, esperado: str) -> None:
            fontes: list[str] = []

            async def ev(e):
                tipo = str(getattr(getattr(e, "type", ""), "value", getattr(e, "type", "")))
                if tipo == "sources":
                    fontes.extend(str(x.get("title") or "") for x in (e.metadata or {}).get("sources") or [] if isinstance(x, dict))

            s = uuid.uuid4().hex[:10]
            t = time.time()
            resposta = await asyncio.wait_for(m._partners[PID].runner.process_message(
                InboundMessage(channel="web", sender_id="web", chat_id=s, content=pergunta, session_key_override=f"teste-{s}"),
                on_event=ev, options=PartnerTurnOptions(persist=False, allow_commands=False)), 240)
            linhas.append({"pergunta": pergunta, "esperado": esperado, "segundos": round(time.time() - t, 1),
                           "consultados": sorted(set(fontes)), "resposta": resposta})

        await asyncio.gather(*(uma(p, e) for p, e in PERGUNTAS))
    finally:
        try:
            await m.stop_partner(PID, preserve_auto_start=True)
        except Exception:
            pass
        cfg_f.write_bytes(guardado)
    ordem = {p: i for i, (p, _) in enumerate(PERGUNTAS)}
    linhas.sort(key=lambda x: ordem[x["pergunta"]])
    saida.write_text(json.dumps(linhas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(saida)


if __name__ == "__main__":
    destino = RAIZ / "build" / "gestor-testes" / "regioes.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(rodar(destino))

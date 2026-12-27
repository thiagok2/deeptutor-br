#!/usr/bin/env python3
"""Cria no DeepTutor LOCAL as bases e os parceiros de normas (spec 20261226-2234, tarefa 13), direto pelo código do
DeepTutor (mesmo caminho de specs/20261220-1500-parceiros-gestor/rodar_perguntas.py), sem token.

  .venv/bin/python specs/20261226-2234-parceiro-de-normas/scripts/criar_parceiros_normas.py plano
  .venv/bin/python .../criar_parceiros_normas.py bases            # monta build/normas/<base>/ e indexa (deeptutor kb create)
  .venv/bin/python .../criar_parceiros_normas.py parceiros        # cria os parceiros (pula os que existem) e grava a alma
  .venv/bin/python .../criar_parceiros_normas.py modelo --modelo gpt-4.1-mini
  .venv/bin/python .../criar_parceiros_normas.py rodar [--so maceio:1,13] [--saida rodada1]

Base que já existe é refeita só com --refazer (apaga e indexa de novo). Indexar custa chamadas de embedding.
Produção: fora desta tarefa (ok do Thiago antes).
"""
import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

import yaml

AQUI = Path(__file__).resolve().parent
SPEC = AQUI.parent
RAIZ = SPEC.parents[1]
sys.path.insert(0, str(RAIZ))
NORMAS = RAIZ / "conhecimento" / "normas"
BUILD = RAIZ / "build" / "normas"
BUILTIN = ["rag", "kb_files", "read_source", "read_skill", "ask_user"]  # sem internet (R4.1)
DESCRICAO = {
    "normas-maceio": "Normas da educação e da escola na rede municipal de Maceió: faltas, conselho de classe, disciplina, "
                     "família, acesso à escola, bullying, violência, ECA. Para professor, gestor escolar e gestor da rede.",
    "normas-alagoas": "Normas da educação e da escola na rede estadual de Alagoas (sobretudo ensino médio): faltas, conselho "
                      "de classe, disciplina, família, acesso à escola, bullying, violência, ECA. Para professor, gestor "
                      "escolar e gestor da rede.",
}


def manifesto():
    return yaml.safe_load((NORMAS / "bases.yaml").read_text(encoding="utf-8"))


def alma(p):
    t = (RAIZ / p["alma"]).read_text(encoding="utf-8")
    return t[t.index("# Alma"):]


def montar(nome, base):
    destino = BUILD / nome
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    arquivos = sorted((NORMAS / base["pasta"]).glob("*.md")) + [NORMAS / e for e in base.get("extras", [])]
    for a in arquivos:
        shutil.copy(a, destino / a.name)
    return destino, len(arquivos)


def bases(a):
    cli = str(Path(sys.executable).with_name("deeptutor"))
    for nome, base in manifesto()["bases"].items():
        destino, n = montar(nome, base)
        existe = (RAIZ / "data" / "knowledge_bases" / nome).is_dir()
        if existe and not a.refazer:
            print(nome, "já existe: pulada (use --refazer)")
            continue
        if existe:
            subprocess.run([cli, "kb", "delete", nome, "--force"], check=True, cwd=RAIZ, stdout=subprocess.DEVNULL)
        subprocess.run([cli, "kb", "create", nome, "--docs-dir", str(destino)], check=True, cwd=RAIZ, stdout=subprocess.DEVNULL)
        print(nome, f"indexada ({n} arquivos)", flush=True)


async def parceiros(a):
    from deeptutor.api.routers.partners import CreatePartnerRequest, _create_partner
    from deeptutor.services.partners import get_partner_manager
    from deeptutor.services.partners.workspace import write_soul
    m = get_partner_manager()
    for pid, p in manifesto()["parceiros"].items():
        if m.partner_exists(pid):
            write_soul(pid, alma(p))
            print(pid, "já existe: alma regravada")
            continue
        r = await _create_partner(CreatePartnerRequest(
            partner_id=pid, name=p["nome"], description=DESCRICAO[pid], language="pt",
            soul={"source": "custom", "content": alma(p)}, builtin_tools=BUILTIN, enabled_tools=[], mcp_tools=[],
            assets={"knowledge_bases": p["bases"]}, start=False))
        erros = (r.get("provisioning") or {}).get("errors")
        if erros:
            raise SystemExit(f"{pid}: {erros}")
        print(pid, "criado com", ", ".join(p["bases"]))


def modelo(a):
    from deeptutor.services.config.model_catalog import ModelCatalogService
    from deeptutor.services.partners import get_partner_manager
    mid = "llm-model-" + re.sub(r"[^a-z0-9]+", "-", a.modelo.lower()).strip("-")
    ref = {}

    def cadastrar(cat):
        llm = cat["services"]["llm"]
        perfil = next(p for p in llm["profiles"] if p["id"] == llm["active_profile_id"])
        mm = next((x for x in perfil["models"] if x["model"] == a.modelo), None)
        if mm is None:
            mm = {"id": mid, "name": a.modelo, "model": a.modelo}
            perfil["models"].append(mm)
        ref.update(profile_id=perfil["id"], model_id=mm["id"])
    ModelCatalogService.get_instance().update(cadastrar)
    m = get_partner_manager()
    for pid in manifesto()["parceiros"]:
        cfg = m.load_config(pid)
        cfg.llm_selection = dict(ref)
        m.save_config(pid, cfg)
        print(pid, a.modelo, ref)


def perguntas():
    """Blocos A–D valem para os dois; E só Maceió, F só Alagoas. Id: <parceiro>:<n>."""
    texto = (SPEC / "perguntas-teste.md").read_text(encoding="utf-8")
    qs, bloco = [], ""
    for linha in texto.splitlines():
        if linha.startswith("## "):
            bloco = linha[3]
        m = re.match(r"\| (\d+) \| (.+?) \| (.+?) \|$", linha)
        if not m:
            continue
        alvos = {"E": ["maceio"], "F": ["alagoas"]}.get(bloco, ["maceio", "alagoas"])
        for ch in alvos:
            qs.append({"id": f"{ch}:{m.group(1)}", "parceiro": f"normas-{ch}", "pergunta": m.group(2), "esperado": m.group(3)})
    return qs


async def rodar(a):
    from deeptutor.partners.bus.events import InboundMessage
    from deeptutor.services.partners import PartnerTurnOptions, get_partner_manager
    m = get_partner_manager()
    qs = perguntas()
    if a.so:
        pedidos = {f"{b.split(':')[0]}:{n}" for b in a.so.split(";") for n in b.split(":")[1].split(",")}
        qs = [q for q in qs if q["id"] in pedidos]
    pids = {q["parceiro"] for q in qs}
    cfgs = {f: f.read_bytes() for f in [RAIZ / "data" / "partners" / pid / "config.yaml" for pid in pids]}
    for pid in pids:
        await m.start_partner(pid)
    sem = asyncio.Semaphore(a.paralelo)
    saida = RAIZ / "build" / "normas-testes" / f"{a.saida}.json"
    saida.parent.mkdir(parents=True, exist_ok=True)

    async def uma(q):
        async with sem:
            t, ferr = time.time(), []

            async def ev(e):
                tipo = str(getattr(getattr(e, "type", ""), "value", getattr(e, "type", "")))
                md = getattr(e, "metadata", None) or {}
                if tipo == "sources":
                    ferr.append([f"{x.get('kb_name', '')}:{x.get('title', '')}" for x in (md.get("sources") or []) if isinstance(x, dict)])
            s = uuid.uuid4().hex[:10]
            try:
                q["resposta"] = await asyncio.wait_for(m._partners[q["parceiro"]].runner.process_message(
                    InboundMessage(channel="web", sender_id="web", chat_id=s, content=q["pergunta"], session_key_override=f"teste-{s}"),
                    on_event=ev, options=PartnerTurnOptions(persist=False, allow_commands=False)), 240)
            except Exception as e:  # noqa: BLE001
                q["resposta"], q["erro"] = "", f"{type(e).__name__}: {e}"[:300]
            q["trechos"], q["segundos"] = ferr, round(time.time() - t, 1)
            print(q["id"], q["segundos"], q.get("erro") or len(q["resposta"]), flush=True)
    await asyncio.gather(*(uma(q) for q in qs))
    saida.write_text(json.dumps(qs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(saida)
    for pid in pids:
        await m.stop_partner(pid, preserve_auto_start=True)
    for f, b in cfgs.items():  # ligar/desligar regrava o config.yaml
        f.write_bytes(b)


def plano(a):
    man = manifesto()
    for nome, base in man["bases"].items():
        _, n = montar(nome, base)
        print(f"base {nome}: {n} arquivos")
    for pid, p in man["parceiros"].items():
        print(f"parceiro {pid} ({p['nome']}): bases {p['bases']}; alma {p['alma']}; ferramentas {BUILTIN}")
    print(f"{len(perguntas())} perguntas-teste")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["plano", "bases", "parceiros", "modelo", "rodar"])
    ap.add_argument("--refazer", action="store_true")
    ap.add_argument("--modelo", default="gpt-4.1-mini")
    ap.add_argument("--so")
    ap.add_argument("--paralelo", type=int, default=6)
    ap.add_argument("--saida", default="rodada")
    a = ap.parse_args()
    f = {"plano": plano, "bases": bases, "parceiros": parceiros, "modelo": modelo, "rodar": rodar}[a.acao]
    r = f(a)
    if asyncio.iscoroutine(r):
        asyncio.run(r)


if __name__ == "__main__":
    main()

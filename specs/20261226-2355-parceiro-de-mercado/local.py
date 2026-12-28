#!/usr/bin/env python3
"""Parceiro especialista em mercado no DeepTutor LOCAL (sem servidor e sem token), como rodar_perguntas.py do gestor.

Uso (da raiz):
  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/local.py criar              base `mercado` com conhecimento/mercado/ e o parceiro
  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/local.py anexar PB          gera PB-concorrencia.md e indexa só PB.md, PB-contratos.md e PB-concorrencia.md (parcial) e troca a cópia do parceiro
  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/local.py refazer            base inteira de novo (quando um arquivo que já estava mudou)
  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/local.py alma               só grava a alma
  .venv/bin/python specs/20261226-2355-parceiro-de-mercado/local.py perguntar "..." ["..."]  perguntas em conversa nova, no gpt-4.1-mini

Anexar é parcial: só os arquivos novos são indexados. Arquivo que já estava e mudou (PE regenerado, AL v2, README) pede
`refazer`, porque apagar um arquivo da base não tira os trechos dele do índice.
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
import shutil
import subprocess
import sys

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "specs" / "20261220-1500-parceiros-gestor")]
from criar_parceiros import BUILTIN, ENABLED  # noqa: E402

PASTA = RAIZ / "conhecimento" / "mercado"
BASE = "mercado"
PID = "especialista-em-mercado"
NOME = "Especialista em mercado (equipe EduTrilha)"
DESCRICAO = "Uso interno: quem compra o quê, concorrentes, VAAR e ICMS perdidos e onde o EduTrilha cabe."
MODELO_DE = "parceiro-do-gestor-maceio"  # mesmo modelo do parceiro do gestor local
CLI = str(Path(sys.executable).with_name("deeptutor"))
BUILD = RAIZ / "build" / "mercado"


def montar() -> Path:
    """conhecimento/mercado/*.md e trechos/*.md numa pasta só (a base indexa uma pasta, sem subpastas)."""
    if BUILD.exists():
        shutil.rmtree(BUILD)
    BUILD.mkdir(parents=True)
    for f in [*PASTA.glob("*.md"), *(PASTA / "trechos").glob("*.md")]:
        shutil.copy2(f, BUILD / f.name)
    return BUILD


def _kb(*args: str) -> None:
    subprocess.run([CLI, "kb", *args], check=True, cwd=RAIZ, stdout=subprocess.DEVNULL)


def alma_completa() -> str:
    """Alma + panorama fixo de concorrência de cada estado (trechos/<UF>-00-panorama.md), como os números fixos do gestor."""
    pan = [f.read_text(encoding="utf-8").strip() for f in sorted((PASTA / "trechos").glob("*-00-panorama.md"))]
    base = (AQUI / "alma.md").read_text(encoding="utf-8").rstrip()
    if not pan:
        return base + "\n"
    return (base + "\n\n## Panorama da concorrência por estado (fixo; detalhe na base)\n\n"
            "**Pergunta de \"quem domina\", \"quem lidera\", \"maiores\" ou \"ranking\" (de um estado ou de um tipo de solução): a resposta "
            "vem deste panorama, na ordem dele, com os 5 maiores do tipo e o total do segmento; \"presentes em mais redes\" lista os 10 do panorama, todos, numerados de 1 a 10, nunca menos, sem chamar a busca (`rag`): a busca "
            "devolve um resumo de poucos trechos e erra o ranking. Uma ficha é de um fornecedor só e não muda quem lidera.** Para ficha de um fornecedor, contratos ou outro recorte, busco na base. "
            "[D] = concorrente direto do EduTrilha; [A] = distribuidor ou adjacente.\n\n"
            + "\n\n".join(pan) + "\n")


def _alma() -> str:
    return alma_completa()


def _trocar_copia() -> None:
    from deeptutor.services.partners.workspace import ensure_partner_workspace, provision_assets

    copia = ensure_partner_workspace(PID) / "knowledge_bases" / BASE
    if copia.is_dir():
        shutil.rmtree(copia)
    r = provision_assets(PID, knowledge_bases=[BASE])
    if r["errors"]:
        raise SystemExit(f"{PID}: {r['errors']}")


async def criar() -> None:
    from deeptutor.api.routers.partners import CreatePartnerRequest, _create_partner
    from deeptutor.services.partners import get_partner_manager

    m = get_partner_manager()
    if not (RAIZ / "data" / "knowledge_bases" / BASE).is_dir():
        _kb("create", BASE, "--docs-dir", str(montar()))
        print(f"base {BASE} indexada:", len(list(BUILD.glob("*.md"))), "arquivos", flush=True)
    if m.partner_exists(PID):
        print(PID, "já existe: pulado")
        return
    r = await _create_partner(CreatePartnerRequest(
        partner_id=PID, name=NOME, description=DESCRICAO, language="pt", soul={"source": "custom", "content": _alma()},
        builtin_tools=BUILTIN, enabled_tools=ENABLED, mcp_tools=[], assets={"knowledge_bases": [BASE]}, start=False))
    print(PID, r.get("provisioning"))
    ref = m.load_config(MODELO_DE)
    cfg = m.load_config(PID)
    if ref and ref.llm_selection and cfg:
        cfg.llm_selection = dict(ref.llm_selection)
        m.save_config(PID, cfg)
        print(PID, "modelo", cfg.llm_selection)


def anexar(uf: str) -> None:
    """Estado novo: concorrência do estado, depois regional.py (que muda o panorama NE e as fichas dos outros estados com a
    linha "em outros estados"); por isso a base é refeita inteira (spec 20261228-0845, D9)."""
    py_sis2tea = RAIZ.parent / "edutrilha-web" / "sis2tea" / "repos" / "sis2tea-backend" / ".venv" / "bin" / "python"
    subprocess.run([str(py_sis2tea), str(AQUI / "concorrencia.py"), "--uf", uf], check=True)
    novos = [PASTA / f"{uf}.md", PASTA / f"{uf}-contratos.md", PASTA / f"{uf}-concorrencia.md"]
    faltam = [f.name for f in novos if not f.exists()]
    if faltam:
        raise SystemExit(f"Faltam: {', '.join(faltam)} (rode especialista_mercado.py --uf {uf})")
    subprocess.run([sys.executable, str(AQUI / "regional.py")], check=True)
    refazer()
    print(f"{uf} anexado (base refeita com o regional)")


def refazer() -> None:
    if (RAIZ / "data" / "knowledge_bases" / BASE).is_dir():
        _kb("delete", BASE, "--force")
    _kb("create", BASE, "--docs-dir", str(montar()))
    _trocar_copia()
    from deeptutor.services.partners.workspace import write_soul
    write_soul(PID, _alma())
    print(f"base {BASE} refeita e cópia do parceiro trocada")


async def perguntar(perguntas: list[str], modelo: str = "gpt-4.1-mini", mostrar: bool = True) -> list[str]:
    """Cada pergunta em conversa nova, sem gravar histórico; o modelo vale só nesta rodada (config.yaml devolvido)."""
    import json
    import uuid

    from deeptutor.partners.bus.events import InboundMessage
    from deeptutor.services.model_selection import runtime as sel
    from deeptutor.services.partners import PartnerTurnOptions, get_partner_manager

    resolver = sel.resolve_llm_runtime_config

    def com_modelo(*x, **k):
        r = resolver(*x, **k)
        return r.model_copy(update={"model": modelo}) if hasattr(r, "model_copy") else __import__("dataclasses").replace(r, model=modelo)

    sel.resolve_llm_runtime_config = com_modelo
    m = get_partner_manager()
    cfg_arq = RAIZ / "data" / "partners" / PID / "config.yaml"
    guardado = cfg_arq.read_bytes()
    await m.start_partner(PID)
    cat = json.loads((RAIZ / "data" / "user" / "settings" / "model_catalog.json").read_text(encoding="utf-8"))["services"]["llm"]
    m._partners[PID].config.llm_selection = {"profile_id": cat["active_profile_id"], "model_id": cat["active_model_id"]}
    respostas = []
    try:
        for q in perguntas:
            s = uuid.uuid4().hex[:10]
            r = await asyncio.wait_for(m._partners[PID].runner.process_message(
                InboundMessage(channel="web", sender_id="web", chat_id=s, content=q, session_key_override=f"teste-{s}"),
                options=PartnerTurnOptions(persist=False, allow_commands=False)), 240)
            respostas.append(str(r))
            if mostrar:
                print(f"\n### {q}\n{r}\n", flush=True)
    finally:
        await m.stop_partner(PID, preserve_auto_start=True)
        cfg_arq.write_bytes(guardado)
    return respostas


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("acao", choices=["criar", "anexar", "refazer", "alma", "perguntar"])
    ap.add_argument("uf", nargs="*", help="UF (anexar) ou perguntas (perguntar)")
    a = ap.parse_args()
    if a.acao == "criar":
        asyncio.run(criar())
    elif a.acao == "anexar":
        if not a.uf:
            raise SystemExit("anexar <UF>")
        anexar(a.uf[0].upper())
    elif a.acao == "perguntar":
        asyncio.run(perguntar(a.uf))
    elif a.acao == "refazer":
        refazer()
    else:
        from deeptutor.services.partners.workspace import write_soul
        write_soul(PID, _alma())
        print(PID, "alma gravada")
    return 0


if __name__ == "__main__":
    sys.exit(main())

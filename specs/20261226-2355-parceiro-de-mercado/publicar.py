"""Cria ou atualiza a base `mercado` e o parceiro especialista em mercado (spec 20261226-2355). Só o administrador usa:
o parceiro não entra em mapa nenhum e não é concedido a ninguém.

Uso (da raiz):  DEEPTUTOR_TOKEN=... .venv/bin/python specs/20261226-2355-parceiro-de-mercado/publicar.py --url https://... [--executar]
Sem --executar só mostra o plano. A base é refeita quando algum arquivo de conhecimento/mercado/ mudou (nome ou tamanho).
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
import time

import httpx

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ / "specs" / "20261220-1500-parceiros-gestor")]
from criar_parceiros import BUILTIN, ENABLED  # noqa: E402

PASTA = RAIZ / "conhecimento" / "mercado"
BASE = "mercado"
PARCEIRO = {
    "partner_id": "especialista-em-mercado",
    "name": "Especialista em mercado (equipe EduTrilha)",
    "description": "Uso interno: quem compra o quê, concorrentes, VAAR e ICMS perdidos e onde o EduTrilha cabe.",
}
PRAZO = 60 * 40


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--executar", action="store_true")
    a = ap.parse_args()
    token = os.environ.get("DEEPTUTOR_TOKEN", "").strip()
    if not token:
        raise SystemExit("Defina DEEPTUTOR_TOKEN")
    sys.path[:0] = [str(AQUI)]
    from local import alma_completa  # alma + panorama fixo de cada estado
    alma = alma_completa()
    arquivos_md = sorted([*PASTA.glob("*.md"), *(PASTA / "trechos").glob("*.md")])
    local = {f.name: f.stat().st_size for f in arquivos_md}
    if not local:
        raise SystemExit(f"Sem arquivos em {PASTA}")

    c = httpx.Client(base_url=a.url.rstrip("/"), cookies={"dt_token": token}, timeout=300)
    bases = {k["name"] for k in c.get("/api/knowledge-bases").json()}
    parceiros = {p["partner_id"]: p for p in c.get("/api/partners").json()}
    modelo = next((p["llm_selection"] for pid, p in parceiros.items()
                   if pid.startswith("parceiro-do-gestor-") and p.get("llm_selection")), None)
    refazer = True
    if BASE in bases:
        remoto = {f["name"]: f["size"] for f in c.get(f"/api/knowledge-bases/{BASE}/files").json()["files"]
                  if f.get("type") == "file"}
        refazer = remoto != local
    existe = PARCEIRO["partner_id"] in parceiros

    print(f"Arquivos: {', '.join(local)}")
    print(f"Base {BASE}: {'(re)indexar' if refazer else 'igual, fica'}")
    print(f"Parceiro {PARCEIRO['partner_id']}: {'alma trocada' if existe else 'criar'}; modelo {modelo}")
    if not a.executar:
        print("\nNada foi enviado.")
        return 0

    if refazer:
        if BASE in bases:
            c.delete(f"/api/knowledge-bases/{BASE}").raise_for_status()
        partes = [("files", (f.name, f.read_bytes(), "text/markdown")) for f in arquivos_md]
        # O servidor recusa (400) mais de 1.000 arquivos num envio (limite do Starlette): lotes de 800, o 1º cria a base.
        LOTE = 800
        for i in range(0, len(partes), LOTE):
            lote = partes[i:i + LOTE]
            if i == 0:
                c.post("/api/knowledge-bases", data={"name": BASE}, files=lote).raise_for_status()
            else:
                time.sleep(5)
                c.post(f"/api/knowledge-bases/{BASE}/upload", files=lote).raise_for_status()
            limite = time.time() + PRAZO
            time.sleep(10)
            while True:
                prog = c.get(f"/api/knowledge-bases/{BASE}/progress").json()
                estagio = str(prog.get("stage") or prog.get("status") or "")
                if estagio == "completed":
                    break
                if estagio == "error" or time.time() > limite:
                    raise SystemExit(f"{BASE}: indexação {estagio or 'sem fim'}: {str(prog.get('message') or '')[:200]}")
                time.sleep(10)
            print(f"base {BASE}: lote {i // LOTE + 1}, {i + len(lote)} de {len(partes)} arquivos indexados", flush=True)

    pid = PARCEIRO["partner_id"]
    if existe:
        if refazer:  # o parceiro guarda cópia da base: tirar e pôr de novo
            for b in [k["name"] for k in c.get(f"/api/partners/{pid}/assets").json().get("knowledge_bases", [])]:
                c.delete(f"/api/partners/{pid}/assets/knowledge_base/{b}").raise_for_status()
            r = c.post(f"/api/partners/{pid}/assets", json={"knowledge_bases": [BASE]})
            r.raise_for_status()
            if r.json().get("errors"):
                raise SystemExit(f"{pid}: {r.json()['errors']}")
        c.put(f"/api/partners/{pid}/soul", json={"content": alma}).raise_for_status()
        print(f"{pid}: alma trocada" + (" e base" if refazer else ""))
    else:
        corpo = {**PARCEIRO, "language": "pt", "soul": {"source": "custom", "content": alma}, "builtin_tools": BUILTIN,
                 "enabled_tools": ENABLED, "mcp_tools": [], "assets": {"knowledge_bases": [BASE]}, "start": True}
        if modelo:
            corpo["llm_selection"] = modelo
        r = c.post("/api/partners", json=corpo)
        r.raise_for_status()
        erros = (r.json().get("provisioning") or {}).get("errors") or []
        if erros:
            raise SystemExit(f"{pid}: {erros}")
        print(f"{pid}: criado com a base {BASE}")
    print("Pronto. Não conceder o parceiro a ninguém (uso só do administrador).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

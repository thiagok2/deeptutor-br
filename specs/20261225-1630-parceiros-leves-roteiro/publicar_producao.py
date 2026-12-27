#!/usr/bin/env python3
"""Leva bases e almas dos parceiros (gestor e professor) a um DeepTutor remoto, pelas rotas da tela.

Uso (da raiz):  DEEPTUTOR_TOKEN=... .venv/bin/python specs/20261225-1630-parceiros-leves-roteiro/publicar_producao.py --url https://... [--executar]
Sem --executar só mostra o plano. Com --executar:
  1. base com arquivos diferentes dos locais (nome e tamanho): apaga e cria de novo (reindexa); igual: fica;
  2. parceiro do gestor que existe: troca a cópia das bases (tira todas, põe as do manifesto) e a alma; o modelo não muda;
     parceiro que não existe: cria com a alma, as bases e o mesmo modelo dos outros parceiros do gestor no servidor;
  3. parceiros do professor: alma de especialistas/almas/geradas (do "# Alma" ao fim) e cópia das bases trocada se a base mudou;
  4. bases do gestor que saíram do manifesto: apagadas depois que nenhum parceiro as usa.
O token vem só da variável DEEPTUTOR_TOKEN; nunca é gravado. Indexar custa chamadas de embedding.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parents[2]
GESTOR = RAIZ / "specs" / "20261220-1500-parceiros-gestor"
sys.path[:0] = [str(GESTOR)]
from criar_parceiros import BUILTIN, ENABLED, _plano, _publicar, compartilhadas  # noqa: E402
from numeros_da_rede import alma_completa  # noqa: E402

ESP = RAIZ / "especialistas"
# parceiro do professor no servidor → (alma gerada, bases)
PROFESSOR = {
    "parceiro-de-matem-tica-9-ano": ("matematica-9ano", ["comum", "matematica-9ano"]),
    "parceiro-de-lingua-portuguesa-9-ano": ("lingua-portuguesa-9ano", ["comum", "lingua-portuguesa-9ano"]),
}
PRAZO = 60 * 40


def alma_do_professor(ident: str) -> str:
    t = (ESP / "almas" / "geradas" / f"{ident}.md").read_text(encoding="utf-8")
    i = t.index("\n# Alma\n")
    return t[i + 1:]


def arquivos(pasta: Path) -> dict[str, int]:
    return {a.name: a.stat().st_size for a in sorted(pasta.glob("*.md"))}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--executar", action="store_true")
    a = ap.parse_args()
    token = os.environ.get("DEEPTUTOR_TOKEN", "").strip()
    if not token:
        raise SystemExit("Defina DEEPTUTOR_TOKEN")
    plano = _plano()
    saida = RAIZ / "build" / "gestor"
    _publicar(saida)

    # base → pasta local
    pastas: dict[str, Path] = {}
    for ch, p in plano.items():
        for b in [ch, *compartilhadas(p)]:
            pastas[f"gestor-{b}"] = saida / b
    for _, (_, bases) in PROFESSOR.items():
        for b in bases:
            pastas[b] = ESP / "base" / b

    c = httpx.Client(base_url=a.url.rstrip("/"), cookies={"dt_token": token}, timeout=300)
    no_servidor = {k["name"] for k in c.get("/api/knowledge-bases").json()}
    parceiros = {p["partner_id"]: p for p in c.get("/api/partners").json()}
    modelo_gestor = next((p["llm_selection"] for pid, p in parceiros.items() if pid.startswith("parceiro-do-gestor-") and p.get("llm_selection")), None)

    refazer = []
    for nome, pasta in sorted(pastas.items()):
        local = arquivos(pasta)
        if nome in no_servidor:
            remoto = {f["name"]: f["size"] for f in c.get(f"/api/knowledge-bases/{nome}/files").json()["files"] if f.get("type") == "file"}
            if remoto == local:
                continue
        refazer.append(nome)
    obsoletas = sorted(b for b in no_servidor if b.startswith("gestor-") and b not in pastas)
    novos = [p["id"] for p in plano.values() if p["id"] not in parceiros]

    print(f"Bases a (re)indexar ({len(refazer)}): {', '.join(refazer)}")
    print(f"Bases do gestor que saem: {', '.join(obsoletas) or 'nenhuma'}")
    print(f"Parceiros novos ({len(novos)}), com o modelo {modelo_gestor}: {', '.join(novos)}")
    print(f"Parceiros com alma e cópia das bases trocadas: {len(plano) - len(novos)} do gestor e {len(PROFESSOR)} do professor")
    if not a.executar:
        print("\nNada foi enviado.")
        return 0

    for nome in refazer:
        if nome in no_servidor:
            c.delete(f"/api/knowledge-bases/{nome}").raise_for_status()
        pasta = pastas[nome]
        partes = [("files", (f.name, f.read_bytes(), "text/markdown")) for f in sorted(pasta.glob("*.md"))]
        c.post("/api/knowledge-bases", data={"name": nome}, files=partes).raise_for_status()
        limite = time.time() + PRAZO
        while True:
            prog = c.get(f"/api/knowledge-bases/{nome}/progress").json()
            estagio = str(prog.get("stage") or prog.get("status") or "")
            if estagio == "completed":
                break
            if estagio == "error" or time.time() > limite:
                raise SystemExit(f"{nome}: indexação {estagio or 'sem fim'}: {str(prog.get('message') or '')[:200]}")
            time.sleep(10)
        print(f"base {nome}: {len(partes)} arquivos indexados", flush=True)

    def trocar_bases(pid: str, bases: list[str]) -> None:
        atuais = [k["name"] for k in c.get(f"/api/partners/{pid}/assets").json().get("knowledge_bases", [])]
        for b in atuais:
            c.delete(f"/api/partners/{pid}/assets/knowledge_base/{b}").raise_for_status()
        r = c.post(f"/api/partners/{pid}/assets", json={"knowledge_bases": bases})
        r.raise_for_status()
        if r.json().get("errors"):
            raise SystemExit(f"{pid}: {r.json()['errors']}")

    for ch, p in plano.items():
        bases = [f"gestor-{b}" for b in [ch, *compartilhadas(p)]]
        alma = alma_completa(ch)
        if p["id"] in parceiros:
            trocar_bases(p["id"], bases)
            c.put(f"/api/partners/{p['id']}/soul", json={"content": alma}).raise_for_status()
            print(f"{p['id']}: bases {', '.join(bases)} e alma trocadas", flush=True)
        else:
            corpo = {"partner_id": p["id"], "name": p["nome"], "description": p["descricao"], "language": "pt",
                     "soul": {"source": "custom", "content": alma}, "builtin_tools": BUILTIN, "enabled_tools": ENABLED,
                     "mcp_tools": [], "assets": {"knowledge_bases": bases}, "start": True}
            if modelo_gestor:
                corpo["llm_selection"] = modelo_gestor
            r = c.post("/api/partners", json=corpo)
            r.raise_for_status()
            erros = (r.json().get("provisioning") or {}).get("errors") or []
            if erros:
                raise SystemExit(f"{p['id']}: {erros}")
            print(f"{p['id']}: criado com {', '.join(bases)}", flush=True)

    for pid, (ident, bases) in PROFESSOR.items():
        if pid not in parceiros:
            print(f"{pid}: não existe no servidor, pulado")
            continue
        if any(b in refazer for b in bases):
            trocar_bases(pid, bases)
        c.put(f"/api/partners/{pid}/soul", json={"content": alma_do_professor(ident)}).raise_for_status()
        print(f"{pid}: alma trocada" + (" e bases" if any(b in refazer for b in bases) else ""), flush=True)

    for b in obsoletas:
        c.delete(f"/api/knowledge-bases/{b}").raise_for_status()
        print(f"base {b} apagada")
    print("Pronto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Leva a um DeepTutor remoto as bases e os parceiros do 1º ao 8º ano (spec 20261227-1700, tarefa 32), pelas rotas da tela.

  DEEPTUTOR_TOKEN=... .venv/bin/python specs/20261227-1700-especialistas-por-ano/scripts/publicar_producao.py \
      --url https://tutor.edutrilha.com.br [--executar]

Sem --executar só mostra o plano. Com --executar:
  1. base que não existe no servidor: cria com os .md de especialistas/base/<pasta> e espera indexar; base que existe
     com os mesmos arquivos (nome e tamanho) fica; diferente: para e avisa (não apaga nada);
  2. parceiro do mapa que não existe: cria com a alma gerada, as bases [<pasta>, comum], o modelo do parceiro de
     Matemática do 9º no servidor e as ferramentas do parceiro do 9º do mesmo componente (sem `banco_questoes` e
     `question_bank` no 1º e no 2º ano); parceiro que existe: pulado.
Inclui o de LP do 9º com o id do mapa (`parceiro-de-l-ngua-portuguesa-9-ano`), que faltava em produção: lá ele foi
criado como `parceiro-de-lingua-portuguesa-9-ano`, que fica como está. A base `comum` não é tocada. Nada é apagado.
O token vem só de DEEPTUTOR_TOKEN e nunca é gravado. Indexar custa chamadas de embedding (bases pequenas).
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
from criar_parceiros_por_ano import BASE, PARCEIROS, alma, conferir_mapa  # noqa: E402

PRAZO = 60 * 20
LP9 = ("parceiro-de-l-ngua-portuguesa-9-ano", "lingua-portuguesa-9ano", False)
REF = {"MT": "parceiro-de-matem-tica-9-ano", "LP": "parceiro-de-lingua-portuguesa-9-ano"}


def arquivos(pasta: Path) -> dict[str, int]:
    return {a.name: a.stat().st_size for a in sorted(pasta.glob("*.md"))}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--executar", action="store_true")
    a = ap.parse_args()
    token = os.environ.get("DEEPTUTOR_TOKEN", "").strip() or sys.exit("Defina DEEPTUTOR_TOKEN")
    conferir_mapa()
    todos = [*PARCEIROS, LP9]

    c = httpx.Client(base_url=a.url.rstrip("/"), cookies={"dt_token": token}, timeout=300)
    no_servidor = {k["name"] for k in c.get("/api/knowledge-bases").raise_for_status().json()}
    parceiros = {p["partner_id"]: p for p in c.get("/api/partners").raise_for_status().json()}
    if "comum" not in no_servidor or any(r not in parceiros for r in REF.values()):
        raise SystemExit("faltam no servidor a base comum ou os parceiros do 9º usados como referência")
    modelo = parceiros[REF["MT"]]["llm_selection"]
    ferramentas = {k: parceiros[pid]["builtin_tools"] for k, pid in REF.items()}

    criar_bases, iguais, diferentes = [], [], []
    for pasta in dict.fromkeys(p for _, p, _ in todos):
        if pasta not in no_servidor:
            criar_bases.append(pasta)
            continue
        remoto = {f["name"]: f["size"] for f in c.get(f"/api/knowledge-bases/{pasta}/files").json()["files"]
                  if f.get("type") == "file"}
        (iguais if remoto == arquivos(BASE / pasta) else diferentes).append(pasta)
    novos = [p for p in todos if p[0] not in parceiros]

    print(f"Bases a criar ({len(criar_bases)}): {', '.join(criar_bases) or 'nenhuma'}")
    print(f"Bases que já estão iguais: {', '.join(iguais) or 'nenhuma'}")
    if diferentes:
        print(f"ATENÇÃO, bases no servidor com arquivos diferentes (não mexo): {', '.join(diferentes)}")
    print(f"Parceiros a criar ({len(novos)}), modelo {modelo}:")
    for pid, pasta, conteudo in novos:
        comp = "LP" if "portuguesa" in pid else "MT"
        n = len([f for f in ferramentas[comp] if not (conteudo and f in ("banco_questoes", "question_bank"))])
        print(f"   {pid}: bases {pasta} + comum; {n} ferramentas ({comp} do 9º"
              f"{', sem banco de questões' if conteudo else ''}); nome {alma(pasta)[0]!r}")
    print(f"Parceiros que já existem (pulados): {len(todos) - len(novos)}")
    if not a.executar:
        print("\nNada foi enviado.")
        return 0
    if diferentes:
        raise SystemExit("Pare: há bases diferentes no servidor.")

    for pasta in criar_bases:
        partes = [("files", (f.name, f.read_bytes(), "text/markdown")) for f in sorted((BASE / pasta).glob("*.md"))]
        c.post("/api/knowledge-bases", data={"name": pasta}, files=partes).raise_for_status()
        limite = time.time() + PRAZO
        while True:
            prog = c.get(f"/api/knowledge-bases/{pasta}/progress").json()
            estagio = str(prog.get("stage") or prog.get("status") or "")
            if estagio == "completed":
                break
            if estagio == "error" or time.time() > limite:
                raise SystemExit(f"{pasta}: indexação {estagio or 'sem fim'}: {str(prog.get('message') or '')[:200]}")
            time.sleep(5)
        print(f"base {pasta}: {len(partes)} arquivos indexados", flush=True)

    for pid, pasta, conteudo in novos:
        nome, descricao, texto = alma(pasta)
        comp = "LP" if "portuguesa" in pid else "MT"
        corpo = {"partner_id": pid, "name": nome, "description": descricao, "language": "pt",
                 "soul": {"source": "custom", "content": texto},
                 "builtin_tools": [f for f in ferramentas[comp]
                                   if not (conteudo and f in ("banco_questoes", "question_bank"))],
                 "enabled_tools": [], "mcp_tools": [], "assets": {"knowledge_bases": [pasta, "comum"]}, "start": True}
        if modelo:
            corpo["llm_selection"] = modelo
        r = c.post("/api/partners", json=corpo)
        if r.status_code >= 300:
            raise SystemExit(f"{pid}: {r.status_code} {r.text[:400]}")
        erros = (r.json().get("provisioning") or {}).get("errors") or []
        if erros:
            raise SystemExit(f"{pid}: {erros}")
        print(f"{pid}: criado", flush=True)
    print("Pronto.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

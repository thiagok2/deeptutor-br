#!/usr/bin/env python3
"""Compara e publica a alma de parceiros especialistas num DeepTutor remoto (só a alma: sem bases, modelo ou ferramentas).

  DEEPTUTOR_TOKEN=... .venv/bin/python specs/20261227-1700-especialistas-por-ano/scripts/publicar_almas.py \
      --url https://tutor.edutrilha.com.br [--so 9-ano] [--executar]

Sem --executar só compara: mostra, por parceiro, as linhas que entram e saem. Com --executar grava e confere que a alma
do servidor ficou igual à gerada (`especialistas/almas/geradas/<pasta>.md`, do bloco "# Alma" em diante). Antes de
gravar, salva a alma antiga em build/almas-antes/<host>/<parceiro>.md. O token vem só de DEEPTUTOR_TOKEN (cookie
dt_token do admin no servidor) e nunca é gravado.
"""
from __future__ import annotations

import argparse
import difflib
import os
from pathlib import Path
from urllib.parse import urlparse

import httpx

RAIZ = Path(__file__).resolve().parents[3]
ALMAS = RAIZ / "especialistas" / "almas" / "geradas"
PARCEIROS = {
    "parceiro-de-matem-tica-9-ano": "matematica-9ano",
    "parceiro-de-l-ngua-portuguesa-9-ano": "lingua-portuguesa-9ano",
    # Em produção o de LP do 9º foi criado com outro id (sem o "-l-ngua-" que a tela gera).
    "parceiro-de-lingua-portuguesa-9-ano": "lingua-portuguesa-9ano",
    # spec 20261228-2203 (D6): os parceiros leves, com a linha do caderno pronto.
    **{f"parceiro-de-matem-tica-{n}-ano": f"mt-{n}ano" for n in (3, 4, 6, 7, 8)},
    **{f"parceiro-de-l-ngua-portuguesa-{n}-ano": f"lp-{n}ano" for n in (3, 4, 6, 7, 8)},
}


def gerada(pasta: str) -> str:
    t = (ALMAS / f"{pasta}.md").read_text(encoding="utf-8")
    return t[t.index("\n# Alma\n") + 1:]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--so", default="")
    ap.add_argument("--executar", action="store_true")
    a = ap.parse_args()
    token = os.environ.get("DEEPTUTOR_TOKEN", "").strip() or os.environ.get("TUTOR_TOKEN", "").strip()
    if not token:
        raise SystemExit("Defina DEEPTUTOR_TOKEN")
    host = urlparse(a.url).hostname or "servidor"
    c = httpx.Client(base_url=a.url.rstrip("/"), cookies={"dt_token": token},
                     headers={"Authorization": f"Bearer {token}"}, timeout=60)
    for pid, pasta in PARCEIROS.items():
        if a.so and a.so not in pid:
            continue
        r = c.get(f"/api/partners/{pid}/soul")
        if r.status_code == 404:
            continue
        r.raise_for_status()
        atual, nova = str(r.json().get("content") or ""), gerada(pasta)
        if atual.strip() == nova.strip():
            print(f"{pid}: já igual à gerada")
            continue
        d = [l for l in difflib.unified_diff(atual.splitlines(), nova.splitlines(), lineterm="", n=0)
             if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        sai = [l for l in d if l.startswith("-")]
        print(f"{pid}: {len(d) - len(sai)} linhas entram, {len(sai)} saem")
        for l in sai:
            print("   sai:", l[1:160])
        for l in [l for l in d if l.startswith("+") and l[1:].strip()][:6]:
            print("   entra:", l[1:160])
        if not a.executar:
            continue
        copia = RAIZ / "build" / "almas-antes" / host / f"{pid}.md"
        copia.parent.mkdir(parents=True, exist_ok=True)
        copia.write_text(atual, encoding="utf-8")
        c.put(f"/api/partners/{pid}/soul", json={"content": nova}).raise_for_status()
        depois = str(c.get(f"/api/partners/{pid}/soul").raise_for_status().json().get("content") or "")
        print(f"   publicada; igual à gerada: {depois.strip() == nova.strip()}; antiga em {copia.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

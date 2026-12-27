#!/usr/bin/env python3
"""Publica só a alma de um parceiro do gestor num DeepTutor remoto (sem mexer em bases nem modelo).

Uso (da raiz):  DEEPTUTOR_TOKEN=... .venv/bin/python specs/20261220-1500-parceiros-gestor/publicar_alma.py maceio --url https://tutor.edutrilha.com.br [--executar]
Sem --executar só compara a alma do servidor com a gerada (almas/<chave>.md + números da rede).
O token vem só da variável DEEPTUTOR_TOKEN; nunca é gravado.
"""

from __future__ import annotations

import argparse
import difflib
import os
import sys
from pathlib import Path

import httpx

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from numeros_da_rede import alma_completa  # noqa: E402

PARCEIRO = {"maceio": "parceiro-do-gestor-maceio"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("chave", choices=sorted(PARCEIRO))
    ap.add_argument("--url", required=True)
    ap.add_argument("--executar", action="store_true")
    a = ap.parse_args()
    token = os.environ.get("DEEPTUTOR_TOKEN", "").strip()
    if not token:
        raise SystemExit("Defina DEEPTUTOR_TOKEN")
    pid = PARCEIRO[a.chave]
    alma = alma_completa(a.chave)
    c = httpx.Client(base_url=a.url.rstrip("/"), cookies={"dt_token": token}, timeout=60)
    r = c.get(f"/api/partners/{pid}/soul")
    r.raise_for_status()
    atual = str(r.json().get("content") or "")
    if atual.strip() == alma.strip():
        print(f"{pid}: a alma no servidor já é a nova.")
        return 0
    mudou = [l for l in difflib.unified_diff(atual.splitlines(), alma.splitlines(), lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    print(f"{pid}: {len(mudou)} linhas mudam")
    for l in mudou[:12]:
        print("  " + l[:160])
    if not a.executar:
        print("Só o plano. Rode com --executar para publicar.")
        return 0
    c.put(f"/api/partners/{pid}/soul", json={"content": alma}).raise_for_status()
    confere = str(c.get(f"/api/partners/{pid}/soul").json().get("content") or "")
    print("publicada e conferida" if confere.strip() == alma.strip() else "ATENÇÃO: publicada, mas a leitura veio diferente")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

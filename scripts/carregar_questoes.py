"""Carrega um lote escrito e avaliado na sessão (spec 20261227-1700, D8). Sem IA: lê variantes, resolução e juiz.

    .venv/bin/python scripts/carregar_questoes.py especialistas/questoes/5ano/lote-01 [--so-conferir]
Grava só as aprovadas em tutor.questoes (banco do .env). Com --so-conferir, mostra o relatório e não grava.
"""

import argparse
from pathlib import Path

from deeptutor.edutrilha.banco_questoes import sessao

ap = argparse.ArgumentParser()
ap.add_argument("pasta")
ap.add_argument("--so-conferir", action="store_true")
a = ap.parse_args()
print(sessao.carregar(Path(a.pasta), gravar=not a.so_conferir).texto())

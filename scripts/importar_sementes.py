"""Importa as sementes de trilhas.itens (MT e LP, ATIVO e RASCUNHO) para tutor.questoes. Idempotente.

    .venv/bin/python scripts/importar_sementes.py [--ano "9º ano"]
Variáveis: EDUTRILHA_DB_* (papel tutor_app).
"""

import argparse

from deeptutor.edutrilha.banco_questoes import importador

ap = argparse.ArgumentParser()
ap.add_argument("--ano", default="9º ano")
print(importador.importar(ap.parse_args().ano))

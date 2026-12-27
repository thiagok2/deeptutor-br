"""Gera o lote cego (sem gabarito nem nota) para o subagente resolvedor (spec 20261227-1700, D8). Sem IA.

    .venv/bin/python scripts/lote_cego.py especialistas/questoes/5ano/lote-01
"""

import sys
from pathlib import Path

from deeptutor.edutrilha.banco_questoes import sessao

pasta = Path(sys.argv[1])
print(f"cego.json com {sessao.gerar_cego(pasta)} questões em {pasta}")

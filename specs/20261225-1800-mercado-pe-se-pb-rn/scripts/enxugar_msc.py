"""Enxuga o cache da MSC das 4 UFs (PE 26, PB 25, RN 24, SE 28): mesmo filtro de siconfi_msc.enxugar_pagina. AL fica inteiro."""
import json, sys
from pathlib import Path
sys.path.insert(0, "/Users/thiagooliveira/desenv/workspace/deeptutor-br/edutrilha-web/sis2tea/repos/sis2tea-backend/scripts/observatorio/contexto")
from siconfi_msc import enxugar_pagina
pasta = Path("/Users/thiagooliveira/desenv/workspace/deeptutor-br/fontes/siconfi_msc")
pular = set(sys.argv[1:])  # arquivos do município que a carga está lendo agora
antes = depois = n = 0
for f in pasta.glob("*.json"):
    cod = f.name.split("_")[0]
    if cod[:2] not in ("24", "25", "26", "28") or f.name in pular:
        continue
    try:
        d = json.loads(f.read_text())
    except ValueError:
        continue  # sendo gravado agora
    if d.get("enxuta"):
        continue
    antes += f.stat().st_size
    f.write_text(json.dumps(enxugar_pagina(d)))
    depois += f.stat().st_size; n += 1
print(f"{n} páginas: {antes/1e6:.0f} MB → {depois/1e6:.0f} MB")

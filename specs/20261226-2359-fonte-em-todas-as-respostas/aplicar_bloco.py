#!/usr/bin/env python3
"""Põe (ou troca) o bloco da fonte nas almas (spec 20261226-2359-fonte-em-todas-as-respostas, D1).

Uso (da raiz do repositório):
    .venv/bin/python specs/20261226-2359-fonte-em-todas-as-respostas/aplicar_bloco.py             # só mostra
    .venv/bin/python specs/20261226-2359-fonte-em-todas-as-respostas/aplicar_bloco.py --executar  # grava

Almas: as dos parceiros locais com base de conhecimento (data/partners/<id>/.../SOUL.md) e os modelos das specs.
Lugar: logo depois da seção "## Primeiro: o pedido é sobre ..."; sem ela, antes da primeira seção "## "; sem seção, no fim.
Se o bloco já existe (entre os marcadores), é trocado no lugar. Rodar de novo não duplica.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
BLOCO = (AQUI / "bloco-da-fonte.md").read_text(encoding="utf-8").strip()
INICIO, FIM = "<!-- bloco:fonte", "<!-- /bloco:fonte -->"

MODELOS = [
    *sorted((RAIZ / "specs" / "20261220-1500-parceiros-gestor" / "almas").glob("*.md")),
    *sorted((RAIZ / "specs" / "20261226-2234-parceiro-de-normas" / "almas").glob("*.md")),
    RAIZ / "especialistas" / "almas" / "_modelo.md",
    *sorted((RAIZ / "especialistas" / "almas" / "geradas").glob("*.md")),
]


def almas_dos_parceiros() -> list[Path]:
    """Almas dos parceiros locais que têm base de conhecimento."""
    achadas = []
    for parceiro in sorted((RAIZ / "data" / "partners").iterdir()):
        if parceiro.name.startswith("_") or not parceiro.is_dir():
            continue
        bases = parceiro / "workspace" / "knowledge_bases"
        tem_base = bases.is_dir() and any(p.is_dir() for p in bases.iterdir())
        alma = parceiro / "workspace" / "user" / "workspace" / "SOUL.md"
        if tem_base and alma.exists():
            achadas.append(alma)
    return achadas


def aplicar(texto: str) -> str:
    if INICIO in texto and FIM in texto:
        a = texto.index(INICIO)
        b = texto.index(FIM) + len(FIM)
        return texto[:a] + BLOCO + texto[b:]
    linhas = texto.split("\n")
    alvo = None
    primeiro = next((i for i, l in enumerate(linhas) if re.match(r"^## Primeiro: o pedido é sobre", l)), None)
    if primeiro is not None:
        alvo = next((i for i in range(primeiro + 1, len(linhas)) if linhas[i].startswith("## ")), None)
    else:
        alvo = next((i for i, l in enumerate(linhas) if l.startswith("## ")), None)
    if alvo is None:
        return texto.rstrip("\n") + "\n\n" + BLOCO + "\n"
    return "\n".join(linhas[:alvo]).rstrip("\n") + "\n\n" + BLOCO + "\n\n" + "\n".join(linhas[alvo:])


def main(argv: list[str]) -> int:
    executar = "--executar" in argv
    mudou = 0
    for alma in [*almas_dos_parceiros(), *[m for m in MODELOS if m.exists()]]:
        antes = alma.read_text(encoding="utf-8")
        depois = aplicar(antes)
        if depois == antes:
            continue
        mudou += 1
        print(("gravado  " if executar else "mudaria  ") + str(alma.relative_to(RAIZ)))
        if executar:
            alma.write_text(depois, encoding="utf-8")
    print(f"\n{mudou} alma(s) {'gravada(s)' if executar else 'mudariam (rode com --executar)'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

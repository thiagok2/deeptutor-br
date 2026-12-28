"""Gera o JSON das quinzenas a partir do texto da base (spec 20261227-1700, D6). Sem IA.

    python scripts/montar_quinzenas.py            # todas as bases com ``*-quinzenas.md``
    python scripts/montar_quinzenas.py mt-4ano    # uma pasta
    python scripts/montar_quinzenas.py --conferir # só confere que texto e JSON estão iguais (sai 1 se não)

Lê ``especialistas/base/<pasta>/<PREFIXO>-0N-quinzenas.md`` e escreve ``deeptutor/edutrilha/quinzena/dados/<pasta>.json``.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from deeptutor.edutrilha.quinzena import modelo  # noqa: E402

BASE = RAIZ / "especialistas" / "base"


def fontes(pastas: list[str] | None = None) -> list[tuple[str, Path]]:
    """(pasta, arquivo do texto) de cada base de ano leve ou de conteúdo que tem quinzenas."""
    achados = []
    for arquivo in sorted(BASE.glob("*/*-quinzenas.md")):
        pasta = arquivo.parent.name
        if pastas and pasta not in pastas:
            continue
        achados.append((pasta, arquivo))
    return achados


def montar(arquivo: Path) -> dict:
    return {"versao": 1, "fonte": str(arquivo.relative_to(RAIZ)), "quinzenas": modelo.ler_texto(arquivo.read_text(encoding="utf-8"))}


def main(argv: list[str]) -> int:
    conferir = "--conferir" in argv
    pastas = [a for a in argv if not a.startswith("--")] or None
    lista = fontes(pastas)
    if not lista:
        print("Nenhuma base com quinzenas.")
        return 0
    diferentes = []
    for pasta, arquivo in lista:
        novo = montar(arquivo)
        destino = modelo.DADOS / f"{pasta}.json"
        if conferir:
            atual = json.loads(destino.read_text(encoding="utf-8")) if destino.is_file() else None
            if atual != novo:
                diferentes.append(pasta)
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(json.dumps(novo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"{pasta}: {len(novo['quinzenas'])} quinzenas -> {destino.relative_to(RAIZ)}")
    if diferentes:
        print("Texto e JSON diferentes em: " + ", ".join(diferentes) + ". Rode sem --conferir.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

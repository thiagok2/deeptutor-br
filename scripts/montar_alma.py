"""Monta o texto da alma de cada parceiro a partir do modelo e dos parâmetros.

Uso: python scripts/montar_alma.py
Lê  especialistas/almas/_modelo.md e especialistas/almas/parametros.json
Grava especialistas/almas/geradas/<id>.md (só arquivos; não publica nada na plataforma).
"""
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / "especialistas" / "almas"


def main() -> None:
    modelo = (RAIZ / "_modelo.md").read_text(encoding="utf-8")
    params = json.loads((RAIZ / "parametros.json").read_text(encoding="utf-8"))
    (RAIZ / "geradas").mkdir(exist_ok=True)
    for pid, vals in params.items():
        if pid.startswith("_"):
            continue
        texto = modelo
        for chave, valor in vals.items():
            texto = texto.replace("{{" + chave + "}}", valor)
        sobra = re.findall(r"\{\{[A-Z_]+\}\}", texto)
        if sobra:
            raise SystemExit(f"{pid}: faltam parâmetros {sorted(set(sobra))}")
        (RAIZ / "geradas" / f"{pid}.md").write_text(texto, encoding="utf-8")
        print("ok", pid)


if __name__ == "__main__":
    main()

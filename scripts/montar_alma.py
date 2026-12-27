"""Monta o texto da alma de cada parceiro a partir do modelo e dos parâmetros.

Uso: python scripts/montar_alma.py [id ...]   (sem ids: todas)
Lê  especialistas/almas/<modelo> (campo "modelo" da entrada; padrão _modelo.md) e especialistas/almas/parametros.json
Grava especialistas/almas/geradas/<id>.md (só arquivos; não publica nada na plataforma).
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent / "especialistas" / "almas"


def main(ids: list[str]) -> None:
    params = json.loads((RAIZ / "parametros.json").read_text(encoding="utf-8"))
    (RAIZ / "geradas").mkdir(exist_ok=True)
    for pid, vals in params.items():
        if pid.startswith("_") or (ids and pid not in ids):
            continue
        # spec 20261227-1700 (D4): parceiro leve e de conteúdo usam outro modelo
        texto = (RAIZ / vals.get("modelo", "_modelo.md")).read_text(encoding="utf-8")
        for chave, valor in vals.items():
            if chave in ("modelo", "preliminar"):
                continue
            texto = texto.replace("{{" + chave + "}}", valor)
        if vals.get("preliminar"):  # spec 20261227-1700 (resposta 3): ainda sem a validação do especialista pedagógico
            titulo, _, resto = texto.partition("\n")
            texto = f"{titulo}\n\n> Versão preliminar, ainda não validada pelo especialista pedagógico.\n{resto}"
        sobra = re.findall(r"\{\{[A-Z_]+\}\}", texto)
        if sobra:
            raise SystemExit(f"{pid}: faltam parâmetros {sorted(set(sobra))}")
        (RAIZ / "geradas" / f"{pid}.md").write_text(texto, encoding="utf-8")
        print("ok", pid)


if __name__ == "__main__":
    main(sys.argv[1:])

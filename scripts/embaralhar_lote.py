"""Espalha o gabarito de um lote em que a resposta certa ficou quase sempre em A.

Uso: python scripts/embaralhar_lote.py <pasta-do-lote> [--conferir]

Para cada questão com gabarito A, troca a alternativa A com a de uma letra-alvo
(sorteada de forma fixa pela chave, sem padrão na ordem do arquivo) e troca as letras citadas na nota pedagógica: "(A)" e as
letras soltas B, C e D. Nessas notas o "A" solto é sempre artigo; a resposta certa
aparece como "(A)". Ajusta também resolucao.json, se existir. Grava a marca
.embaralhado para não rodar duas vezes.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path



def _alvo(chave: str) -> str:
    return "ABCD"[hashlib.sha256(chave.encode()).digest()[0] % 4]


def _trocar_letras(nota: str, alvo: str) -> str:
    def troca(letra: str) -> str:
        if letra == "A":
            return alvo
        if letra == alvo:
            return "A"
        return letra

    nota = nota.replace("(A)", "(\x00)")
    nota = re.sub(r"\b([BCD])\b", lambda m: troca(m.group(1)), nota)
    return nota.replace("(\x00)", f"({alvo})")


def embaralhar(pasta: Path, conferir: bool = False) -> dict[str, str]:
    marca = pasta / ".embaralhado"
    if marca.exists():
        raise SystemExit(f"{pasta} já foi embaralhado")
    variantes = json.loads((pasta / "variantes.json").read_text())
    trocas: dict[str, str] = {}
    for q in variantes:
        if q["gabarito"] != "A":
            continue
        alvo = _alvo(q["chave"])
        if alvo == "A":
            continue
        k = "ABCD".index(alvo)
        alts = q["alternativas"]
        alts[0], alts[k] = alts[k], alts[0]
        q["gabarito"] = alvo
        q["nota_pedagogica"] = _trocar_letras(q["nota_pedagogica"], alvo)
        trocas[q["chave"]] = alvo
        if re.search(r'letra|"[A-D]"', q["nota_pedagogica"]):
            print(f"atenção: {q['chave']} cita letras do alfabeto na nota; confira")
    if conferir:
        return trocas
    (pasta / "variantes.json").write_text(json.dumps(variantes, ensure_ascii=False, indent=2))
    resol = pasta / "resolucao.json"
    if resol.exists():
        r = json.loads(resol.read_text())
        for chave, alvo in trocas.items():
            if chave not in r:
                continue
            mapa = {"A": alvo, alvo: "A"}
            r[chave]["resposta"] = mapa.get(r[chave]["resposta"], r[chave]["resposta"])
            r[chave]["outras_corretas"] = [mapa.get(x, x) for x in r[chave].get("outras_corretas", [])]
        resol.write_text(json.dumps(r, ensure_ascii=False, indent=2))
    marca.write_text(json.dumps(trocas, ensure_ascii=False))
    return trocas


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    t = embaralhar(Path(args[0]), conferir="--conferir" in sys.argv)
    print(f"{len(t)} questões com gabarito trocado")

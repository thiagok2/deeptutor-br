"""Lê conhecimento/gestor/bases.yaml e expande os parceiros leves (spec 20261225-1630-parceiros-leves-roteiro, D2).

Um parceiro leve é uma linha em `leves:` (chave: {codigo, nome}). Daqui saem, sem nada escrito à mão:
- a base própria `<chave>`: a ficha da rede (municipios-al/<codigo>-*-ficha.md) mais os arquivos do estado (AL-*.md);
- o parceiro: id `parceiro-do-gestor-<nome sem acento>`, bases [comum, <chave>], alma do modelo único (almas/modelo-leve.md);
- as entradas em deeptutor/edutrilha/gestor/mapa_parceiros_gestor.json (municipal, telas, conferência e busca): `sincronizar_mapa()`.

Uso: from manifesto import carregar; m = carregar(); m["parceiros"], m["bases"].
     python manifesto.py            (mostra os parceiros e confere o mapa)
     python manifesto.py --gravar   (grava no mapa as entradas que faltam)
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

import yaml

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
GESTOR = RAIZ / "conhecimento" / "gestor"
MANIFESTO = GESTOR / "bases.yaml"
MAPA = RAIZ / "deeptutor" / "edutrilha" / "gestor" / "mapa_parceiros_gestor.json"
OBS = "https://edutrilha.com.br/observatorio"


def slug(nome: str) -> str:
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def ficha_de(codigo: int) -> str:
    achadas = sorted((GESTOR / "municipios-al").glob(f"{codigo}-*-ficha.md"))
    if len(achadas) != 1:
        raise SystemExit(f"ficha da rede {codigo}: esperava 1 arquivo, achei {len(achadas)}")
    return f"municipios-al/{achadas[0].name}"


def carregar() -> dict:
    m = yaml.safe_load(MANIFESTO.read_text(encoding="utf-8"))
    for chave, l in (m.get("leves") or {}).items():
        if chave in m["bases"] or chave in m["parceiros"]:
            raise SystemExit(f"leve {chave}: já existe uma base ou um parceiro com essa chave")
        m["bases"][chave] = {"pasta": "municipios-al", "padrao": "AL-*.md", "extras": [ficha_de(l["codigo"])]}
        m["parceiros"][chave] = {
            "id": l.get("id") or f"parceiro-do-gestor-{slug(l['nome'])}",
            "nome": f"Parceiro do Gestor · {l['nome']}",
            "descricao": f"Evidências da rede municipal de {l['nome']} para a secretaria de educação, na ordem do Panorama da rede.",
            "bases": ["comum", chave],
            "escopo_banco": {"municipios": [l["codigo"]]},
            "leve": True, "codigo": l["codigo"], "rede": l["nome"],
        }
    return m


def mapa_esperado(m: dict) -> dict:
    """O que o mapa precisa ter para cada leve."""
    out = {"municipal": {}, "telas": {}, "conferencia": [], "busca": {}}
    for p in m["parceiros"].values():
        if not p.get("leve"):
            continue
        out["municipal"][str(p["codigo"])] = p["id"]
        out["telas"][p["id"]] = {"nome": p["nome"], "rede": f"rede municipal de {p['rede']}", "observatorio": f"/municipio/{p['codigo']}"}
        out["conferencia"].append(p["id"])
        out["busca"][p["id"]] = p["rede"]
    return out


def sincronizar_mapa(gravar: bool = False) -> list[str]:
    """Diferenças entre o mapa e os leves do manifesto; com gravar, acrescenta o que falta (não apaga nada)."""
    m, mapa = carregar(), json.loads(MAPA.read_text(encoding="utf-8"))
    esp, faltas = mapa_esperado(m), []
    for cod, pid in esp["municipal"].items():
        if mapa["municipal"].get(cod) != pid:
            faltas.append(f"municipal {cod} -> {pid}"); mapa["municipal"][cod] = pid
    for pid, t in esp["telas"].items():
        if mapa["telas"].get(pid) != t:
            faltas.append(f"telas {pid}"); mapa["telas"][pid] = t
    for pid in esp["conferencia"]:
        if pid not in mapa["conferencia"]["parceiros"]:
            faltas.append(f"conferencia {pid}"); mapa["conferencia"]["parceiros"].append(pid)
    for pid, rede in esp["busca"].items():
        if mapa["busca"].get(pid) != rede:
            faltas.append(f"busca {pid}"); mapa["busca"][pid] = rede
    if gravar and faltas:
        MAPA.write_text(json.dumps(mapa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return faltas


if __name__ == "__main__":
    m = carregar()
    for ch, p in m["parceiros"].items():
        print(f"{ch}: {p['id']} · bases {p['bases']}{' · leve' if p.get('leve') else ''}")
    f = sincronizar_mapa("--gravar" in sys.argv)
    print(("gravado no mapa: " if "--gravar" in sys.argv else "falta no mapa: ") + ("; ".join(f) if f else "nada"))

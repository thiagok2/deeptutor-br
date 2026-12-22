"""Gera deeptutor/edutrilha/gestor/resumos_municipios_al.json: o resumo de cada rede municipal de Alagoas.

O resumo sai da ficha da rede (conhecimento/gestor/municipios-al/<ibge>-<nome>-ficha.md): as seções
"como está a rede, em poucas linhas", a primeira linha de "onde ver no Observatório" e "posição entre as
redes municipais de Alagoas". Quando a pergunta cita outra rede, a busca do parceiro do gestor junta esse
resumo aos trechos, para a comparação não depender da busca por semelhança.

Uso: python3 resumos_municipios.py   (rodar de novo sempre que as fichas mudarem)
"""

from __future__ import annotations

import json
from pathlib import Path
import re

RAIZ = Path(__file__).resolve().parents[2]
FICHAS = RAIZ / "conhecimento/gestor/municipios-al"
SAIDA = RAIZ / "deeptutor/edutrilha/gestor/resumos_municipios_al.json"
SECOES = ("como está a rede, em poucas linhas", "onde ver no Observatório", "posição entre as redes municipais de Alagoas")


def _secoes(texto: str) -> dict[str, str]:
    partes = re.split(r"^## ", texto, flags=re.M)
    saida = {}
    for p in partes[1:]:
        titulo, _, corpo = p.partition("\n")
        saida[titulo.strip()] = corpo.strip()
    return saida


def resumo(ficha: Path) -> tuple[str, str]:
    texto = ficha.read_text(encoding="utf-8")
    nome = re.match(r"# (.+?) \(AL\)", texto).group(1).strip()
    secoes = _secoes(texto)
    blocos = []
    for chave in SECOES:
        titulo = f"{nome}: {chave}"
        achado = next((t for t in secoes if t.startswith(titulo)), None)
        if achado is None:
            raise SystemExit(f"{ficha.name}: falta a seção '{titulo}'")
        corpo = secoes[achado]
        if chave.startswith("onde ver"):
            corpo = corpo.splitlines()[0]
        blocos.append(f"### {achado}\n{corpo}")
    return nome, f"Fonte: {ficha.name}\n" + "\n\n".join(blocos)


def main() -> None:
    resumos = dict(resumo(f) for f in sorted(FICHAS.glob("*-ficha.md")))
    if len(resumos) != 102:
        raise SystemExit(f"esperava 102 fichas, achei {len(resumos)}")
    SAIDA.write_text(json.dumps(resumos, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(f"{len(resumos)} resumos, {SAIDA.stat().st_size // 1024} KB em {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Monta, a partir de conhecimento/gestor/bases.yaml, os arquivos de cada base para subir no DeepTutor.

Uso (da raiz do repositório):  .venv/bin/python specs/20261220-1500-parceiros-gestor/publicar_bases.py [SAIDA]
Saída (padrão build/gestor/): uma pasta por parceiro (e uma por base `compartilhada`), plana (a base do DeepTutor não tem subpastas), com
  os arquivos da base comum + os da base do parceiro + os extras do manifesto;
  sem os arquivos de `fora_da_busca` do manifesto (se o índice por papel voltar, sai só com os arquivos do parceiro);
  cada arquivo preparado para a busca (preparar_busca.py): todo pedaço leva arquivo, seção e cabeçalho da tabela.
Não envia nada ao servidor: você sobe a pasta de cada parceiro na base dele (ou usa o script de criação, A3).
Para com erro se existir nome repetido com conteúdo diferente (a base é plana e troca por nome).
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preparar_busca import preparar  # noqa: E402
from manifesto import carregar  # noqa: E402

RAIZ = Path(__file__).resolve().parents[2]
GESTOR = RAIZ / "conhecimento" / "gestor"
INDICE = "AL-indice-por-papel.md"
COLUNA = {"maceio": "Maceió", "murici": "Murici", "palmeira": "Palmeira dos Índios", "alagoas": "Estado (Seduc)"}
NOME = {"maceio": "Maceió", "murici": "Murici", "palmeira": "Palmeira dos Índios", "alagoas": "Alagoas"}


def arquivos_da_base(base: dict) -> list[Path]:
    pastas = base.get("pastas") or [base["pasta"]]
    achados = sorted(a for p in pastas for a in (GESTOR / p).glob(base.get("padrao", "*.md")))  # padrao: só parte da pasta
    if base.get("so"):  # so: lista fechada de arquivos da pasta (Maceió, spec 20261225-1630)
        faltam = set(base["so"]) - {a.name for a in achados}
        if faltam:
            raise SystemExit(f"arquivos de 'so' que não existem: {sorted(faltam)}")
        achados = [a for a in achados if a.name in base["so"]]
    achados += [(GESTOR / e).resolve() for e in base.get("extras", [])]
    return achados


def indice_do_parceiro(texto: str, parceiro: str) -> str:
    """Mantém na tabela 'Mapa dos arquivos' só a coluna do parceiro; avisa no topo de quem é este índice."""
    linhas = texto.split("\n")
    saida: list[str] = []
    i = 0
    manter: list[int] | None = None
    while i < len(linhas):
        ln = linhas[i]
        if ln.startswith("| Tipo de arquivo |"):
            cab = [c.strip() for c in ln.strip("|").split("|")]
            manter = [0, cab.index(COLUNA[parceiro])]
        if manter is not None and ln.startswith("|"):
            cel = [c.strip() for c in ln.strip("|").split("|")]
            if len(cel) >= max(manter) + 1:
                saida.append("| " + " | ".join(cel[j] for j in manter) + " |")
                i += 1
                continue
        if manter is not None and not ln.startswith("|"):
            manter = None
        saida.append(ln)
        i += 1
    texto2 = "\n".join(saida)
    aviso = (f"> Índice do Parceiro do Gestor · {NOME[parceiro]}: lista só os arquivos que fazem parte da base deste parceiro. "
             "Pergunta sobre outra rede deve ser encaminhada ao parceiro daquela rede.\n\n")
    if parceiro == "alagoas":
        aviso = (f"> Índice do Parceiro do Gestor · Alagoas: a base tem os arquivos da rede estadual e a síntese integrada de cada município "
                 "(2704302-maceio-, 2705507-murici- e 2706307-palmeira-dos-indios-sintese-integrada.md). O detalhe de cada município está com o parceiro dele.\n\n")
    return re.sub(r"(\n\n)", "\n\n" + aviso, texto2, count=1)


def main() -> int:
    saida = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "build" / "gestor"
    manifesto = carregar()  # com os parceiros leves expandidos (spec 20261225-1630)
    bases, parceiros = manifesto["bases"], manifesto["parceiros"]
    if saida.exists():
        shutil.rmtree(saida)
    fora = set(manifesto.get("fora_da_busca", []))
    problemas = 0
    # base compartilhada: pasta própria, publicada uma vez; o parceiro a recebe como segunda base
    unidades = {n: {"bases": [n]} for n in bases if bases[n].get("compartilhada")}
    if set(unidades) & set(parceiros):
        raise SystemExit(f"base compartilhada com nome de parceiro: {set(unidades) & set(parceiros)}")
    for pid, cfg in {**unidades, **parceiros}.items():
        destino = saida / pid
        destino.mkdir(parents=True)
        vistos: dict[str, Path] = {}
        for nome_base in cfg["bases"]:
            if bases[nome_base].get("compartilhada") and pid not in unidades:
                continue
            for arq in arquivos_da_base(bases[nome_base]):
                if not arq.exists():
                    print(f"ERRO {pid}: arquivo não existe: {arq}")
                    problemas += 1
                    continue
                if arq.name in vistos and vistos[arq.name].read_bytes() != arq.read_bytes():
                    print(f"ERRO {pid}: nome repetido com conteúdo diferente: {arq.name}")
                    problemas += 1
                    continue
                vistos[arq.name] = arq
        vistos = {n: a for n, a in vistos.items() if n not in fora}
        for nome, arq in vistos.items():
            texto = arq.read_text(encoding="utf-8")
            if nome == INDICE:
                texto = indice_do_parceiro(texto, pid)
            (destino / nome).write_text(preparar(texto, nome), encoding="utf-8")
        palavras = sum(len(p.read_text(encoding="utf-8").split()) for p in destino.glob("*.md"))
        print(f"{pid}: {len(vistos)} arquivos, {palavras:,} palavras → {destino.relative_to(RAIZ)}".replace(",", "."))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())

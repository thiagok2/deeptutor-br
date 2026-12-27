"""Extrai do PDF do ReCAL as habilidades de um componente/ano com o seu DESDP (desdobramento didático).

Uso: python scripts/extrair_recal.py drive/RecAL.pdf MT 9   >  especialistas/base/04-recal-matematica-9ano.md

Leitura automática de tabela de PDF: serve de rascunho para CONFERÊNCIA humana. Cada habilidade sai com a página de origem.
Só texto público do currículo; nenhum dado de pessoa.
"""

from __future__ import annotations

import re
import sys

import fitz  # PyMuPDF

NOMES = {"MA": "Matemática", "LP": "Língua Portuguesa"}
ESPERADAS = {
    # 5º ano (spec 20261227-1700): só as do próprio ano; as EF35LP/EF15LP aparecem quando o ReCAL as traz.
    ("MA", 5): {f"EF05MA{n:02d}" for n in range(1, 26)},
    ("LP", 5): {f"EF05LP{n:02d}" for n in range(1, 29)},
    ("MA", 9): {f"EF09MA{n:02d}" for n in range(1, 24)},
    ("LP", 9): {f"EF09LP{n:02d}" for n in range(1, 13)}
    | {f"EF69LP{n:02d}" for n in range(1, 57)}
    | {f"EF89LP{n:02d}" for n in range(1, 38)},
}
UNIDADES_MA = re.compile(r"(Números|Álgebra|Geometria|Grandezas e medidas|Probabilidade e estatística)", re.IGNORECASE)
UNIDADES_LP = re.compile(r"(Leitura|Produção de textos|Oralidade|Análise linguística)", re.IGNORECASE)
# Unidade temática pela numeração da BNCC (a leitura da coluna do PDF erra quando o rótulo está em bloco à parte)
UNIDADE_MA_9 = (
    [(1, 5, "Números"), (6, 9, "Álgebra"), (10, 17, "Geometria"), (18, 19, "Grandezas e medidas")]
    + [(20, 23, "Probabilidade e estatística")]
)
UNIDADE_MA_5 = (
    [(1, 9, "Números"), (10, 13, "Álgebra"), (14, 18, "Geometria"), (19, 21, "Grandezas e medidas")]
    + [(22, 25, "Probabilidade e estatística")]
)
UNIDADE_MA = {"09": UNIDADE_MA_9, "05": UNIDADE_MA_5}
# LP: além das do próprio ano, os blocos de anos que o ReCAL junta (6º–9º: EF69 e EF89; 3º–5º: EF35; 1º–5º: EF15)
BLOCOS_LP = {"09": "09|69|89", "05": "05|35|15"}
COD = re.compile(r"\((EF\d{2}(?:MA|LP)\d{2})\)")


def limpa(texto: str) -> str:
    texto = texto.replace("­\n", "").replace("­", "")  # hifenização do PDF
    return re.sub(r"\s+", " ", texto).strip()


def extrair(pdf: str, sigla: str, ano: str) -> list[dict]:
    alvo = re.compile(rf"EF(?:{BLOCOS_LP.get(ano, ano)}){sigla}\d{{2}}" if sigla == "LP" else rf"EF{ano}{sigla}\d{{2}}")
    doc = fitz.open(pdf)
    achados: list[dict] = []
    ultima_unidade = ""
    for numero, pagina in enumerate(doc, start=1):
        blocos = [(b[0], b[1], b[3], b[4]) for b in pagina.get_text("blocks") if b[4].strip()]
        # o bloco da habilidade COMEÇA pelo código; menção solta no texto corrido não conta
        habs = [(x, y0, y1, t) for x, y0, y1, t in blocos if COD.search(t[:90])]
        if len(habs) < 2:
            continue
        x_hab = sorted(x for x, _, _, _ in habs)[len(habs) // 2]
        direita = [(y0, y1, t) for x, y0, y1, t in blocos if x > x_hab + 60 and not COD.search(t)]
        esquerda = [(x, y0, y1, t) for x, y0, y1, t in blocos if 50 < x < x_hab - 5 and not COD.search(t)]

        blocos_rotulo = [(x, y0, y1, t) for x, y0, y1, t in blocos if x < x_hab - 5 and not COD.search(t)]

        def centro(y0: float, y1: float) -> float:
            return (y0 + y1) / 2

        por_hab: dict[int, list[tuple[float, str]]] = {i: [] for i in range(len(habs))}
        for y0, y1, t in direita:
            c = centro(y0, y1)
            melhor = min(range(len(habs)), key=lambda i: abs(centro(habs[i][1], habs[i][2]) - c))
            if abs(centro(habs[melhor][1], habs[melhor][2]) - c) < 60:
                por_hab[melhor].append((y0, limpa(t)))
        for i, (x, y0, y1, t) in enumerate(habs):
            m = COD.search(t[:90])
            if not m or not alvo.search(m.group(1)):
                continue
            desdp = " ".join(tt for _, tt in sorted(por_hab[i]))
            c = centro(y0, y1)
            objeto = " ".join(limpa(tt) for xx, a0, a1, tt in sorted(esquerda, key=lambda e: e[1]) if abs(centro(a0, a1) - c) < 45)
            antes = limpa(t[: m.start()])  # rótulo que veio colado no mesmo bloco (ex.: eixo)
            if antes:
                objeto = f"{antes} {objeto}".strip()
            texto_hab = limpa(t[m.end():])
            rotulos = " ".join(
                limpa(tt) for xx, a0, a1, tt in blocos_rotulo if abs(centro(a0, a1) - c) < 60
            )
            achou = (UNIDADES_LP if sigla == "LP" else UNIDADES_MA).search(rotulos + " " + antes)
            if achou:
                ultima_unidade = achou.group(1).capitalize()
            if sigla == "MA" and ano in UNIDADE_MA:
                n = int(m.group(1)[-2:])
                ultima_unidade = next((u for a, b, u in UNIDADE_MA[ano] if a <= n <= b), ultima_unidade)
            objeto = objeto.replace("etas paralelas", "Retas paralelas") if objeto.startswith("etas") else objeto
            achados.append(
                {
                    "codigo": m.group(1),
                    "pagina": numero,
                    "objeto": objeto,
                    "habilidade": texto_hab,
                    "desdp": desdp,
                    "unidade": ultima_unidade,
                }
            )
    return sorted(achados, key=lambda a: a["codigo"])


def main(pdf: str, sigla_componente: str, ano: str) -> None:
    sigla = {"MT": "MA", "LP": "LP"}[sigla_componente]
    itens = extrair(pdf, sigla, f"{int(ano):02d}")
    nome = NOMES[sigla]
    print(f"# ReCAL, {nome}, {ano}º ano: habilidades e desdobramentos didáticos\n")
    print(
        "> **Específico** de componente e ano. Lido **automaticamente** do PDF do Referencial Curricular de Alagoas (2019); "
        "pode ter pequenas falhas de leitura, então **confira com o PDF** na página indicada.\n"
        "> **DESDP** = desdobramento didático-pedagógico: sugestão de como trabalhar a habilidade.\n"
        "> O que vale para todos os especialistas está em `01-nucleo-comum.md`.\n"
    )
    for a in itens:
        print(f"## {a['codigo']} (ReCAL, p. {a['pagina']})\n")
        if a["objeto"]:
            print(f"**Objeto do conhecimento:** {a['objeto']}\n")
        print(f"**Habilidade:** {a['habilidade']}\n")
        print(f"**DESDP:** {a['desdp'] or '_sem DESDP no PDF para esta habilidade (ou não localizado; ver a página)_'}\n")
    # conferência: a BNCC define quantas habilidades existem; as que a leitura não achou ficam listadas
    esperadas = ESPERADAS.get((sigla, int(ano)), set())
    faltam = sorted(esperadas - {a["codigo"] for a in itens})
    if faltam:
        print("## Habilidades que a leitura automática não localizou\n")
        print("Procure no PDF do ReCAL: " + ", ".join(faltam) + ".\n")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])

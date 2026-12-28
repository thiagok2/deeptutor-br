"""Pacote para o Igor validar os anos leves e de conteúdo (spec 20261227-1700, tarefa 30). Sem IA.

    python scripts/montar_pacote_anos.py          # todos: 1º, 2º, 3º, 4º, 6º, 7º e 8º
    python scripts/montar_pacote_anos.py 4 6      # só alguns anos

Lê ``especialistas/base/{mt,lp}-<n>ano/*.md`` e as questões de ``especialistas/questoes/<n>ano/lote-*/variantes.json``
e escreve ``especialistas/pacote-igor/NN-<n>ano.md``: um documento por ano, com Matemática e Língua Portuguesa, e a
caixa "Sua posição" depois de cada bloco que é proposta nossa. A tabela de habilidades da BNCC (parte 01) é referência
e vai sem caixa. Nos anos leves entra uma amostra de questões: as 5 da quinzena 1 de cada componente, com gabarito.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

RAIZ = Path(__file__).resolve().parents[1]
BASE = RAIZ / "especialistas" / "base"
QUESTOES = RAIZ / "especialistas" / "questoes"
DESTINO = RAIZ / "especialistas" / "pacote-igor"

ANOS = ("1", "2", "3", "4", "6", "7", "8")
NUMERO_DO_ARQUIVO = {"1": "06", "2": "07", "3": "08", "4": "09", "6": "10", "7": "11", "8": "12"}
COMPONENTES = (("mt", "MT", "Matemática"), ("lp", "LP", "Língua Portuguesa"))
CAIXA = "> Sua posição: ☐ (a validar)"
PRELIMINAR = "> Versão preliminar, ainda não validada pelo especialista pedagógico."


def tipo(ano: str) -> str:
    return "conteudo" if ano in ("1", "2") else "leve"


def partes(pasta: Path) -> list[Path]:
    return sorted(pasta.glob("*.md"))


def corpo(texto: str) -> str:
    """O texto sem o título (H1) e sem a linha de "versão preliminar", que o cabeçalho do pacote já diz."""
    linhas = [l for l in texto.splitlines() if l.strip() != PRELIMINAR]
    if linhas and linhas[0].startswith("# "):
        linhas = linhas[1:]
    return "\n".join(linhas).strip()


def com_caixas(texto: str) -> str:
    """Desce os títulos um nível (## → ###) e põe a caixa no fim de cada seção ##."""
    saida: list[str] = []
    aberta = False
    for linha in texto.splitlines():
        if linha.startswith("## "):
            if aberta:
                saida += [CAIXA, ""]
            aberta = True
            saida.append("#" + linha)
            continue
        if linha.startswith("### "):
            saida.append("#" + linha)
            continue
        saida.append(linha)
    while saida and not saida[-1].strip():
        saida.pop()
    if aberta:
        saida += ["", CAIXA]
    return "\n".join(saida)


def sem_caixas(texto: str) -> str:
    return "\n".join("#" + l if l.startswith("##") else l for l in texto.splitlines())


def questoes_do_ano(ano: str) -> dict[str, dict]:
    """Última versão de cada id (lotes de reescrita vêm depois e substituem a versão recusada)."""
    por_id: dict[str, dict] = {}
    for arquivo in sorted((QUESTOES / f"{ano}ano").glob("lote-*/variantes.json")):
        for q in json.loads(arquivo.read_text(encoding="utf-8")):
            por_id[q["id"]] = q
    return por_id


def ids_da_quinzena(texto_quinzenas: str, numero: int) -> list[str]:
    bloco = re.search(rf"^## Quinzena {numero}:.*?(?=^## |\Z)", texto_quinzenas, re.S | re.M)
    if not bloco:
        return []
    linha = re.search(r"^- Questões:\s*(.+)$", bloco.group(0), re.M)
    return [i.strip() for i in linha.group(1).split(",")] if linha else []


NOME_DO_NIVEL = {1: "precisa de apoio", 2: "no caminho", 3: "avançando"}


def amostra(ano: str, sigla: str, texto_quinzenas: str, banco: dict[str, dict]) -> str:
    ids = ids_da_quinzena(texto_quinzenas, 1)
    itens = [banco[i] for i in ids if i in banco]
    if not itens:
        return ""
    saida = ["### Amostra de questões (as 5 da quinzena 1)", "",
             "Todas foram escritas para o Tutor, resolvidas por um resolvedor que não via o gabarito e aprovadas por um juiz. "
             "Marque cada uma.", ""]
    for q in itens:
        letras = "ABCDE"
        saida.append(f"**[{q['id']}]** {q['descritor_codigo']}, nível {q['nivel']} ({NOME_DO_NIVEL.get(q['nivel'], '')}), "
                     f"Bloom: {q['bloom'].lower()}")
        saida.append("")
        if q.get("texto_base"):
            saida += [f"> {q['texto_base']}", ""]
        saida.append(q["enunciado"])
        saida.append("")
        saida += [f"- {letras[k]}) {alt}" for k, alt in enumerate(q["alternativas"])]
        saida.append("")
        saida.append(f"*Gabarito: {q['gabarito']}.* {q.get('nota_pedagogica', '')}")
        if q.get("figura"):
            saida.append("*(A questão tem figura; ela aparece na folha impressa.)*")
        saida += ["", CAIXA, ""]
    return "\n".join(saida).rstrip()


def documento(ano: str) -> str:
    t = tipo(ano)
    banco = questoes_do_ano(ano) if t == "leve" else {}
    if t == "conteudo":
        intro = (f"O {ano}º ano é **ano de conteúdo**: o professor recebe uma sugestão por quinzena, com uma atividade para a "
                 "turma inteira. **Não há níveis, divisão da turma, questões nem Prática dos alunos.** O acompanhamento é "
                 "pela observação do professor.")
        if ano == "2":
            intro += (" O 2º ano faz o **Saveal**; a parte 02 liga cada descritor da matriz do Saveal 2024 às habilidades e "
                      "quinzenas.")
    else:
        prova = "5º" if int(ano) < 5 else "9º"
        intro = (f"O {ano}º ano é **ano leve**: sem Saeb e sem diagnóstico no EduTrilha. O professor recebe uma sugestão por "
                 "quinzena com uma atividade em **3 níveis** (precisa de apoio, no caminho, avançando) e 5 questões do banco. "
                 f"A parte 03 liga cada habilidade ao que o aluno vai encontrar no {prova} ano.")
    linhas = [f"# {ano}º ano: Matemática e Língua Portuguesa", "", PRELIMINAR, "",
              intro, "",
              "**Como marcar.** A tabela de habilidades da BNCC (parte 01) é referência: confira por amostra se o código bate "
              "com o texto. O resto é **proposta nossa**: cada bloco tem a caixa **Sua posição** (✅ certo, ✏️ ajustar, "
              "❌ tirar). Comentário no texto ou áudio também servem.", ""]
    for pasta, sigla, nome in COMPONENTES:
        dir_ = BASE / f"{pasta}-{ano}ano"
        arquivos = partes(dir_)
        if not arquivos:
            continue
        linhas += [f"## {nome}", ""]
        texto_quinzenas = ""
        for arquivo in arquivos:
            texto = arquivo.read_text(encoding="utf-8")
            titulo = texto.splitlines()[0].lstrip("# ").split(": ", 1)[-1]
            linhas += [f"### {titulo[:1].upper() + titulo[1:]} (`{arquivo.name}`)", ""]
            if "-01-" in arquivo.name:
                linhas.append(sem_caixas(sem_caixas(corpo(texto))))
            else:
                linhas.append(sem_caixas(com_caixas(corpo(texto))))
            linhas.append("")
            if arquivo.name.endswith("-quinzenas.md"):
                texto_quinzenas = texto
        if t == "leve":
            bloco = amostra(ano, sigla, texto_quinzenas, banco)
            if bloco:
                linhas += [bloco, ""]
    return "\n".join(linhas).rstrip() + "\n"


def main(argv: list[str]) -> int:
    anos = [a for a in argv if a in ANOS] or list(ANOS)
    for ano in anos:
        destino = DESTINO / f"{NUMERO_DO_ARQUIVO[ano]}-{ano}ano.md"
        destino.write_text(documento(ano), encoding="utf-8")
        print(f"{ano}º ano -> {destino.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

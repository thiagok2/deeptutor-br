"""Números da própria rede, sempre na conversa do parceiro (fim da alma), sem depender da busca.

A busca traz trechos parecidos, às vezes de outra rede ou de um arquivo com outra conta. O essencial da rede do gestor
(como está, VAAR, Ideb, Saeb, deficiências, placar do plano, links) vai fixo, recortado dos mesmos arquivos da base:
o número que o parceiro vê de cara é o da ficha, a fonte da verdade.

Uso: from numeros_da_rede import alma_completa; alma_completa("murici") -> alma + bloco.
     python numeros_da_rede.py murici  (mostra o bloco e o tamanho)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
G = AQUI.parents[1] / "conhecimento" / "gestor"

# rede -> (arquivo da ficha ou None, arquivo do plano, [(arquivo, seções)])
FICHA = {"maceio": "2704302-maceio"}  # os leves acham a ficha pelo código (manifesto.py)
# partes do roteiro da tela (spec 20261225-1630): Início (com as telas), a série do Ideb e o dinheiro que depende do resultado
SECOES_FICHA = ("Início: como está a rede", "1.1 Como está o Ideb", "3.1 O impacto no dinheiro")
SECOES_RESPOSTAS = ("Melhores e piores escolas", "percentual de alunos no nível adequado")
ESTADO = [("alagoas/AL-seduc-respostas-diretas.md", ("Ideb da rede estadual", "VAAR em 2027", "por aprendizagem ou por aprovação",
                                                   "Melhores e piores escolas")),
          ("alagoas/AL-seduc-plano-de-ganho.md", ("Resumo para decisão",)),
          ("alagoas/AL-seduc-metas-pee.md", ("Resumo do placar",))]
LINKS_ESTADO = ("- **Telas do Estado no Observatório EduTrilha:** [Alagoas](https://edutrilha.com.br/observatorio/uf/27), "
                "[Plano de ganho do Estado](https://edutrilha.com.br/observatorio/uf/27/plano) e "
                "[Redes municipais](https://edutrilha.com.br/observatorio/uf/27/plano-municipal).")

CABECALHO = ("## Números da minha rede (referência fixa, com as ressalvas de cada um)\n"
             "Recorte da ficha e do placar do plano, os mesmos da base. Uso só o que a pergunta pede, sem despejar o bloco, e com cuidado:\n"
             "- **A ressalva vai junto com o número.** Resultado a conferir continua a conferir: não é valor-base de meta, não entra em "
             "comparação, posição ou elogio. Estimativa é faixa, não promessa. 2026 do VAAR é previsto. Digo o ano e a fonte.\n"
             "- **Cada número responde só ao que mede.** Ideb da rede não é a mediana das escolas; matrícula da rede municipal não é "
             "cobertura de todas as redes; uma parcela do VAAR não é o total.\n"
             "- **Se a busca trouxer outro número para a mesma coisa da minha rede, vale este**, e digo que há outra conta se a diferença importar. "
             "Número de outra rede só entra como comparação, com o nome dela.\n"
             "- Pergunta com premissa errada (pedir causa, ranking, elogio ou meta a partir de número a conferir) eu corrijo antes de responder.\n")
NOME = {"murici": "Murici", "maceio": "Maceió", "palmeira": "Palmeira dos Índios", "alagoas": "Alagoas"}


def secoes(texto: str, nomes: tuple[str, ...]) -> list[str]:
    """Seções de nível 2 cujo título contém um dos nomes, na ordem do arquivo, com o título rebaixado para nível 3."""
    partes = re.split(r"(?m)^(?=## )", texto)
    out = []
    for p in partes:
        tit = p.splitlines()[0] if p.startswith("## ") else ""
        if tit and any(n.lower() in tit.lower() for n in nomes):
            out.append("#" + p.strip())
    return out


def _leve(chave: str) -> dict | None:
    from manifesto import carregar
    p = carregar()["parceiros"].get(chave) or {}
    return p if p.get("leve") else None


def bloco(chave: str) -> str:
    leve = _leve(chave)
    if leve:  # parceiro leve (spec 20261225-1630): só a ficha da rede, sem pasta própria nem placar do PME
        arq = next((G / "municipios-al").glob(f"{leve['codigo']}-*-ficha.md"))
        texto = arq.read_text(encoding="utf-8")
        partes = secoes(texto, SECOES_FICHA)
        # o % adequado do Saeb por etapa e componente (parte 2.1) fica fixo: a busca trouxe outro número (leves-murici:2, 25/12/2026)
        adeq = [l for l in texto.splitlines() if re.match(rf"- \*\*{re.escape(leve['rede'])}, aprendizado adequado no [59]º ano \(Saeb", l)]
        if adeq:
            partes.append(f"### {leve['rede']}: 2.1 aprendizado adequado no Saeb (resumo)\n" + "\n".join(adeq))
    elif chave == "alagoas":
        partes = [LINKS_ESTADO]
        for arq, nomes in ESTADO:
            partes += [re.sub(r"^### 2\. Resumo do placar", "### Alagoas: resumo do placar do PEE 2016–2026", x)
                       for x in secoes((G / arq).read_text(encoding="utf-8"), nomes)]
    else:
        pre = FICHA[chave]
        ficha = (G / "municipios-al" / f"{pre}-ficha.md").read_text(encoding="utf-8")
        partes = secoes(ficha, SECOES_FICHA)
        pasta = chave
        # piores escolas por etapa e o adequado ano a ano: a busca nem sempre os traz (rodada v7, perguntas 2 e 7)
        partes += secoes((G / pasta / f"{pre}-respostas-diretas.md").read_text(encoding="utf-8"), SECOES_RESPOSTAS)
        partes += [re.sub(r"^### 2\. Resumo do placar", f"### {NOME[chave]}: resumo do placar do PME 2015–2025", x)
                   for x in secoes((G / pasta / f"{pre}-metas-pme.md").read_text(encoding="utf-8"), ("Resumo do placar",))]
    return CABECALHO + "\n" + "\n\n".join(partes) + "\n"


def alma_completa(chave: str) -> str:
    leve = _leve(chave)
    if leve:  # alma única dos leves, preenchida com a rede (D3); o comentário do topo não vai para o parceiro
        modelo = (AQUI / "almas" / "modelo-leve.md").read_text(encoding="utf-8")
        alma = re.sub(r"^<!--.*?-->\n", "", modelo, flags=re.S).replace("{nome}", leve["rede"]).replace("{codigo}", str(leve["codigo"]))
    else:
        alma = (AQUI / "almas" / f"{chave}.md").read_text(encoding="utf-8")
    return alma.rstrip() + "\n\n" + bloco(chave)


if __name__ == "__main__":
    for ch in sys.argv[1:] or ["murici", "maceio", "palmeira", "alagoas"]:
        b = bloco(ch)
        print(f"{ch}: bloco {len(b)} caracteres, alma completa {len(alma_completa(ch))}")
        if len(sys.argv) > 1:
            print(b)

"""Confere a linha "Fonte:" do fim da resposta de um parceiro (specs/20261226-2359-fonte-em-todas-as-respostas, D2).

Função pura. Com os arquivos que a busca trouxe naquela resposta (``consultados``):
- nome de arquivo ``.md`` que a busca não trouxe sai da linha (o modelo inventou);
- sem linha de fonte, ou sem nenhum ``.md`` que sobre, entram os mais consultados (até 3);
- sem consulta, o texto volta igual.
O texto antes da linha da fonte nunca muda.
"""

from __future__ import annotations

from collections import Counter
import re

MAXIMO = 3
# Mesma regra do separarFonte da tela (web/features/edutrilha/fonteDaResposta.ts).
_FONTE_NO_FIM = re.compile(r"(?:^|\n)[ \t]*(?:[>*_-]+[ \t]*)*Fontes?[ \t]*(?:\*\*|__|\*|_)?[ \t]*:[\s\S]*$", re.IGNORECASE)
_LINHA_EM_BRANCO_COM_TEXTO = re.compile(r"\n[ \t]*\n[ \t]*\S")
_MD = re.compile(r"[\w.-]+\.md\b")
# Recusa (fora do tema): sem linha de fonte, mesmo que o parceiro tenha consultado a base antes de recusar (R1.3).
RECUSA = re.compile(
    r"foge do meu prop[óo]sito|n[ãa]o tem resposta na base|fora do (?:meu )?tema|n[ãa]o posso ajudar com (?:isso|esse)",
    re.IGNORECASE,
)
# Nome de base (ex.: "gestor-maceio", "comum") no lugar de arquivo: sai da linha.
_NOME_DE_BASE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def separar(texto: str) -> tuple[str, str | None]:
    """(corpo, bloco da fonte) — o bloco só quando é a linha final curta."""
    achado = _FONTE_NO_FIM.search(texto)
    if not achado:
        return texto, None
    bloco = achado.group(0)
    if len(bloco) > 600 or _LINHA_EM_BRANCO_COM_TEXTO.search(bloco.strip()):
        return texto, None
    return texto[: achado.start()], bloco


def mais_consultados(consultados: list[str], maximo: int = MAXIMO) -> list[str]:
    nomes = [n.strip() for n in consultados if n and n.strip().lower().endswith(".md")]
    contagem = Counter(nomes)
    primeiro = {n: i for i, n in reversed(list(enumerate(nomes)))}
    return sorted(contagem, key=lambda n: (-contagem[n], primeiro[n]))[:maximo]


def _linha(nomes: list[str]) -> str:
    return "Fonte: " + ", ".join(nomes)


def _sem_nomes_de_base(bloco: str) -> str:
    """Tira da linha os itens que são nome de base (minúsculas e hífens, sem ``.md``), como "gestor-comum"."""
    cabeca, _, lista = bloco.partition(":")
    itens = re.split(r"([,;])", lista)
    fica: list[str] = []
    for item in itens:
        limpo = item.strip().strip(".`*_ ")
        if item in (",", ";") or not _NOME_DE_BASE.match(limpo) or limpo.endswith(".md"):
            fica.append(item)
    novo = "".join(fica)
    novo = re.sub(r"\s*([,;])\s*(?=[,;]|\s*$)", "", novo)  # separador sobrando
    novo = re.sub(r"^\s*[,;]\s*", " ", novo)
    return cabeca + ":" + novo.rstrip(" ,;") + ("\n" if bloco.endswith("\n") else "")


def conferir(texto: str, consultados: list[str]) -> str:
    validos = set(mais_consultados(consultados, maximo=10_000))
    if not validos:
        return texto
    corpo, bloco = separar(texto)
    if bloco is None:
        if RECUSA.search(texto):
            return texto
        return texto.rstrip() + "\n\n" + _linha(mais_consultados(consultados))
    sem_bases = _sem_nomes_de_base(bloco)
    if sem_bases != bloco:
        return conferir(corpo + sem_bases, consultados)
    citados = _MD.findall(bloco)
    bons = [n for n in dict.fromkeys(citados) if n in validos]
    if citados and len(bons) == len(set(citados)):
        return texto  # tudo certo: nada muda
    if not bons:
        # Sem nenhum .md que preste: a linha vira a dos mais consultados; o texto que não é arquivo
        # (ex.: "Censo Escolar") fica junto, se houver.
        resto = _MD.sub("", bloco.split(":", 1)[1]).strip(" ,;.\n\t*_")
        resto = re.sub(r"(\s*[,;]\s*)+", ", ", resto).strip(" ,")
        if re.fullmatch(r"\([^()]*\)", resto):
            resto = ""  # só o comentário do arquivo que saiu (ex.: "(descritores do Saeb)")
        nomes = mais_consultados(consultados)
        linha = _linha(nomes) + (f"; {resto}" if resto else "")
        return corpo.rstrip() + "\n\n" + linha
    # Tira só os nomes inventados, mantendo o resto da linha como estava.
    novo = bloco
    for nome in set(citados) - set(bons):
        novo = re.sub(rf"\s*[,;]?\s*`?{re.escape(nome)}`?", "", novo, count=0)
    novo = re.sub(r":\s*[,;]\s*", ": ", novo)
    return corpo + novo


# Uma linha que começa por "Fonte:" (com ou sem negrito, marcador de lista ou citação).
_LINHA_DE_FONTE = re.compile(r"(?:^|\n)[ \t]*(?:[>*_-]+[ \t]*)*Fontes?[ \t]*(?:\*\*|__|\*|_)?[ \t]*:", re.IGNORECASE)


def ate_a_fonte(parcial: str) -> str:
    """O pedaço do texto ao vivo que pode ir para a tela: nada a partir da primeira linha "Fonte:", e a última
    linha (ainda incompleta) só se não puder estar começando um "Fonte:". O resto sai no fim, já conferido
    (``tools._fechar_com_a_fonte``)."""
    achado = _LINHA_DE_FONTE.search(parcial)
    if achado:
        return parcial[: achado.start()]
    corte = parcial.rfind("\n")
    ultima = parcial[corte + 1 :]
    nucleo = ultima.lstrip(" \t>*_-").lower()
    if nucleo == "" or "fontes".startswith(nucleo[:6]) and len(nucleo) <= 8 or nucleo.startswith("fonte"):
        return parcial[: corte + 1] if corte >= 0 else ""
    return parcial

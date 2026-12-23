"""Confere se cada número da resposta está no material que o parceiro leu no turno.

Material do turno: tudo o que foi ao modelo (alma, trechos da busca, resultado das ferramentas, pergunta, conversa).
Número conferível: reais, percentual, decimal, milhar e posição (R$ 13.082; 85%; 6,1; 14.873; 63º). Ficam de fora
ano, link, linha "Fonte:", número de lei, artigo ou meta, código Inep ou IBGE e inteiro de 0 a 20 sem unidade.

A comparação é pelo valor como foi escrito ("1,3 mi" = "1,3 milhão" = "1,3"), aceitando arredondamento de um número
do material para menos casas (297,9 → 298) e soma ou diferença de dois números da resposta que têm fonte.

Quando a frase cita outra rede de Alagoas, o número precisa estar numa linha do material que cite uma das redes da
frase (a linha vale junto com o título acima dela). Assim o Ideb de Satuba não vira o de Craíbas.

Sem dependência do DeepTutor: recebe texto, devolve o resultado.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
import re
import unicodedata
from typing import Iterable

# Número em português: milhar com ponto, decimal com vírgula; sinal opcional.
_NUMERO = re.compile(r"(?<![\w.,/])[+\-−]?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?(?![\d]|\.\d|,\d)")
_DEPOIS = re.compile(r"\s*(%|º|ª|°|mi\b|milh[õo]es\b|milh[ãa]o\b|bi\b|bilh[õo]es\b|bilh[ãa]o\b|mil\b)", re.IGNORECASE)
_LINK_MD = re.compile(r"\]\([^)]*\)")
_URL = re.compile(r"https?://\S+")
_FONTE = re.compile(r"^\s*(?:\*\*)?fontes?\s*:.*$", re.IGNORECASE | re.MULTILINE)
# "Lei 15.388/2026", "art. 34", "Meta 7", "metas 5, 10 e 13", "nº 1.234", "Decreto 4.567".
_REFERENCIA = re.compile(
    r"\b(?:leis?|art(?:igos?|s)?\.?|metas?|decretos?|portarias?|resolu[çc][ãa]o|n[º°]\.?)\s+\d[\d.,/º°]*"
    r"(?:(?:\s*,\s*|\s+(?:e|a)\s+)\d[\d./º°]*)*",
    re.IGNORECASE,
)
_DATA_LEI = re.compile(r"\d[\d.]*/\d{2,4}")
_DATA = re.compile(r"\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b")
_FRASE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ\-•*(\[])|\n+")
# "R$ 877 de Craíbas", "85% em Murici": o nome logo depois do número é o dono.
_DEPOIS_DO_NUMERO = re.compile(r"\s*(?:%|º|ª|°|mi\b|milh\w+|bi\b|bilh\w+|mil\b)?(?:\s+por aluno)?\s+(?:d[aeo]s?|em|para)\s+$")
_TITULO = re.compile(r"^\s*(?:#{1,6}\s|\[[^\]]*›)")
SOMA_COM = (Decimal(100),)  # "14,9 pontos abaixo da universalização" = 100 − 85,1


def _sem_acento(texto: str) -> str:
    """Tira acentos sem mudar o tamanho do texto (as posições continuam valendo)."""
    saida = []
    for c in texto:
        base = "".join(x for x in unicodedata.normalize("NFD", c) if unicodedata.category(x) != "Mn")
        saida.append(base[:1] or " ")
    return "".join(saida)


class Redes:
    """Acha nomes de rede num texto. Nome que é palavra comum (Pilar, Roteiro) só conta com inicial maiúscula."""

    def __init__(self, nomes: Iterable[str], ambiguos: Iterable[str] = (), apelidos: dict[str, str] | None = None):
        amb = {_sem_acento(a).lower() for a in ambiguos}
        self._por_chave = {_sem_acento(n).lower(): n for n in nomes}
        for apelido, nome in (apelidos or {}).items():
            self._por_chave[_sem_acento(apelido).lower()] = nome
        comuns = sorted((k for k in self._por_chave if k not in amb), key=len, reverse=True)
        raros = sorted((k for k in self._por_chave if k in amb), key=len, reverse=True)
        self._comuns = re.compile(r"(?<!\w)(" + "|".join(map(re.escape, comuns)) + r")(?!\w)", re.IGNORECASE) if comuns else None
        self._raros = (
            re.compile(r"(?<!\w)(" + "|".join(re.escape(_sem_acento(self._por_chave[k])) for k in raros) + r")(?!\w)")
            if raros else None
        )

    def achar(self, texto: str) -> list[tuple[int, str]]:
        """(posição, nome) de cada rede citada, na ordem do texto."""
        base = _sem_acento(texto)
        achados = []
        for rx in (self._comuns, self._raros):
            if rx is None:
                continue
            for m in rx.finditer(base):
                achados.append((m.start(), m.end(), self._por_chave[m.group(1).lower()]))
        # "Anadia" dentro de "Limoeiro de Anadia" não conta: fica o nome mais longo
        achados.sort(key=lambda a: (a[0], -(a[1] - a[0])))
        saida: list[tuple[int, str]] = []
        fim = -1
        for ini, f, nome in achados:
            if ini >= fim:
                saida.append((ini, nome))
                fim = f
        return saida

    def nomes(self, texto: str) -> list[str]:
        vistos: list[str] = []
        for _, nome in self.achar(texto):
            if nome not in vistos:
                vistos.append(nome)
        return vistos


def _fora_de_parenteses(texto: str, fim: int) -> list[bool]:
    """Para cada posição até ``fim``: True se está fora de parênteses fechados antes de ``fim``."""
    fora = [True] * fim
    pilha: list[int] = []
    for i, c in enumerate(texto[:fim]):
        if c == "(":
            pilha.append(i)
        elif c == ")" and pilha:
            inicio = pilha.pop()
            for j in range(inicio, i + 1):
                fora[j] = False
    return fora


def dono(texto: str, pos: int, redes: Redes, *, titulo: str = "", prosa: bool = False) -> str | None:
    """De qual rede é o número que começa em ``pos``.

    1. Nome dentro do parêntese aberto antes do número: "(Craíbas: 5,9)" → Craíbas.
    2. Nome mais perto antes do número na mesma oração (entre ";" e ":" fora de parênteses), fora de parênteses
       fechados: "...: Flexeiras está à frente, com 108%" → Flexeiras.
    3. Na base (linha de ficha): o primeiro nome da linha, depois o do título acima dela.
       "Satuba, comparada com Craíbas (...): Ideb 6,7" → Satuba.
       Na resposta (``prosa``): o nome mais perto antes do número na frase, depois o primeiro da frase.
    Sem nome nenhum: None.
    """
    achados = redes.achar(texto)
    abertura = texto.rfind("(", 0, pos)
    if abertura >= 0 and ")" not in texto[abertura:pos]:
        dentro = [n for p, n in achados if abertura < p < pos]
        if dentro:
            return dentro[-1]
        # "São Miguel dos Campos (78%)": o nome logo antes do parêntese
        antes = [(p, n) for p, n in achados if p < abertura]
        if antes and not texto[antes[-1][0]:abertura].strip()[len(_sem_acento(antes[-1][1])):].strip():
            return antes[-1][1]
    fora = _fora_de_parenteses(texto, pos)
    inicio = 0
    for i in range(pos):
        if fora[i] and texto[i] in ";:":
            inicio = i + 1
    if prosa:
        fim = _NUMERO.match(texto, pos)
        if fim:
            depois = [(p, n) for p, n in achados if fim.end() <= p <= fim.end() + 25]
            if depois and _DEPOIS_DO_NUMERO.match(texto[fim.end():depois[0][0]]):
                return depois[0][1]
    na_oracao = [n for p, n in achados if inicio <= p < pos and fora[p]]
    if na_oracao:
        # na resposta, o nome mais perto; na linha da ficha, o primeiro da oração
        return na_oracao[-1] if prosa else na_oracao[0]
    if prosa:
        # na resposta, só nome citado antes do número; "Alagoas" não é dono (é o estado, não uma rede)
        antes = [n for p, n in achados if p < pos and fora[p]]
        return antes[-1] if antes else None
    if achados:
        return achados[0][1]
    no_titulo = redes.achar(titulo)
    return no_titulo[0][1] if no_titulo else None


@dataclass(frozen=True)
class Numero:
    valor: Decimal
    bruto: str
    casas: int
    unidade: str  # "", "%", "º", "R$", "mi"...
    frase: str
    pos: int = 0  # onde o número começa na frase


@dataclass
class SemFonte:
    bruto: str
    frase: str
    motivo: str  # "nao_esta" | "outra_rede"
    redes: tuple[str, ...] = ()


@dataclass
class Resultado:
    conferidos: int = 0
    sem_fonte: list[SemFonte] = field(default_factory=list)

    def resumo(self) -> dict:
        return {
            "conferidos": self.conferidos,
            "sem_fonte": [
                {"numero": s.bruto, "motivo": s.motivo, "redes": list(s.redes), "frase": s.frase[:240]}
                for s in self.sem_fonte
            ],
        }


def _valor(inteira: str, decimal: str | None) -> tuple[Decimal, int]:
    texto = inteira.replace(".", "") + ("." + decimal if decimal else "")
    return Decimal(texto), len(decimal or "")


def _limpar(texto: str) -> str:
    texto = _LINK_MD.sub("]", texto)
    texto = _URL.sub(" ", texto)
    texto = _FONTE.sub(" ", texto)
    texto = _REFERENCIA.sub(" ", texto)
    texto = _DATA_LEI.sub(" ", texto)
    return _DATA.sub(" ", texto)


def _numeros_do_trecho(trecho: str, frase: str, *, filtrar: bool) -> list[Numero]:
    saida = []
    for m in _NUMERO.finditer(trecho):
        valor, casas = _valor(m.group(1), m.group(2))
        resto = _DEPOIS.match(trecho, m.end())
        unidade = resto.group(1).lower() if resto else ""
        if trecho[max(0, m.start() - 4):m.start()].rstrip().endswith("R$"):
            unidade = unidade or "R$"
        if filtrar:
            separado = "." in m.group(1)
            if casas == 0 and not separado and unidade not in ("%", "r$", "R$", "mi", "mil", "bi") and (
                valor <= 20 or 1990 <= valor <= 2040 or valor >= 1_000_000
            ):
                continue
            if unidade in ("º", "ª", "°") and valor <= 20:
                continue
        saida.append(Numero(valor, m.group(0).strip(), casas, unidade, frase, m.start()))
    return saida


def extrair(texto: str) -> list[Numero]:
    """Os números conferíveis da resposta, cada um com a frase onde está."""
    saida: list[Numero] = []
    for frase in _FRASE.split(_limpar(texto)):
        if frase.strip():
            saida.extend(_numeros_do_trecho(frase, frase, filtrar=True))
    return saida


@dataclass
class Indice:
    valores: set[Decimal]
    arredondados: set[tuple[Decimal, int]]
    lugares: dict[Decimal, list[tuple[str, int, str]]]  # valor -> (linha, posição, título acima)


def _arredondar(valor: Decimal, casas: int) -> Decimal:
    return valor.quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)


def indice(material: str) -> Indice:
    valores: set[Decimal] = set()
    arredondados: set[tuple[Decimal, int]] = set()
    lugares: dict[Decimal, list[tuple[str, int, str]]] = {}
    titulo = ""
    for linha in material.splitlines():
        if not linha.strip():
            continue
        if _TITULO.match(linha):
            titulo = linha.strip()
        acima = "" if titulo == linha.strip() else titulo
        for m in _NUMERO.finditer(linha):
            valor, casas = _valor(m.group(1), m.group(2))
            valores.add(valor)
            for c in range(casas):
                arredondados.add((_arredondar(valor, c), c))
            lugares.setdefault(valor, []).append((linha, m.start(), acima))
    return Indice(valores, arredondados, lugares)


def _esta(numero: Numero, idx: Indice) -> bool:
    return numero.valor in idx.valores or (numero.valor, numero.casas) in idx.arredondados


def _lugares_do_valor(numero: Numero, idx: Indice) -> Iterable[tuple[str, int, str]]:
    yield from idx.lugares.get(numero.valor, ())
    if (numero.valor, numero.casas) in idx.arredondados:
        for valor, lugares in idx.lugares.items():
            if valor != numero.valor and _arredondar(valor, numero.casas) == numero.valor:
                yield from lugares


ESTADO = "Alagoas"  # número do estado (mediana, menor, maior) vale em frase sobre qualquer rede


def conferir(resposta: str, material: str, *, rede: str = "", redes: Redes | None = None) -> Resultado:
    """Confere a resposta contra o material.

    ``rede`` é a rede do parceiro; ``redes`` acha as redes de Alagoas num texto. Com ``redes``, o número da resposta
    que tem dono (a rede citada antes dele na frase) precisa aparecer na base:
    - com o mesmo dono, ou numa linha sem rede, ou como número do estado; ou
    - quando o dono é a rede do parceiro, como número de outra rede citada na resposta ("R$ 1.459 contra R$ 877").
    Diferença entre dois números aceitos da resposta também vale ("0,2 ponto a favor").
    Sem ``redes``, só confere se o número está no material.
    """
    idx = indice(material)
    numeros = extrair(resposta)
    resultado = Resultado(conferidos=len(numeros))
    citadas = set(redes.nomes(resposta)) if redes else set()
    aceitos: list[Decimal] = list(SOMA_COM)
    sem_material: list[Numero] = []
    de_outra_rede: list[tuple[Numero, str]] = []

    for numero in numeros:
        if not _esta(numero, idx):
            sem_material.append(numero)
            continue
        quem = dono(numero.frase, numero.pos, redes, prosa=True) if redes else None
        if quem is not None and quem != ESTADO:
            donos = {dono(linha, pos, redes, titulo=titulo) for linha, pos, titulo in _lugares_do_valor(numero, idx)}
            validos = {quem, None, ESTADO} | (citadas if quem == rede else set())
            if not donos & validos:
                de_outra_rede.append((numero, quem))
                continue
        aceitos.append(numero.valor)

    def diferenca(valor: Decimal) -> bool:
        return any(
            valor == abs(a - b) and valor < min(a, b)
            for i, a in enumerate(aceitos)
            for b in aceitos[i + 1:]
        )

    def soma_ou_diferenca(valor: Decimal) -> bool:
        return any(valor in (a + b, abs(a - b)) for i, a in enumerate(aceitos) for b in aceitos[i + 1:])

    vistos: set[tuple[str, str]] = set()

    def anotar(sem: SemFonte) -> None:
        chave = (sem.bruto, ",".join(sem.redes))
        if chave not in vistos:
            vistos.add(chave)
            resultado.sem_fonte.append(sem)

    for numero, quem in de_outra_rede:
        if not diferenca(numero.valor):
            anotar(SemFonte(numero.bruto, numero.frase.strip(), "outra_rede", (quem,)))
    for numero in sem_material:
        if not soma_ou_diferenca(numero.valor):
            anotar(SemFonte(numero.bruto, numero.frase.strip(), "nao_esta"))
    return resultado


INSTRUCAO = "Estes números da sua resposta não estão nas fontes deste turno"


def instrucao(resultado: Resultado) -> str:
    """A mensagem da segunda chance."""
    itens = []
    for s in resultado.sem_fonte:
        motivo = (
            f"na base este número não é de {', '.join(s.redes)}"
            if s.motivo == "outra_rede"
            else "não aparece na base"
        )
        itens.append(f'- {s.bruto} ({motivo}). Frase: "{s.frase[:200]}"')
    return (
        f"{INSTRUCAO}:\n" + "\n".join(itens) + "\n\nReescreva a resposta inteira para o gestor: troque cada um pelo "
        "número da base, tire o número ou diga que não encontrou. Número de outra rede só com o trecho dessa rede. "
        "Não comente a troca."
    )


def aviso(resultado: Resultado) -> str:
    """O aviso no fim da resposta quando a segunda chance ainda tem número sem fonte."""
    itens = []
    for s in resultado.sem_fonte:
        itens.append(f"{s.bruto} ({', '.join(s.redes)})" if s.redes else s.bruto)
    return f"Não achei na base: {'; '.join(itens)}. Confira antes de usar."

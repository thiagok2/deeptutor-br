"""Cobertura de questões por descritor (spec 20261228-1400-cobertura-de-questoes, D1–D3, D7). Sem IA.

Para um ano e componente: lê os descritores da base (não só os que têm questão), agrupa as questões quase iguais e diz
quantas distintas há, quais níveis cobrem e quanto falta para a meta. O banco só é lido.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
from typing import Iterable

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.banco_questoes.multiplicador import SIMILARIDADE_MAXIMA, _corpo
from difflib import SequenceMatcher

RAIZ = Path(__file__).resolve().parents[3]
BASE = RAIZ / "especialistas" / "base"
QUINZENAS = RAIZ / "deeptutor" / "edutrilha" / "quinzena" / "dados"
EXTERNAS = RAIZ / "livros" / "questoes-externas"
NIVEIS = RAIZ / "especialistas" / "questoes" / "cobertura" / "niveis.json"

ANOS_DE_PROVA = (5, 9)
ANOS_LEVES = (3, 4, 6, 7, 8)
META_PROVA = 8
META_LEVE_QUINZENA = 8
META_LEVE_DEMAIS = 5
NIVEIS_LEVES = (1, 2, 3)


# ---------------------------------------------------------------- base


def numero_do_ano(ano_avaliado: str) -> int:
    achado = re.match(r"\s*(\d{1,2})", ano_avaliado)
    if not achado:
        raise ValueError(f"ano sem número: {ano_avaliado!r}")
    return int(achado.group(1))


def _pasta_base(componente: str, n: int) -> Path:
    if n in ANOS_DE_PROVA:
        return BASE / (f"matematica-{n}ano" if componente == "MT" else f"lingua-portuguesa-{n}ano")
    return BASE / f"{componente.lower()}-{n}ano"


def descritores_da_base(componente: str, ano_avaliado: str) -> dict[str, str]:
    """Código → texto, na ordem da base. Prova: linhas ``- **Dnn**:`` da parte 02. Leves: tabela da parte 01."""
    n = numero_do_ano(ano_avaliado)
    pasta = _pasta_base(componente, n)
    saida: dict[str, str] = {}
    if n in ANOS_DE_PROVA:
        (arq,) = pasta.glob("*-02-*.md")
        for m in re.finditer(r"^\s*-\s*\*\*(D\d+[A-Z]?)\*\*:\s*(.+)$", arq.read_text(encoding="utf-8"), re.M):
            saida.setdefault(m.group(1), m.group(2).strip())
    else:
        (arq,) = pasta.glob("*-01-*.md")
        for m in re.finditer(r"^\|\s*(EF\d{2}[A-Z]{2}\d{2})\s*\|\s*([^|]+)\|", arq.read_text(encoding="utf-8"), re.M):
            saida.setdefault(m.group(1), m.group(2).strip())
    if not saida:
        raise ValueError(f"nenhum descritor achado em {arq}")
    return saida


def habilidades_das_quinzenas(componente: str, ano_avaliado: str) -> list[str]:
    """Códigos BNCC citados nas quinzenas do ano leve (vazio nos anos de prova)."""
    n = numero_do_ano(ano_avaliado)
    arq = QUINZENAS / f"{componente.lower()}-{n}ano.json"
    if n in ANOS_DE_PROVA or not arq.exists():
        return []
    dados = json.loads(arq.read_text(encoding="utf-8"))
    vistos: dict[str, None] = {}
    for q in dados.get("quinzenas", []):
        for c in re.findall(r"EF\d{2}[A-Z]{2}\d{2}", str(q.get("habilidade", ""))):
            vistos.setdefault(c, None)
    return list(vistos)


def niveis_do_mapa(componente: str, ano_avaliado: str, caminho: Path = NIVEIS) -> dict[str, dict]:
    if not caminho.exists():
        return {}
    return json.loads(caminho.read_text(encoding="utf-8")).get(f"{componente}|{ano_avaliado}", {})


def externas(componente: str, ano_avaliado: str, pasta: Path = EXTERNAS) -> list[Questao]:
    """Questões externas aprovadas (D6): ``livros/questoes-externas/<comp>-<n>ano/*.json``."""
    d = pasta / f"{componente.lower()}-{numero_do_ano(ano_avaliado)}ano"
    saida = []
    for arq in sorted(d.glob("*.json")) if d.exists() else []:
        v = json.loads(arq.read_text(encoding="utf-8"))
        saida.append(Questao(
            id=v["id"], origem="EXTERNA", componente=componente, ano_avaliado=ano_avaliado,
            descritor_codigo=v["descritor_codigo"], nivel=v.get("nivel"), bloom=v.get("bloom"),
            texto_base=v.get("texto_base"), enunciado=v["enunciado"], alternativas=v["alternativas"],
            gabarito=v["gabarito"], figura_svg=v.get("figura_svg"), figura_descricao=v.get("figura_descricao"),
        ))
    return saida


# ---------------------------------------------------------------- níveis-alvo (D2)


def niveis_alvo(faixa: Iterable[int], comum: int | None, n: int = META_PROVA) -> list[int]:
    """Os ``n`` níveis que as questões do descritor devem ter, do mais baixo ao mais alto, com ao menos um no comum.

    Faixa com mais de ``n`` níveis: saltos regulares, sempre com o primeiro, o último e o comum. Com menos: um em cada
    nível e o resto no comum e nos vizinhos imediatos dele, alternando (comum, abaixo, acima, comum...).
    """
    f = sorted(set(faixa))
    if not f:
        return []
    if comum not in f:
        comum = f[len(f) // 2]
    if len(f) >= n:
        escolhidos = {f[0], f[-1], comum}
        passo = (len(f) - 1) / (n - 1)
        for i in range(n):
            if len(escolhidos) >= n:
                break
            escolhidos.add(f[round(i * passo)])
        resto = [x for x in f if x not in escolhidos]
        while len(escolhidos) < n and resto:
            escolhidos.add(resto.pop(len(resto) // 2))
        return sorted(escolhidos)
    alvo = list(f)
    i = f.index(comum)
    ordem = [comum] + [f[j] for j in (i - 1, i + 1) if 0 <= j < len(f)]
    k = 0
    while len(alvo) < n:
        alvo.append(ordem[k % len(ordem)])
        k += 1
    return sorted(alvo)


# ---------------------------------------------------------------- distintas (D1, D7)


def _parecidas(a: str, b: str) -> bool:
    m = SequenceMatcher(None, a, b)
    return m.real_quick_ratio() > SIMILARIDADE_MAXIMA and m.quick_ratio() > SIMILARIDADE_MAXIMA and m.ratio() > SIMILARIDADE_MAXIMA


def agrupar(questoes: list[Questao], *, variante_com_semente: bool = False) -> list[list[Questao]]:
    """Grupos de quase iguais: similaridade > limite do portão. A variante que passou no portão conta como distinta
    (decisão do Thiago, 28/12); com ``variante_com_semente``, volta a juntar variante e semente no mesmo nível."""
    pai = list(range(len(questoes)))

    def raiz(i: int) -> int:
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i

    def unir(i: int, j: int) -> None:
        a, b = raiz(i), raiz(j)
        if a != b:
            pai[max(a, b)] = min(a, b)

    corpos = [_corpo(q.texto_base, q.enunciado, q.alternativas, q.figura_descricao) for q in questoes]
    pos = {q.id: i for i, q in enumerate(questoes)}
    for i, q in enumerate(questoes):
        j = pos.get(q.semente_id or "") if variante_com_semente else None
        if j is not None and questoes[j].nivel == q.nivel:
            unir(i, j)
    for i in range(len(questoes)):
        for j in range(i + 1, len(questoes)):
            if raiz(i) != raiz(j) and _parecidas(corpos[i], corpos[j]):
                unir(i, j)
    grupos: dict[int, list[Questao]] = {}
    for i, q in enumerate(questoes):
        grupos.setdefault(raiz(i), []).append(q)
    ordem_origem = {"EDUTRILHA": 0, "EXTERNA": 1, "TUTOR_NOVO": 2, "TUTOR_VARIANTE": 3}
    return [sorted(g, key=lambda q: (ordem_origem.get(q.origem, 9), q.id)) for g in grupos.values()]


# ---------------------------------------------------------------- relatório


@dataclass
class Linha:
    codigo: str
    texto: str
    total: int = 0
    distintas: int = 0
    com_figura: int = 0
    niveis: dict[int, int] = field(default_factory=dict)  # nível → distintas (pelo representante do grupo)
    meta: int = META_PROVA
    alvo: list[int] = field(default_factory=list)
    faltam_niveis: dict[int, int] = field(default_factory=dict)
    faltam: int = 0
    pede_figura: bool | None = None
    na_quinzena: bool = False
    repetidas: list[list[str]] = field(default_factory=list)  # grupos com mais de uma questão que não são variante+semente


def _faltas(meta: int, alvo: list[int], niveis: Counter, distintas: int) -> tuple[dict[int, int], int]:
    falta_nivel = {k: v for k, v in (Counter(alvo) - niveis).items() if v > 0}
    return dict(sorted(falta_nivel.items())), max(meta - distintas, sum(falta_nivel.values()))


def relatorio(
    componente: str, ano_avaliado: str, questoes: list[Questao], *, mapa: dict[str, dict] | None = None,
    variante_com_semente: bool = False,
) -> tuple[list[Linha], list[str]]:
    """Uma linha por descritor da base. Devolve também os códigos que têm questão no banco mas não estão na base."""
    n = numero_do_ano(ano_avaliado)
    base = descritores_da_base(componente, ano_avaliado)
    quinzena = set(habilidades_das_quinzenas(componente, ano_avaliado))
    mapa = mapa if mapa is not None else niveis_do_mapa(componente, ano_avaliado)
    por_codigo: dict[str, list[Questao]] = {}
    for q in questoes:
        por_codigo.setdefault(q.descritor_codigo, []).append(q)
    linhas = []
    for codigo, texto in base.items():
        qs = por_codigo.get(codigo, [])
        grupos = agrupar(qs, variante_com_semente=variante_com_semente)
        rep = [g[0] for g in grupos]
        niveis = Counter(q.nivel for q in rep if q.nivel is not None)
        ln = Linha(codigo=codigo, texto=texto, total=len(qs), distintas=len(grupos),
                   com_figura=sum(1 for g in grupos if any(q.figura_svg for q in g)), niveis=dict(sorted(niveis.items())))
        ln.repetidas = [[q.id for q in g] for g in grupos
                        if len(g) > 1 and any(q.semente_id != g[0].id for q in g[1:])]
        if n in ANOS_DE_PROVA:
            info = mapa.get(codigo) or {}
            ln.meta = META_PROVA
            ln.alvo = niveis_alvo(info.get("niveis", []), info.get("comum"))
            ln.pede_figura = info.get("figura")
        else:
            ln.na_quinzena = codigo in quinzena
            ln.meta = META_LEVE_QUINZENA if ln.na_quinzena else META_LEVE_DEMAIS
            por_nivel = 2 if ln.na_quinzena else 1
            ln.alvo = [x for x in NIVEIS_LEVES for _ in range(por_nivel)]
        ln.faltam_niveis, ln.faltam = _faltas(ln.meta, ln.alvo, niveis, ln.distintas)
        linhas.append(ln)
    fora = sorted(set(por_codigo) - set(base))
    return linhas, fora


def texto_md(componente: str, ano_avaliado: str, linhas: list[Linha], fora: list[str], sem_mapa: bool) -> str:
    abaixo = [ln for ln in linhas if ln.faltam > 0]
    zero = [ln.codigo for ln in linhas if ln.distintas == 0]
    out = [
        f"# Cobertura de questões: {componente} {ano_avaliado}",
        "",
        "Gerado por `scripts/cobertura_questoes.py` (spec 20261228-1400). Distintas = grupos de quase iguais "
        f"(similaridade > {SIMILARIDADE_MAXIMA}); variante que passou no portão conta como distinta.",
        "",
        f"- Descritores na base: {len(linhas)}; com questão: {len(linhas) - len(zero)}; sem questão: {len(zero)}"
        + (f" ({' '.join(zero)})" if zero else ""),
        f"- Abaixo da meta: {len(abaixo)}; questões a escrever: **{sum(ln.faltam for ln in linhas)}**",
    ]
    if sem_mapa:
        out.append("- Sem `niveis.json` para este ano: a falta por nível ainda não é calculada (tarefa 3).")
    if fora:
        out.append(f"- No banco, mas fora da base: {' '.join(fora)}")
    out += ["", "| Descritor | Total | Distintas | Com figura | Níveis cobertos | Meta | Faltam | Níveis que faltam |",
            "| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |"]
    for ln in linhas:
        nome = ln.codigo + (" (quinzena)" if ln.na_quinzena else "") + (" (figura)" if ln.pede_figura else "")
        niv = " ".join(f"{k}×{v}" if v > 1 else str(k) for k, v in ln.niveis.items()) or "—"
        fal = " ".join(f"{k}×{v}" if v > 1 else str(k) for k, v in ln.faltam_niveis.items()) or "—"
        out.append(f"| {nome} | {ln.total} | {ln.distintas} | {ln.com_figura} | {niv} | {ln.meta} | {ln.faltam} | {fal} |")
    rep = [(ln.codigo, g) for ln in linhas for g in ln.repetidas]
    if rep:
        out += ["", "## Quase iguais contadas uma vez", ""]
        out += [f"- {c}: {', '.join(g)}" for c, g in rep]
    return "\n".join(out) + "\n"


def para_json(linhas: list[Linha], fora: list[str]) -> dict:
    return {
        "descritores": [ln.__dict__ for ln in linhas],
        "fora_da_base": fora,
        "faltam": sum(ln.faltam for ln in linhas),
    }

"""As quinzenas de cada ano e componente (spec 20261227-1700, D6). Funções puras, testáveis sem banco.

A fonte é o texto da base (``especialistas/base/<pasta>/<PREFIXO>-0N-quinzenas.md``), escrito para o professor ler. O
script ``scripts/montar_quinzenas.py`` gera daqui o JSON que o servidor lê (``quinzena/dados/<pasta>.json``), e um teste
confere que os dois ficam iguais. O JSON mora no pacote porque a pasta ``especialistas/`` não vai para a imagem.

Formato de cada quinzena no texto::

    ## Quinzena 3: Frações no dia a dia
    - Habilidade: EF04MA09. Reconhecer frações unitárias...
    - Precisa de apoio: ...
    - No caminho: ...
    - Avançando: ...
    - Questões: T-4-MT-01, T-4-MT-02

No ano de conteúdo (1º e 2º), no lugar dos três níveis vem ``- Turma: ...`` e não há questões.
"""

from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
from typing import Any

from deeptutor.edutrilha.pratica.anos import numero_do_ano
from deeptutor.edutrilha.pratica.nivel_leve import NOMES_DOS_NIVEIS as _NOMES_LEVE

DADOS = Path(__file__).parent / "dados"
TOTAL = 20
DIAS = 14

# Nomes de tela dos níveis (R4): os mesmos de ``pratica/nivel_leve.py``, mais a turma toda do ano de conteúdo.
NOMES_DOS_NIVEIS: dict[str, str] = {**_NOMES_LEVE, "turma": "Turma toda"}
_CAMPOS: dict[str, str] = {
    "habilidade": "habilidade",
    "precisa de apoio": "apoio",
    "no caminho": "caminho",
    "avançando": "avancando",
    "avancando": "avancando",
    "turma": "turma",
    "turma toda": "turma",
    "questões": "questoes",
    "questoes": "questoes",
}
_TITULO = re.compile(r"^##\s+Quinzena\s+(\d{1,2})\s*[:.\-–—]\s*(.+?)\s*$")
_ITEM = re.compile(r"^[-*]\s+\**([^:*]+?)\**\s*:\s*\**\s*(.*)$")


class FormatoInvalido(ValueError):
    pass


def ler_texto(texto: str) -> list[dict[str, Any]]:
    """As quinzenas do texto da base, na ordem; recusa número repetido, fora de 1..20 ou quinzena sem atividade."""
    quinzenas: list[dict[str, Any]] = []
    atual: dict[str, Any] | None = None
    ultimo: str | None = None
    for linha in texto.splitlines():
        t = linha.rstrip()
        titulo = _TITULO.match(t.strip())
        if titulo:
            atual = {"numero": int(titulo.group(1)), "titulo": titulo.group(2).strip(), "habilidade": "",
                     "atividade_por_nivel": {}, "questoes": []}
            quinzenas.append(atual)
            ultimo = None
            continue
        if t.startswith("## "):  # outra seção: fecha a quinzena
            atual, ultimo = None, None
            continue
        if atual is None:
            continue
        item = _ITEM.match(t.strip())
        if item and item.group(1).strip().lower() in _CAMPOS:
            campo = _CAMPOS[item.group(1).strip().lower()]
            valor = item.group(2).strip()
            if campo == "questoes":
                atual["questoes"] = [q.strip().strip("[]`") for q in re.split(r"[,;]", valor) if q.strip(" -—")]
                atual["questoes"] = [q for q in atual["questoes"] if q]
            elif campo == "habilidade":
                atual["habilidade"] = valor
            else:
                atual["atividade_por_nivel"][campo] = valor
            ultimo = campo
            continue
        if t.startswith("  ") and t.strip() and ultimo and ultimo not in ("questoes",):  # continuação da linha
            if ultimo == "habilidade":
                atual["habilidade"] += " " + t.strip()
            else:
                atual["atividade_por_nivel"][ultimo] += " " + t.strip()
    numeros = [q["numero"] for q in quinzenas]
    if len(set(numeros)) != len(numeros):
        raise FormatoInvalido("Há quinzena com número repetido.")
    for q in quinzenas:
        if not 1 <= q["numero"] <= TOTAL:
            raise FormatoInvalido(f"Quinzena {q['numero']} fora de 1..{TOTAL}.")
        if not q["atividade_por_nivel"]:
            raise FormatoInvalido(f"Quinzena {q['numero']} sem atividade.")
        niveis = set(q["atividade_por_nivel"])
        if niveis != {"turma"} and niveis != {"apoio", "caminho", "avancando"}:
            raise FormatoInvalido(f"Quinzena {q['numero']}: use os três níveis ou só 'Turma'.")
    return sorted(quinzenas, key=lambda q: q["numero"])


def nome_do_arquivo(componente: str, ano_escolar: str | None) -> str | None:
    """("MT", "4º ano") → "mt-4ano"; o mesmo nome da pasta da base."""
    numero = numero_do_ano(ano_escolar)
    if componente not in ("MT", "LP") or not numero:
        return None
    return f"{componente.lower()}-{numero}ano"


def carregar(nome: str, pasta: Path | None = None) -> list[dict[str, Any]] | None:
    caminho = (pasta or DADOS) / f"{nome}.json"
    if not re.fullmatch(r"(mt|lp)-\dano", nome) or not caminho.is_file():
        return None
    return json.loads(caminho.read_text(encoding="utf-8")).get("quinzenas") or None


def inicio_padrao(hoje: date) -> date:
    """Sem ano letivo no EduTrilha: 1º de fevereiro do ano corrente (em janeiro, ainda não começou)."""
    return date(hoje.year, 2, 1)


def indice_da_quinzena(hoje: date, inicio: date | None) -> int:
    """``(hoje − início) // 14``, limitado a 0..19."""
    comeco = inicio or inicio_padrao(hoje)
    return max(0, min(TOTAL - 1, (hoje - comeco).days // DIAS))


def da_vez(quinzenas: list[dict[str, Any]], indice: int) -> dict[str, Any] | None:
    """A quinzena de número ``indice + 1``; se faltar, a última escrita antes dela, ou a primeira."""
    if not quinzenas:
        return None
    alvo = indice + 1
    antes = [q for q in quinzenas if q["numero"] <= alvo]
    return antes[-1] if antes else quinzenas[0]


_NOME_DO_COMPONENTE = {"MT": "Matemática", "LP": "Língua Portuguesa"}


def linha_do_contexto(componente: str, quinzena: dict[str, Any], indice: int) -> str:
    """Uma linha para o bloco do contexto: a quinzena da vez, para o parceiro não depender da busca na base.

    A busca por semelhança não distingue "quinzena 3" de "quinzena 8" (achado de 28/12 nos parceiros leves); com o
    número, o título e o código da habilidade no contexto, o parceiro busca pelo código, que a base acha bem.
    """
    habilidade = str(quinzena.get("habilidade") or "").split(".")[0].strip()
    linha = (f"Sugestão da quinzena ({_NOME_DO_COMPONENTE.get(componente, componente)}, quinzena {quinzena['numero']} "
             f"de {TOTAL}, a da semana de hoje): {quinzena['titulo']}. Habilidade: {habilidade}.")
    questoes = [q for q in quinzena.get("questoes") or [] if q]
    if questoes:
        linha += " Questões do banco: " + ", ".join(questoes) + "."
    return linha


def linhas_do_contexto(ano_escolar: str | None, componentes: list[str], inicio: date | None,
                       hoje: date | None = None) -> list[str]:
    """As linhas da quinzena da vez para cada componente, só no ano leve ou de conteúdo; vazio nos outros anos."""
    from deeptutor.edutrilha.pratica.anos import tipo_do_ano

    if tipo_do_ano(ano_escolar) not in ("leve", "conteudo"):
        return []
    indice = indice_da_quinzena(hoje or date.today(), inicio)
    linhas = []
    for componente in componentes:
        nome = nome_do_arquivo(componente, ano_escolar)
        quinzenas = carregar(nome) if nome else None
        quinzena = da_vez(quinzenas or [], indice)
        if quinzena:
            linhas.append(linha_do_contexto(componente, quinzena, indice))
    return linhas

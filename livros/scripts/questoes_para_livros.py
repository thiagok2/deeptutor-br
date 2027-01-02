"""Questões para os livros do professor (spec 20261228-0851-acervo-dos-livros, design D5, D5a e D5b).

Escolhe as melhores questões de cada descritor, venham de onde vierem (banco do Tutor ou questões externas), pelos
critérios de ``livros/selecao.json``, e aplica as figuras de ``livros/figuras/``.

Uso (na raiz do deeptutor-br):
    .venv/bin/python livros/scripts/questoes_para_livros.py relatorio --ano "9º ano" --componente MT
    .venv/bin/python livros/scripts/questoes_para_livros.py base --ano "9º ano" --componente MT
    .venv/bin/python livros/scripts/questoes_para_livros.py livro --ano "9º ano" --componente MT

Regras: só lê o Postgres (``tutor.questoes``); nunca chama LLM; figura só do banco ou da pasta.
"""

from __future__ import annotations

import argparse
import difflib
import json
import math
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from deeptutor.edutrilha.banco_questoes.modelo import Questao  # noqa: E402

LIVROS = RAIZ / "livros"
SELECAO = LIVROS / "selecao.json"
GERADO = LIVROS / "gerado"
PRIORIDADE = ("EDUTRILHA", "EXTERNA", "TUTOR_NOVO", "TUTOR_VARIANTE")  # a mesma ordem de selecao.json
LETRAS = "ABCDEFGH"


# ── Modelo ──────────────────────────────────────────────────────────────────


@dataclass
class Item:
    """Uma questão candidata ao livro: a questão e o que o livro precisa saber dela."""

    q: Questao
    usos: int = 0
    fonte: str = ""  # só para EXTERNA
    licenca: str = ""
    figura: str | None = None  # SVG final (banco ou pasta); PNG da pasta vira SVG com a imagem embutida
    figura_origem: str = ""  # "banco" | "pasta" | ""

    @property
    def nivel(self) -> int:
        return self.q.nivel if self.q.nivel is not None else 99

    @property
    def prioridade(self) -> int:
        return PRIORIDADE.index(self.q.origem) if self.q.origem in PRIORIDADE else len(PRIORIDADE)

    def pergunta_comparavel(self) -> str:
        """Enunciado e alternativas, normalizados: o que distingue uma questão de outra."""
        return _normalizar(self.q.enunciado + " | " + " | ".join(self.q.alternativas))

    def texto_base_comparavel(self) -> str:
        return _normalizar(self.q.texto_base or "")


def _normalizar(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip().lower()


@dataclass
class Escolha:
    descritor: str
    escolhidas: list[Item] = field(default_factory=list)
    descartes: dict[str, list[str]] = field(default_factory=dict)  # motivo → ids

    def descartar(self, motivo: str, item: Item) -> None:
        self.descartes.setdefault(motivo, []).append(item.q.id)


# ── Configuração e leitura ──────────────────────────────────────────────────


def carregar_selecao(caminho: Path = SELECAO) -> dict[str, Any]:
    return json.loads(caminho.read_text(encoding="utf-8"))


def pasta_do_ano(componente: str, ano: str) -> str:
    """("MT", "9º ano") → "mt-9ano"."""
    numero = re.sub(r"\D", "", ano)
    return f"{componente.lower()}-{numero}ano"


def ordem_do_descritor(codigo: str) -> tuple[int, str]:
    m = re.match(r"D(\d+)", codigo or "")
    return (int(m.group(1)) if m else 9999, codigo)


def ler_banco(componente: str, ano: str) -> list[Item]:
    """Todas as questões do banco para o componente e o ano, sem as removidas. Só leitura."""
    from deeptutor.edutrilha.banco_questoes import repositorio

    colunas = repositorio._COLUNAS + ["usos"]
    with repositorio._cursor() as cur:
        cur.execute(
            f"select {', '.join(colunas)} from tutor.questoes "
            "where componente = %s and ano_avaliado = %s and removido_em is null",
            [componente, ano],
        )
        linhas = cur.fetchall()
    itens = []
    for linha in linhas:
        usos = linha[-1] or 0
        q = repositorio._para_questao(linha[:-1])
        itens.append(Item(q=q, usos=usos))
    return itens


def ler_externas(componente: str, ano: str, cfg: dict[str, Any]) -> tuple[list[Item], list[str]]:
    """Questões de ``livros/questoes-externas/<comp>-<ano>/*.json``. Devolve (itens, avisos)."""
    origem = cfg["origens"].get("EXTERNA", {})
    if not origem.get("aceita"):
        return [], []
    pasta = RAIZ / origem.get("pasta", "livros/questoes-externas") / pasta_do_ano(componente, ano)
    itens, avisos = [], []
    for arq in sorted(pasta.glob("*.json")) if pasta.exists() else []:
        try:
            d = json.loads(arq.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            avisos.append(f"{arq.name}: JSON inválido ({exc})")
            continue
        faltam = [c for c in origem.get("exige_campos", []) if not str(d.get(c) or "").strip()]
        if faltam:
            avisos.append(f"{arq.name}: recusada, falta {', '.join(faltam)}")
            continue
        q = Questao(
            id=str(d["id"]),
            origem="EXTERNA",
            componente=componente,
            ano_avaliado=ano,
            descritor_codigo=str(d["descritor_codigo"]),
            enunciado=str(d["enunciado"]),
            alternativas=list(d["alternativas"]),
            gabarito=str(d["gabarito"]).strip().upper(),
            nivel=d.get("nivel"),
            bloom=d.get("bloom"),
            texto_base=d.get("texto_base"),
            nota_pedagogica=d.get("nota_pedagogica"),
            figura_svg=None,
            figura_descricao=d.get("figura_descricao"),
        )
        itens.append(Item(q=q, fonte=str(d["fonte"]), licenca=str(d["licenca"])))
    return itens, avisos


def aplicar_figuras(itens: list[Item], componente: str, ano: str, cfg: dict[str, Any]) -> None:
    """Figura da pasta ganha da do banco. Nunca gera figura."""
    pasta = RAIZ / cfg["figuras"]["pasta"] / pasta_do_ano(componente, ano)
    for it in itens:
        svg = pasta / f"{it.q.id}.svg"
        png = pasta / f"{it.q.id}.png"
        if svg.exists():
            it.figura, it.figura_origem = svg.read_text(encoding="utf-8"), "pasta"
        elif png.exists():
            it.figura, it.figura_origem = png_em_svg(png.read_bytes()), "pasta"
        elif it.q.figura_svg:
            it.figura, it.figura_origem = it.q.figura_svg, "banco"


def png_em_svg(dados: bytes) -> str:
    """Embute um PNG num SVG (o saneamento do livro aceita href ``data:image/``)."""
    import base64
    import struct

    largura, altura = 800, 600
    if dados[:8] == b"\x89PNG\r\n\x1a\n" and len(dados) >= 24:
        largura, altura = struct.unpack(">II", dados[16:24])
    b64 = base64.b64encode(dados).decode("ascii")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}">'
        f'<image href="data:image/png;base64,{b64}" width="{largura}" height="{altura}"/></svg>'
    )


# ── Regras ──────────────────────────────────────────────────────────────────


def portao_aprovado(q: Questao) -> bool:
    """O portão gravado no banco aprova a questão (critérios de ``portao_aprovado`` em selecao.json)."""
    p = q.portao or {}
    resolver = p.get("resolver") or {}
    fidelidade = p.get("fidelidade") or {}
    resposta = str(resolver.get("resposta") or "").strip().upper()
    return (
        resolver.get("ambiguo") is False
        and resposta == q.gabarito.strip().upper()
        and not resolver.get("outras_corretas")
        and fidelidade.get("mesmo_descritor") is True
        and fidelidade.get("distratores_ok") is True
    )


def similaridade(a: str, b: str) -> float:
    m = difflib.SequenceMatcher(None, a, b, autojunk=False)
    if m.real_quick_ratio() < 0.5:
        return 0.0
    return m.ratio()


def filtrar(itens: list[Item], cfg: dict[str, Any], escolha: Escolha) -> list[Item]:
    """Tira as recusadas pela origem, pelo portão, pela situação e as repetidas. Mantém a de maior prioridade."""
    origens = cfg["origens"]
    aposentadas = set(cfg["descarte"].get("situacao_revisao", []))
    limite = float(cfg["descarte"]["repetidas"]["similaridade_minima"])
    validas = []
    for it in itens:
        conf = origens.get(it.q.origem, {})
        if not conf.get("aceita"):
            escolha.descartar("origem não aceita", it)
        elif it.q.situacao_revisao in aposentadas:
            escolha.descartar("aposentada", it)
        elif conf.get("exige_portao") and not portao_aprovado(it.q):
            escolha.descartar("portão não aprovado", it)
        else:
            validas.append(it)
    validas.sort(key=lambda it: (it.prioridade, it.usos, it.q.id))
    # Repetida = mesma pergunta (enunciado e alternativas) sobre o mesmo texto-base. Em LP, várias questões diferentes
    # usam o mesmo texto-base; por isso o texto-base sozinho nunca torna duas questões iguais.
    unicas: list[Item] = []
    for it in validas:
        pergunta, base = it.pergunta_comparavel(), it.texto_base_comparavel()
        repetida = any(
            similaridade(pergunta, u.pergunta_comparavel()) >= limite
            and (base == u.texto_base_comparavel() or similaridade(base, u.texto_base_comparavel()) >= limite)
            for u in unicas
        )
        if repetida:
            escolha.descartar("repetida", it)
            continue
        unicas.append(it)
    return unicas


def variante_repete_semente(it: Item, escolhidas: list[Item], cfg: dict[str, Any]) -> bool:
    if it.q.origem != "TUTOR_VARIANTE" or not it.q.semente_id:
        return False
    semente = next((e for e in escolhidas if e.q.id == it.q.semente_id), None)
    if semente is None:
        return False
    sim = float((it.q.portao or {}).get("sim_semente") or 0.0)
    maximo = float(cfg["descarte"]["variante_junto_da_semente"]["sim_semente_maxima"])
    return semente.nivel == it.nivel and sim >= maximo


def escolher(descritor: str, itens: list[Item], cfg: dict[str, Any]) -> Escolha:
    """Até ``maximo_por_descritor`` questões: níveis em rodízio, figura quando o descritor pede, depois prioridade."""
    escolha = Escolha(descritor=descritor)
    candidatas = filtrar(itens, cfg, escolha)
    maximo = int(cfg["maximo_por_descritor"])
    alvo = min(maximo, len(candidatas))
    com_figura_disponivel = sum(1 for it in candidatas if it.figura)
    meta_figura = min(math.ceil(alvo / 2), com_figura_disponivel) if com_figura_disponivel else 0

    por_nivel: dict[int, list[Item]] = {}
    for it in candidatas:  # já em ordem de prioridade
        por_nivel.setdefault(it.nivel, []).append(it)
    niveis = sorted(por_nivel)

    escolhidas: list[Item] = []
    relaxar = False  # vira True se uma rodada inteira não achou questão com figura onde precisava
    while len(escolhidas) < alvo and any(por_nivel[n] for n in niveis):
        antes = sum(len(f) for f in por_nivel.values())  # escolher ou descartar tira da fila
        for n in niveis:
            if len(escolhidas) >= alvo:
                break
            fila = por_nivel[n]
            while fila:
                faltam_figuras = meta_figura - sum(1 for e in escolhidas if e.figura)
                vagas = alvo - len(escolhidas)
                # Se as vagas que sobram são só para cumprir a meta de figura, prefere questão com figura.
                precisa_figura = faltam_figuras >= vagas and not relaxar
                idx = next((i for i, it in enumerate(fila) if it.figura), None) if precisa_figura else 0
                if idx is None:
                    break
                it = fila.pop(idx)
                if variante_repete_semente(it, escolhidas, cfg):
                    escolha.descartar("variante igual à semente", it)
                    continue
                escolhidas.append(it)
                break
        if sum(len(f) for f in por_nivel.values()) == antes:
            # Nada mudou na rodada (nem escolha nem descarte): sem figura onde precisava. Segue sem a meta.
            if relaxar:
                break
            relaxar = True
    escolha.escolhidas = sorted(escolhidas, key=lambda it: (it.nivel, escolhidas.index(it)))
    return escolha


def selecionar(componente: str, ano: str, cfg: dict[str, Any] | None = None) -> tuple[dict[str, Escolha], list[str]]:
    """Escolha por descritor (em ordem da matriz) e os avisos da leitura."""
    cfg = cfg or carregar_selecao()
    itens = ler_banco(componente, ano)
    externas, avisos = ler_externas(componente, ano, cfg)
    itens += externas
    aplicar_figuras(itens, componente, ano, cfg)
    por_descritor: dict[str, list[Item]] = {}
    for it in itens:
        por_descritor.setdefault(it.q.descritor_codigo, []).append(it)
    resultado = {d: escolher(d, por_descritor[d], cfg) for d in sorted(por_descritor, key=ordem_do_descritor)}
    return resultado, avisos


# ── Relatório ───────────────────────────────────────────────────────────────


def relatorio(componente: str, ano: str) -> Path:
    cfg = carregar_selecao()
    resultado, avisos = selecionar(componente, ano, cfg)
    linhas = [
        f"# Seleção de questões: {componente} {ano}",
        "",
        f"Critérios: `livros/selecao.json` (até {cfg['maximo_por_descritor']} por descritor). Gerado por "
        "`livros/scripts/questoes_para_livros.py relatorio`.",
        "",
        "| Descritor | Escolhidas | EduTrilha | Tutor | Externa | Com figura | Níveis | Descartes |",
        "|---|---|---|---|---|---|---|---|",
    ]
    total = 0
    for d, e in resultado.items():
        orig = [it.q.origem for it in e.escolhidas]
        niveis = sorted({it.nivel for it in e.escolhidas})
        descartes = "; ".join(f"{m}: {len(ids)}" for m, ids in e.descartes.items()) or "—"
        linhas.append(
            f"| {d} | {len(e.escolhidas)} | {orig.count('EDUTRILHA')} | "
            f"{orig.count('TUTOR_NOVO') + orig.count('TUTOR_VARIANTE')} | {orig.count('EXTERNA')} | "
            f"{sum(1 for it in e.escolhidas if it.figura)} | {', '.join('?' if n == 99 else str(n) for n in niveis)} | "
            f"{descartes} |"
        )
        total += len(e.escolhidas)
    linhas += ["", f"Total: {total} questões em {len(resultado)} descritores.", ""]
    if avisos:
        linhas += ["## Avisos", ""] + [f"- {a}" for a in avisos] + [""]
    linhas += ["## Escolhidas por descritor", ""]
    for d, e in resultado.items():
        ids = ", ".join(
            f"{it.q.id} (n{'?' if it.nivel == 99 else it.nivel}{', fig' if it.figura else ''})" for it in e.escolhidas
        )
        linhas.append(f"- **{d}:** {ids}")
    GERADO.mkdir(parents=True, exist_ok=True)
    destino = GERADO / f"selecao-{pasta_do_ano(componente, ano)}.md"
    destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{componente} {ano}: {total} questões em {len(resultado)} descritores → {destino.relative_to(RAIZ)}")
    return destino


# ── Base em .md (D5) ───────────────────────────────────────────────────────

PASTAS_DA_BASE = {"MT": ("matematica-{n}ano", "mt-{n}ano"), "LP": ("lingua-portuguesa-{n}ano", "lp-{n}ano")}
ROTULO_COMPONENTE = {"MT": "Matemática", "LP": "Língua Portuguesa"}


def textos_dos_descritores(componente: str, ano: str) -> dict[str, str]:
    """Descritor → texto, lidos das linhas ``- **Dn**: texto`` da base do componente (especialistas/base)."""
    numero = re.sub(r"\D", "", ano)
    textos: dict[str, str] = {}
    for modelo in PASTAS_DA_BASE[componente]:
        pasta = RAIZ / "especialistas" / "base" / modelo.format(n=numero)
        for arq in sorted(pasta.glob("*.md")) if pasta.exists() else []:
            for m in re.finditer(r"^- \*\*(D\d+)\*\*:\s*(.+)$", arq.read_text(encoding="utf-8"), re.M):
                textos.setdefault(m.group(1), m.group(2).strip())
        if textos:
            break
    return textos


def questao_em_md(it: Item, numero: int, rotulos: dict[str, Any]) -> str:
    q = it.q
    origem = rotulos.get(q.origem, {}).get("rotulo", q.origem)
    nivel = f"nível {q.nivel}" if q.nivel is not None else "nível não informado"
    partes = [f"### Questão {numero} · [{q.id}] · {nivel} · {origem}", ""]
    if q.texto_base:
        partes += ["**Texto-base:**", "", q.texto_base.strip(), ""]
    if it.figura:
        descricao = (q.figura_descricao or "").strip() or "(figura sem descrição)"
        partes += [f"**Figura:** {descricao}", ""]
    partes += [f"**Enunciado:** [{q.id}] {q.enunciado.strip()}", ""]
    partes += [f"{LETRAS[i]}) {alt}" for i, alt in enumerate(q.alternativas)] + [""]
    partes += [f"**Gabarito:** {q.gabarito}", ""]
    if q.nota_pedagogica:
        partes += ["**Resolução comentada:**", "", q.nota_pedagogica.strip(), ""]
    if it.fonte:
        partes += [f"**Fonte:** {it.fonte} ({it.licenca})", ""]
    return "\n".join(partes)


def gerar_base(componente: str, ano: str) -> Path:
    """Um .md por descritor em livros/gerado/questoes-<comp>-<ano>/, refeito do zero."""
    cfg = carregar_selecao()
    resultado, avisos = selecionar(componente, ano, cfg)
    textos = textos_dos_descritores(componente, ano)
    destino = GERADO / f"questoes-{pasta_do_ano(componente, ano)}"
    if destino.exists():
        for velho in destino.glob("*.md"):
            velho.unlink()
    destino.mkdir(parents=True, exist_ok=True)
    rotulo = ROTULO_COMPONENTE[componente]
    gravados = 0
    for d, e in resultado.items():
        if not e.escolhidas:
            continue
        cabeca = [
            f"# {rotulo}, {ano}: questões do descritor {d}",
            "",
            f"**{d}:** {textos.get(d, '(texto do descritor não encontrado na base)')}",
            "",
            f"Questões no estilo da avaliação externa para o professor de {rotulo} do {ano}, com gabarito e resolução "
            "comentada. Copiadas do banco do Tutor sem alteração; o id entre colchetes é o mesmo do banco.",
            "",
        ]
        corpo = [questao_em_md(it, i, cfg["origens"]) for i, it in enumerate(e.escolhidas, start=1)]
        nome = f"D{ordem_do_descritor(d)[0]:02d}.md"
        (destino / nome).write_text("\n".join(cabeca + corpo), encoding="utf-8")
        gravados += 1
    for a in avisos:
        print("aviso:", a)
    print(f"{componente} {ano}: {gravados} arquivos em {destino.relative_to(RAIZ)}")
    return destino


# ── Livro montado (D5a) ────────────────────────────────────────────────────

MARCA = "edutrilha_livro_montado"  # metadado do livro; refazer só apaga livros com a mesma marca


def grupos_dos_descritores(componente: str, ano: str) -> dict[str, str]:
    """Descritor → tema ou grupo da matriz, lidos da base (``### tema`` e ``*grupo*``)."""
    numero = re.sub(r"\D", "", ano)
    grupos: dict[str, str] = {}
    for modelo in PASTAS_DA_BASE[componente]:
        pasta = RAIZ / "especialistas" / "base" / modelo.format(n=numero)
        for arq in sorted(pasta.glob("*-02-*.md")) if pasta.exists() else []:
            tema = grupo = ""
            for linha in arq.read_text(encoding="utf-8").splitlines():
                if linha.startswith("### "):
                    tema, grupo = linha[4:].strip(), ""
                elif re.fullmatch(r"\*[^*].*[^*]\*", linha.strip()):
                    grupo = linha.strip().strip("*").strip()
                else:
                    m = re.match(r"^- \*\*(D\d+)\*\*:", linha)
                    if m:
                        grupos.setdefault(m.group(1), grupo or tema)
        if grupos:
            break
    return grupos


def capitulos_do_esqueleto(caminho: Path) -> list[tuple[str, list[str]]]:
    """Capítulos de tema do esqueleto: linhas ``N. **Título:** D1, D2``. Ordem do esqueleto."""
    capitulos = []
    for m in re.finditer(r"^\d+\.\s+\*\*(.+?):\*\*\s*((?:D\d+(?:,\s*)?)+)", caminho.read_text(encoding="utf-8"), re.M):
        capitulos.append((m.group(1).strip(), re.findall(r"D\d+", m.group(2))))
    return capitulos


def _bloco(tipo, payload: dict[str, Any], **meta: Any):
    from deeptutor.book.models import Block, BlockStatus

    return Block(type=tipo, status=BlockStatus.READY, payload=payload, metadata={MARCA: True, **meta})


def blocos_da_questao(it: Item, rotulos: dict[str, Any]) -> list:
    from deeptutor.book.models import BlockType

    q = it.q
    blocos = []
    if it.figura:
        blocos.append(
            _bloco(
                BlockType.FIGURE,
                {
                    "render_type": "svg",
                    "code": {"language": "svg", "content": it.figura},
                    "description": q.figura_descricao or "",
                    "chart_type": "",
                },
                questao_id=q.id,
                figura_origem=it.figura_origem,
            )
        )
    enunciado = f"**[{q.id}]** " + (f"{q.texto_base.strip()}\n\n" if q.texto_base else "") + q.enunciado.strip()
    origem = rotulos.get(q.origem, {}).get("rotulo", q.origem)
    nivel = f"Nível {q.nivel}" if q.nivel is not None else ""
    blocos.append(
        _bloco(
            BlockType.QUIZ,
            {
                "topic": q.descritor_codigo,
                "questions": [
                    {
                        "question_id": q.id,
                        "question": enunciado,
                        "question_type": "choice",
                        "options": {LETRAS[i]: alt for i, alt in enumerate(q.alternativas)},
                        "correct_answer": q.gabarito,
                        "explanation": q.nota_pedagogica or "",
                        "difficulty": " · ".join(x for x in (nivel, origem) if x),
                    }
                ],
            },
            questao_id=q.id,
            origem=q.origem,
        )
    )
    # A resolução vai só no "Mostrar resposta" do quiz: repetir num destaque dobrava o texto.
    if it.fonte:
        quiz = blocos[-1].payload["questions"][0]
        quiz["explanation"] = (quiz["explanation"] + f"\n\nFonte: {it.fonte} ({it.licenca}).").strip()
    return blocos


def livro_existente(marca: str):
    """O livro já montado com esta marca, ou ``None``."""
    storage = _storage()
    for book_id in storage.list_book_ids():
        book = storage.load_book(book_id)
        if book and (book.metadata or {}).get(MARCA) == marca:
            return book
    return None


def _storage():
    from deeptutor.book.storage import BookStorage
    from deeptutor.multi_user.paths import get_admin_path_service

    return BookStorage(path_service=get_admin_path_service())


def ficha_do_livro(componente: str, ano: str, autor: str = "", revisor: str = "") -> dict[str, str]:
    """Ficha do livro montado (specs/20261228-1540-vitrine-dos-livros, D3): tipo, componente e ano; autor e revisor
    só quando informados (são pessoas, sem padrão)."""
    ficha = {"tipo": "questoes", "componente": componente, "ano": f"{re.sub(r'[^0-9]', '', ano)}º"}
    if autor.strip():
        ficha["autor"] = " ".join(autor.split())
    if revisor.strip():
        ficha["revisor"] = " ".join(revisor.split())
    return ficha


def montar_livro(componente: str, ano: str, autor: str = "", revisor: str = "") -> str:
    """Monta o livro de questões no espaço do admin. Montar de novo troca as páginas e mantém o id, a capa, a ficha e a
    publicação. Devolve o id do livro."""
    from deeptutor.book.models import (
        BlockType, Book, BookStatus, Chapter, ContentType, Page, PageStatus, Spine,
    )

    cfg = carregar_selecao()
    resultado, avisos = selecionar(componente, ano, cfg)
    textos = textos_dos_descritores(componente, ano)
    grupos = grupos_dos_descritores(componente, ano)
    pasta = pasta_do_ano(componente, ano)
    rotulo = ROTULO_COMPONENTE[componente]
    esqueleto = LIVROS / re.sub(r"\D", "", ano).join(["", "ano"]) / f"{componente.lower()}-questoes" / "esqueleto.md"
    capitulos_tema = capitulos_do_esqueleto(esqueleto)
    if not capitulos_tema:
        raise SystemExit(f"Esqueleto sem capítulos de tema: {esqueleto}")

    com_questao = [d for d, e in resultado.items() if e.escolhidas]
    # Descritor com questão que o esqueleto não lista (ex.: ganhou questões depois) vai ao capítulo de nome mais parecido
    # com o tema ou grupo dele na base.
    destino: dict[str, int] = {}
    for i, (_, ds) in enumerate(capitulos_tema):
        for d in ds:
            destino[d] = i
    for d in com_questao:
        if d not in destino:
            g = grupos.get(d, "").lower()
            destino[d] = max(
                range(len(capitulos_tema)), key=lambda i: difflib.SequenceMatcher(None, g, capitulos_tema[i][0].lower()).ratio()
            )
    sem_questao = sorted((d for d in textos if d not in com_questao), key=ordem_do_descritor)

    marca = f"questoes-{pasta}"
    anterior = livro_existente(marca)
    metadata = dict(anterior.metadata or {}) if anterior else {}
    ficha = {**(metadata.get("edutrilha_ficha") or {}), **ficha_do_livro(componente, ano, autor, revisor)}
    book = Book(
        **({"id": anterior.id} if anterior else {}),
        title=f"Questões e resoluções · {rotulo} {ano}",
        description=(
            f"Livro do professor de {rotulo} do {ano}: questões no estilo da avaliação externa, por descritor, com figura, "
            "gabarito e resolução comentada, copiadas do banco sem alteração."
        ),
        status=BookStatus.READY,
        language="pt",
        metadata={
            **metadata,
            MARCA: marca,
            "lazy_compile": False,
            "montado_em": time.strftime("%Y-%m-%d %H:%M"),
            "edutrilha_ficha": ficha,
        },
    )
    capitulos: list[Chapter] = []
    paginas: list[Page] = []

    def nova_pagina(capitulo: Chapter, titulo: str, blocos: list) -> None:
        pg = Page(
            book_id=book.id, chapter_id=capitulo.id, title=titulo, content_type=ContentType.PRACTICE,
            status=PageStatus.READY, order=len(paginas), blocks=blocos,
        )
        paginas.append(pg)
        capitulo.page_ids.append(pg.id)

    def novo_capitulo(titulo: str, resumo: str = "") -> Chapter:
        ch = Chapter(title=titulo, summary=resumo, content_type=ContentType.PRACTICE, order=len(capitulos))
        capitulos.append(ch)
        return ch

    total = sum(len(resultado[d].escolhidas) for d in com_questao)
    exemplo = resultado[com_questao[0]].escolhidas[0].q.id if com_questao else "MT9-26D9D9"
    ch = novo_capitulo("Como usar este livro")
    nova_pagina(ch, "Como usar este livro", [
        _bloco(BlockType.TEXT, {"content": (
            f"Este livro é para você, professor de {rotulo} do {ano}. Ele reúne {total} questões no estilo da avaliação "
            f"externa, organizadas por descritor ({len(com_questao)} descritores), para preparar a oficina, montar o "
            "mini-simulado e entender o erro do aluno.\n\n"
            "**Como ler cada questão.** Primeiro vem a figura, quando houver. Depois a questão: escolha uma alternativa "
            "para ver se acertou e a explicação. Por fim, a resolução comentada, que mostra o raciocínio e o que cada "
            "alternativa errada revela sobre o aluno que a marca.\n\n"
            "**De onde vêm as questões.** Do banco do Tutor: as do EduTrilha, as criadas e conferidas pelo Tutor e, "
            f"quando houver, as de fontes externas, com a fonte anotada. O código entre colchetes (ex.: **[{exemplo}]**) "
            "é o mesmo do banco: use-o para achar a questão na Prática ou pedir ao parceiro uma parecida.\n\n"
            "**Nada aqui foi reescrito.** Enunciado, alternativas, gabarito e figura são copiados do banco sem alteração."
        )}),
    ])
    for i, (titulo, _) in enumerate(capitulos_tema):
        ds = sorted((d for d in com_questao if destino[d] == i), key=ordem_do_descritor)
        if not ds:
            continue
        ch = novo_capitulo(titulo, ", ".join(ds))
        for d in ds:
            e = resultado[d]
            niveis = sorted({it.nivel for it in e.escolhidas if it.nivel != 99})
            faixa = f"níveis {niveis[0]} a {niveis[-1]}" if len(niveis) > 1 else (f"nível {niveis[0]}" if niveis else "")
            blocos = [
                _bloco(BlockType.TEXT, {"content": (
                    f"**{d}:** {textos.get(d, '')}\n\n"
                    f"{len(e.escolhidas)} questão(ões){', ' + faixa if faixa else ''}, da mais simples à mais difícil."
                )}, descritor=d),
            ]
            for it in e.escolhidas:
                blocos.extend(blocos_da_questao(it, cfg["origens"]))
            nova_pagina(ch, f"{d}: {textos.get(d, '')}"[:280], blocos)
    if sem_questao:
        ch = novo_capitulo("Descritores sem questões no banco", ", ".join(sem_questao))
        lista = "\n".join(f"- **{d}:** {textos[d]}" for d in sem_questao)
        nova_pagina(ch, "Descritores sem questões no banco", [
            _bloco(BlockType.TEXT, {"content": (
                f"Estes {len(sem_questao)} descritores ainda não têm questões no banco do Tutor. Eles entram neste livro "
                "assim que as questões forem criadas e conferidas.\n\n" + lista
            )}),
            _bloco(BlockType.CALLOUT, {"variant": "key_idea", "label": "Enquanto isso", "body": (
                "No livro da série, cada um destes descritores tem o que o aluno precisa saber fazer, os erros comuns e "
                "atividades por estação. Use-os para observar o aluno mesmo sem questão de prova."
            )}),
        ])

    book.page_count, book.chapter_count = len(paginas), len(capitulos)
    storage = _storage()
    storage.ensure_book_root(book.id)
    storage.save_book(book)
    storage.save_spine(Spine(book_id=book.id, chapters=capitulos))
    novas = {pg.id for pg in paginas}
    for velha in storage.list_pages(book.id):
        if velha.id not in novas:
            storage.delete_page(book.id, velha.id)
    for pg in paginas:
        storage.save_page(pg)
    for a in avisos:
        print("aviso:", a)
    figuras = sum(1 for d in com_questao for it in resultado[d].escolhidas if it.figura)
    print(
        f"Livro {book.id} montado: {len(capitulos)} capítulos, {len(paginas)} páginas, {total} questões "
        f"({figuras} com figura), {len(sem_questao)} descritores sem questão."
        + (" Atualizou o livro que já existia." if anterior else "")
    )
    return book.id


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("relatorio", help="mostra a seleção por descritor, sem gravar nada além do relatório")
    r.add_argument("--ano", required=True)
    r.add_argument("--componente", required=True, choices=["MT", "LP"])
    b = sub.add_parser("base", help="gera um .md por descritor para a base de questões do livro")
    b.add_argument("--ano", required=True)
    b.add_argument("--componente", required=True, choices=["MT", "LP"])
    lv = sub.add_parser("livro", help="monta o livro de questões no espaço do admin (refeito do zero)")
    lv.add_argument("--ano", required=True)
    lv.add_argument("--componente", required=True, choices=["MT", "LP"])
    lv.add_argument("--autor", default="", help="nome(s) de quem escreveu, separados por vírgula")
    lv.add_argument("--revisor", default="", help="nome(s) de quem revisou, separados por vírgula")
    a = p.parse_args()
    if a.cmd == "livro":
        montar_livro(a.componente, a.ano, a.autor, a.revisor)
    elif a.cmd == "relatorio":
        relatorio(a.componente, a.ano)
    elif a.cmd == "base":
        gerar_base(a.componente, a.ano)


if __name__ == "__main__":
    main()

"""Questões escritas e avaliadas na sessão do Claude Code, sem chamada à API (spec 20261227-1700, D8).

Um lote mora numa pasta (``especialistas/questoes/<ano>ano/lote-NN/``) com quatro arquivos:

- ``variantes.json``: as questões escritas na sessão (lista de dicionários, com ``chave`` única no lote);
- ``cego.json`` (+ ``figura-<chave>.png``): o lote **sem gabarito nem nota**, gerado por :func:`gerar_cego`, para o
  subagente que resolve sem saber a resposta;
- ``resolucao.json``: ``{chave: {"resposta": "A|B|C|D", "ambiguo": bool, "outras_corretas": [...]}}``, do resolvedor;
- ``juiz.json``: ``{chave: {<critérios>: bool, "motivo": "..."}}``, do subagente juiz.

:func:`carregar` só grava a questão que passa no portão local (sem IA), foi resolvida às cegas com o mesmo gabarito e
sem ambiguidade, e teve todos os critérios do juiz aprovados (P8). Nenhuma função aqui chama modelo de IA (P6).

Variante (de semente do banco): ``{"chave", "semente", "texto_base", "enunciado", "alternativas", "gabarito",
"nota_pedagogica", "figura_svg"?, "figura_descricao"?}``; o id é ``T-<semente>-<n>``.
Questão nova (anos leves, sem semente): ``{"chave", "id", "componente", "ano_avaliado", "descritor_codigo", "nivel",
"bloom", ...}``; o id vem escrito (``N<ano>-<COMP>-<nnn>``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Callable

from deeptutor.edutrilha.banco_questoes.modelo import Questao
from deeptutor.edutrilha.banco_questoes.multiplicador import criterios, portao_local, renderizar_png

# O resolvedor cego nunca vê estes campos (P9).
OCULTOS = ("gabarito", "nota_pedagogica", "semente", "id", "descritor_codigo", "nivel", "bloom")


def _ler(pasta: Path, nome: str) -> Any:
    caminho = pasta / nome
    return json.loads(caminho.read_text(encoding="utf-8")) if caminho.exists() else None


def variantes(pasta: Path) -> list[dict]:
    dados = _ler(pasta, "variantes.json") or []
    chaves = [v.get("chave") for v in dados]
    if any(not c for c in chaves) or len(set(chaves)) != len(chaves):
        raise ValueError("variantes.json: toda questão precisa de uma 'chave' única no lote")
    return dados


def gerar_cego(pasta: Path) -> int:
    """Escreve ``cego.json`` (sem gabarito, nota, semente nem descritor) e o PNG de cada figura. Devolve quantas."""
    cego = []
    for v in variantes(pasta):
        item = {k: v[k] for k in ("chave", "texto_base", "enunciado", "alternativas") if k in v}
        if v.get("figura_svg"):
            png = renderizar_png(v["figura_svg"])
            if png:
                (pasta / f"figura-{v['chave']}.png").write_bytes(png)
                item["figura"] = f"figura-{v['chave']}.png"
        cego.append(item)
    (pasta / "cego.json").write_text(json.dumps(cego, ensure_ascii=False, indent=1), encoding="utf-8")
    return len(cego)


@dataclass
class Relatorio:
    aprovadas: list[str] = field(default_factory=list)
    reprovadas: dict[str, str] = field(default_factory=dict)  # chave -> motivo
    gravadas: int = 0

    def texto(self) -> str:
        linhas = [f"aprovadas: {len(self.aprovadas)} · reprovadas: {len(self.reprovadas)} · gravadas: {self.gravadas}"]
        linhas += [f"  ✗ {c}: {m}" for c, m in sorted(self.reprovadas.items())]
        return "\n".join(linhas)


def _questao(v: dict, s: Questao | None, qid: str, info: dict) -> Questao:
    base = dict(
        componente=s.componente, ano_avaliado=s.ano_avaliado, descritor_codigo=s.descritor_codigo, nivel=s.nivel,
        bloom=s.bloom,
    ) if s is not None else dict(
        componente=v["componente"], ano_avaliado=v["ano_avaliado"], descritor_codigo=v["descritor_codigo"],
        nivel=v.get("nivel"), bloom=v.get("bloom"),
    )
    return Questao(
        id=qid, origem="TUTOR_VARIANTE" if s is not None else "TUTOR_NOVO", semente_id=s.id if s is not None else None,
        texto_base=v.get("texto_base"), enunciado=v["enunciado"], alternativas=[a.strip() for a in v["alternativas"]],
        gabarito=v["gabarito"], nota_pedagogica=v.get("nota_pedagogica"),
        figura_svg=v.get("figura_svg"), figura_descricao=v.get("figura_descricao"),
        situacao_revisao="REVISADO_IA", portao=info, **base,
    )


def avaliar(
    pasta: Path,
    ver_semente: Callable[[str], Questao | None],
    variantes_da_semente: Callable[[str], list[Questao]],
    *,
    renderizar: bool = True,
    questoes_do_descritor: Callable[[str, str, str], list[Questao]] | None = None,
) -> tuple[list[Questao], Relatorio]:
    """Aplica o portão completo da sessão; não grava. Devolve as questões aprovadas e o relatório.

    A questão nova (sem semente) é comparada com as aceitas do lote e, com ``questoes_do_descritor``, com todas as
    questões ativas do mesmo componente, ano e descritor no banco (spec 20261228-1400, D4).
    """
    resolucao = _ler(pasta, "resolucao.json") or {}
    juiz = _ler(pasta, "juiz.json") or {}
    rel = Relatorio()
    aprovadas: list[Questao] = []
    aceitas_por_semente: dict[str, list[Questao]] = {}
    usados: set[str] = set()
    for v in variantes(pasta):
        chave = v["chave"]
        s = ver_semente(v["semente"]) if v.get("semente") else None
        if v.get("semente") and s is None:
            rel.reprovadas[chave] = "semente fora do banco"
            continue
        if s is None and not all(v.get(k) for k in ("id", "componente", "ano_avaliado", "descritor_codigo")):
            rel.reprovadas[chave] = "questão nova sem id, componente, ano ou descritor"
            continue
        grupo = s.id if s is not None else f"{v['componente']}|{v['ano_avaliado']}|{v['descritor_codigo']}"
        if grupo not in aceitas_por_semente:
            if s is not None:
                aceitas_por_semente[grupo] = list(variantes_da_semente(s.id))
            elif questoes_do_descritor is not None:
                aceitas_por_semente[grupo] = list(
                    questoes_do_descritor(v["componente"], v["ano_avaliado"], v["descritor_codigo"])
                )
            else:
                aceitas_por_semente[grupo] = []
        anteriores = aceitas_por_semente[grupo]
        ok, motivo, info, _ = portao_local(s, v, anteriores, renderizar=renderizar)
        if not ok:
            rel.reprovadas[chave] = motivo
            continue
        r = resolucao.get(chave)
        if not isinstance(r, dict):
            rel.reprovadas[chave] = "sem resolução cega"
            continue
        if r.get("resposta") != v["gabarito"]:
            rel.reprovadas[chave] = f"gabarito não confere (cego: {r.get('resposta')}, escrito: {v['gabarito']})"
            continue
        if r.get("ambiguo") or r.get("outras_corretas"):
            rel.reprovadas[chave] = "ambíguo (mais de uma correta)"
            continue
        j = juiz.get(chave)
        if not isinstance(j, dict):
            rel.reprovadas[chave] = "sem parecer do juiz"
            continue
        ano = s.ano_avaliado if s is not None else v["ano_avaliado"]
        pedidos = criterios(ano) if s is not None else tuple(c for c in criterios(ano) if c != "dificuldade_parecida")
        faltou = [k for k in pedidos if j.get(k) is not True]
        if faltou:
            rel.reprovadas[chave] = "juiz: " + ",".join(faltou) + (f" ({j.get('motivo')})" if j.get("motivo") else "")
            continue
        if s is not None:
            ja = {q.id for q in anteriores} | usados
            n = 1
            while f"T-{s.id}-{n}" in ja:
                n += 1
            qid = f"T-{s.id}-{n}"
        else:
            qid = str(v["id"])
            if qid in usados:
                rel.reprovadas[chave] = "id repetido no lote"
                continue
            if any(q.id == qid for q in anteriores):
                rel.reprovadas[chave] = "id já existe no banco"
                continue
        info.update({"modo": "sessao", "revisao": "sessao-claude", "resolver": r, "fidelidade": j})
        q = _questao(v, s, qid, info)
        usados.add(qid)
        anteriores.append(q)
        aprovadas.append(q)
        rel.aprovadas.append(chave)
    return aprovadas, rel


def carregar(pasta: Path, *, gravar: bool = True) -> Relatorio:
    """Avalia o lote contra o banco e grava as aprovadas em ``tutor.questoes`` (ids existentes não são sobrescritos)."""
    from deeptutor.edutrilha.banco_questoes import repositorio

    from deeptutor.edutrilha.banco_questoes import cobertura

    repositorio.exigir_banco_local()

    def do_descritor(componente: str, ano: str, descritor: str) -> list[Questao]:
        # banco + itens externos aprovados (livros/questoes-externas): a questão nova não repete nenhum deles
        externas = [q for q in cobertura.externas(componente, ano) if q.descritor_codigo == descritor]
        return repositorio.do_descritor(componente, ano, descritor) + externas

    aprovadas, rel = avaliar(pasta, repositorio.ver, repositorio.variantes_de, questoes_do_descritor=do_descritor)
    if gravar and aprovadas:
        rel.gravadas = repositorio.gravar_varias(aprovadas)
    return rel

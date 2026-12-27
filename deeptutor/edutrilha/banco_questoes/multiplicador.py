"""Multiplicador: de uma semente do EduTrilha, gera variantes e só aceita as que passam no portão de qualidade.

Um item por vez. Reprovou, descarta (sem reaproveitar). Aceita menos que o alvo quando a qualidade cai.
O modelo entra por ``completar`` (injetável nos testes); por padrão usa o modelo ativo do Tutor.
"""

from __future__ import annotations

import base64
import difflib
import json
import logging
import re
import xml.etree.ElementTree as ET
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

from deeptutor.edutrilha.banco_questoes.modelo import Questao

logger = logging.getLogger(__name__)

Completar = Callable[..., Awaitable[str]]
SIMILARIDADE_MAXIMA = 0.8
LIMITE_SVG = 20000
CRITERIOS = ("mesmo_descritor", "mesmo_nivel", "mesmo_bloom", "dificuldade_parecida", "distratores_ok", "adequado_9ano")

SIST_GERADOR = (
    "Você escreve itens de múltipla escolha para provas do 9º ano do Ensino Fundamental, no formato do Saeb, em "
    "português do Brasil. Itens originais, em contexto de Alagoas quando couber. Sem LaTeX: use texto simples. "
    "Responda SOMENTE com um JSON."
)
SIST_VERIF = "Você resolve itens de prova do 9º ano com rigor. Responda SOMENTE com um JSON."


async def _padrao(prompt: str, sistema: str, temperatura: float, max_tokens: int, imagem: bytes | None = None) -> str:
    from deeptutor.services.llm import factory

    extra = {"image_data": base64.b64encode(imagem).decode(), "image_mime_type": "image/png"} if imagem else {}
    return await factory.complete(prompt=prompt, system_prompt=sistema, temperature=temperatura, max_tokens=max_tokens, **extra)


def renderizar_png(svg: str, largura: int = 700) -> bytes | None:
    """Rasteriza o SVG para o modelo conferir o desenho de verdade. ``None`` se não renderiza."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=svg.encode("utf-8"), filetype="svg")
        pagina = doc[0]
        zoom = largura / max(pagina.rect.width, 1)
        return pagina.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False).tobytes("png")
    except Exception:
        return None


def json_de(texto: str) -> dict | None:
    m = re.search(r"\{.*\}", texto or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def prompt_gerar(s: Questao, anteriores: list[str], n: int, feedback: str = "") -> str:
    ja = "\n".join(f"- {t}" for t in anteriores) or "(nenhuma ainda)"
    fig = (
        '\nO item da semente tem FIGURA. Escreva também "figura_descricao" (o que a figura mostra, para leitor de tela) e '
        '"figura_svg" (SVG simples, preto e branco, com viewBox, sem script, sem link e sem imagem externa, no máximo '
        "3500 caracteres, coerente com o enunciado e com o gabarito). A figura é PARTE da questão: o aluno só acerta lendo a "
        "figura, então os dados dela têm de bater com o enunciado e com o gabarito. Figura da semente: "
        f"{s.figura_descricao}. SVG da semente (use como modelo de estilo e de estrutura, mudando o conteúdo): {(s.figura_svg or '')[:9000]}"
        if s.figura_svg
        else '\nSem figura: use "figura_descricao": null e "figura_svg": null.'
    )
    return f"""Semente (item real revisado):
Descritor {s.descritor_codigo} | Nível da escala: {s.nivel} | Degrau de Bloom: {s.bloom}
Texto-base: {s.texto_base}
Enunciado: {s.enunciado}
Alternativas: {json.dumps(s.alternativas, ensure_ascii=False)}
Gabarito: {s.gabarito}
Nota pedagógica (o erro que cada distrator representa): {s.nota_pedagogica}
{fig}

Escreva a VARIANTE nº {n} desta semente. Regras:
1. MESMO descritor, MESMO nível da escala e MESMO degrau de Bloom, com a mesma dificuldade.
2. Mude o contexto, os números (ou o texto-base e a passagem a que o enunciado se refere) e os nomes; não copie frases da semente. Mude também o CENÁRIO (lugar, situação, tema) em relação às variantes já aceitas.
3. Quatro alternativas, UMA só correta. Cada distrator representa um erro típico DISTINTO, como na nota pedagógica da semente. A posição do gabarito pode mudar.
4. Em Matemática, confira a conta antes de responder. Em Língua Portuguesa, a resposta deve estar sustentada pelo texto-base.
5. Não repita estas variantes já aceitas:
{ja}
{('6. A tentativa anterior foi REPROVADA: ' + feedback + ' Corrija isso nesta variante.') if feedback else ''}

JSON: {{"texto_base": ..., "enunciado": ..., "alternativas": ["...","...","...","..."], "gabarito": "A|B|C|D", "nota_pedagogica": "Nível {s.nivel} da escala: ... e o erro de cada distrator", "figura_descricao": ..., "figura_svg": ...}}"""


def prompt_resolver(v: dict, com_imagem: bool = False) -> str:
    alt = v["alternativas"]
    fig = "Figura: veja a imagem anexa (use SOMENTE a imagem, não confie em descrição)." if com_imagem else (
        ("Figura: " + v["figura_descricao"]) if v.get("figura_descricao") else ""
    )
    return f"""Resolva o item abaixo SEM ver o gabarito dele. Resolva por conta própria, passo a passo, e escolha a alternativa.
Depois diga se alguma OUTRA alternativa também poderia ser defendida como correta.

Texto-base: {v.get('texto_base')}
{fig}
Enunciado: {v['enunciado']}
Alternativas: A) {alt[0]}  B) {alt[1]}  C) {alt[2]}  D) {alt[3]}

JSON: {{"resolucao": "...", "resposta": "A|B|C|D", "outras_corretas": ["letras"], "ambiguo": true|false}}"""


def prompt_fidelidade(s: Questao, v: dict, com_imagem: bool = False) -> str:
    fig = ""
    if s.figura_svg:
        fig = (
            f"\nA questão depende de uma FIGURA. Figura da semente: {s.figura_descricao}. "
            + ("A figura da variante está na imagem anexa: julgue os distratores e o gabarito olhando para ela." if com_imagem else f"Figura da variante: {v.get('figura_descricao')}.")
        )
    return f"""Compare a SEMENTE e a VARIANTE.{fig} Responda se a variante mantém o descritor, o nível da escala e o degrau de Bloom, se tem a mesma dificuldade, e se os distratores representam erros distintos e plausíveis.

Descritor {s.descritor_codigo} | nível {s.nivel} | Bloom {s.bloom}
SEMENTE: {s.enunciado} {json.dumps(s.alternativas, ensure_ascii=False)}
VARIANTE: texto-base: {v.get('texto_base')} | enunciado: {v['enunciado']} | alternativas: {json.dumps(v['alternativas'], ensure_ascii=False)} | gabarito: {v['gabarito']}

JSON: {{"mesmo_descritor": true|false, "mesmo_nivel": true|false, "mesmo_bloom": true|false, "dificuldade_parecida": true|false, "distratores_ok": true|false, "adequado_9ano": true|false, "motivo": "..."}}"""


def svg_invalido(svg: str) -> str | None:
    if len(svg) > LIMITE_SVG:
        return "svg grande"
    if re.search(r"<script|<image|href=|onload|<foreignObject", svg, re.I):
        return "svg com elemento proibido"
    try:
        ET.fromstring(svg)
    except ET.ParseError:
        return "svg inválido"
    return None


def similaridade(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a or "", b or "").ratio()


def _corpo(texto_base: str | None, enunciado: str, alternativas: list[str] | None = None, figura: str | None = None) -> str:
    """O que torna um item diferente de outro: texto-base, enunciado, alternativas e o que a figura mostra.

    Só o enunciado engana nas charges ("O que o autor critica nessa cena?" é igual em itens bem diferentes).
    """
    return f"{texto_base or ''} {enunciado} {' '.join(alternativas or [])} {figura or ''}"


def criterios(ano_avaliado: str | None = "9º ano") -> tuple[str, ...]:
    """Os critérios do juiz com o ano como parâmetro (spec 20261227-1700, D8): "5º ano" → ``adequado_5ano``."""
    achado = re.match(r"\s*(\d{1,2})", str(ano_avaliado or ""))
    return CRITERIOS[:-1] + (f"adequado_{achado.group(1) if achado else '9'}ano",)


def portao_local(
    s: Questao | None, v: dict, anteriores: list[Questao], *, renderizar: bool = True
) -> tuple[bool, str, dict, bytes | None]:
    """Os passos do portão que não usam IA: esquema, figura e SVG, similaridade e renderização (spec 20261227-1700, D8).

    Sem semente (questão nova dos anos leves), a figura é exigida só quando a própria questão traz uma, e a
    similaridade é medida só contra as ``anteriores``. Devolve (aprovou, motivo, detalhes, png da figura).
    """
    info: dict[str, Any] = {}
    alt = v.get("alternativas")
    if not (
        isinstance(alt, list) and len(alt) == 4 and all(isinstance(x, str) and x.strip() for x in alt)
        and len({x.strip().lower() for x in alt}) == 4
    ):
        return False, "esquema: alternativas", info, None
    if v.get("gabarito") not in ("A", "B", "C", "D") or not v.get("enunciado"):
        return False, "esquema: gabarito/enunciado", info, None
    precisa_figura = bool(s.figura_svg) if s is not None else bool(v.get("figura_svg"))
    if precisa_figura:
        if not v.get("figura_svg") or not v.get("figura_descricao"):
            return False, "figura ausente", info, None
        erro = svg_invalido(v["figura_svg"])
        if erro:
            return False, erro, info, None
    corpo = _corpo(v.get("texto_base"), v["enunciado"], alt, v.get("figura_descricao"))
    if s is not None:
        info["sim_semente"] = round(similaridade(corpo, _corpo(s.texto_base, s.enunciado, s.alternativas, s.figura_descricao)), 2)
        if info["sim_semente"] > SIMILARIDADE_MAXIMA:
            return False, "cópia da semente", info, None
    for a in anteriores:
        if similaridade(corpo, _corpo(a.texto_base, a.enunciado, a.alternativas, a.figura_descricao)) > SIMILARIDADE_MAXIMA:
            return False, "cópia de variante aceita", info, None
    imagem = None
    if precisa_figura and renderizar:
        imagem = renderizar_png(v["figura_svg"])
        if imagem is None:
            return False, "figura não renderiza", info, None
    return True, "ok", info, imagem


async def portao(s: Questao, v: dict, anteriores: list[Questao], completar: Completar) -> tuple[bool, str, dict]:
    """Portão de qualidade, na ordem. Devolve (aprovou, motivo, detalhes)."""
    ok, motivo, info, imagem = portao_local(s, v, anteriores)
    if not ok:
        return False, motivo, info
    r = json_de(await completar(prompt_resolver(v, imagem is not None), SIST_VERIF, 0.0, 3000, imagem=imagem))
    info["resolver"] = r
    if not r:
        return False, "verificador sem JSON", info
    if r.get("resposta") != v["gabarito"]:
        return False, "gabarito não confere", info
    if r.get("ambiguo") or r.get("outras_corretas"):
        return False, "ambíguo (mais de uma correta)", info
    f = json_de(await completar(prompt_fidelidade(s, v, imagem is not None), SIST_VERIF, 0.0, 1500, imagem=imagem))
    info["fidelidade"] = f
    if not f:
        return False, "juiz sem JSON", info
    faltou = [k for k in CRITERIOS if f.get(k) is not True]
    if faltou:
        return False, "fidelidade: " + ",".join(faltou), info
    return True, "ok", info


@dataclass
class Resultado:
    semente: str
    aceitas: list[Questao] = field(default_factory=list)
    reprovas: list[str] = field(default_factory=list)
    tentativas: int = 0


def _para_questao(s: Questao, v: dict, indice: int, info: dict) -> Questao:
    return Questao(
        id=f"T-{s.id}-{indice}", origem="TUTOR_VARIANTE", semente_id=s.id, componente=s.componente,
        ano_avaliado=s.ano_avaliado, descritor_codigo=s.descritor_codigo, nivel=s.nivel, bloom=s.bloom,
        texto_base=v.get("texto_base"), enunciado=v["enunciado"], alternativas=[a.strip() for a in v["alternativas"]],
        gabarito=v["gabarito"], nota_pedagogica=v.get("nota_pedagogica"),
        figura_svg=v.get("figura_svg") if s.figura_svg else None,
        figura_descricao=v.get("figura_descricao") if s.figura_svg else None,
        situacao_revisao="REVISADO_IA", portao=info,
    )


async def multiplicar(
    s: Questao, *, existentes: list[Questao] | None = None, alvo: int = 5, max_tentativas: int = 10,
    completar: Completar | None = None,
) -> Resultado:
    """Gera até ``alvo`` variantes novas (além das ``existentes``). Não grava: quem chama persiste."""
    completar = completar or _padrao
    existentes = list(existentes or [])
    usados = {q.id for q in existentes}
    res = Resultado(semente=s.id)
    anteriores = list(existentes)
    proximo = 1
    feedback = ""
    while len(existentes) + len(res.aceitas) < alvo and res.tentativas < max_tentativas:
        if len(res.reprovas) >= 4 and len(set(res.reprovas[-4:])) == 1:
            break  # disjuntor: o mesmo motivo quatro vezes seguidas, não adianta insistir
        res.tentativas += 1
        while f"T-{s.id}-{proximo}" in usados:
            proximo += 1
        try:
            v = json_de(await completar(
                prompt_gerar(s, [_corpo(a.texto_base, a.enunciado)[:200] for a in anteriores], len(anteriores) + 1, feedback),
                SIST_GERADOR, 0.9, 6000,
            ))
            if not v:
                res.reprovas.append("gerador sem JSON")
                continue
            ok, motivo, info = await portao(s, v, anteriores, completar)
        except Exception as exc:  # falha de rede/modelo não derruba o lote
            logger.warning("multiplicar %s: %s", s.id, type(exc).__name__)
            res.reprovas.append(f"erro: {type(exc).__name__}")
            continue
        if not ok:
            res.reprovas.append(motivo)
            detalhe = (info.get("fidelidade") or {}).get("motivo") or ""
            feedback = f"{motivo}. {detalhe}".strip()[:400]
            continue
        feedback = ""
        q = _para_questao(s, v, proximo, info)
        usados.add(q.id)
        anteriores.append(q)
        res.aceitas.append(q)
    return res

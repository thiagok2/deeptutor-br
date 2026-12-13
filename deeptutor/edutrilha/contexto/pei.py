"""PEI do aluno citado pelo nome (spec 20261213-1000-pei-do-aluno).

Quando a professora cita um aluno da turma selecionada, o Tutor lê o PEI dele no EduTrilha e o junta ao
contexto da conversa, para o especialista adaptar a atividade individual.

Fronteira de proteção (decisão do Thiago, 13/12/2026: o Tutor lê o texto e filtra):

* só alunos da **turma selecionada**, que é da Ficha do próprio professor;
* só as seções pedagógicas (lista permitida); **"Necessidades" e qualquer seção desconhecida ficam de fora**;
* linhas com laudo, CID ou diagnóstico são descartadas e nomes de condição são cobertos;
* o texto não é guardado com o turno nem em cache; falha, banco desligado ou aluno sem PEI: sem erro.

O filtro é a segunda barreira: o ideal é que a view do EduTrilha já entregue só o pedagógico (pedido 12).
"""

from __future__ import annotations

import logging
import re
import unicodedata
from datetime import date, datetime
from typing import Any

from deeptutor.edutrilha.contexto import consultas
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.ficha import fonte
from deeptutor.edutrilha.ficha.modelos import Ficha

logger = logging.getLogger(__name__)

MAX_ALUNOS = 3  # alunos citados numa mesma mensagem
MAX_CARACTERES_POR_PEI = 2500

# Começo (sem acento, minúsculo) do título de cada seção que pode ir ao modelo.
SECOES_PERMITIDAS = ("na aula", "pontos fortes", "objetivos", "estrategias", "na avaliacao", "como acompanhar")

_LINHA_CLINICA = re.compile(r"\b(laudo\w*|cid[\s-]?\d*|cid\b|f\d{2}(\.\d)?|diagn[oó]stic\w*|medica\w+|rem[eé]dio\w*)\b", re.I)
_CONDICAO = re.compile(
    r"\b(TEA|TDAH|TOD|TDA|autis\w+|asperger|dislexi\w+|discalculi\w+|disgrafi\w+|down|paralisia\s+cerebral|"
    r"defici[eê]ncia\s+\w+|s[ií]ndrome\s+(?:de\s+)?\w+|transtorno\s+(?:do\s+|de\s+)?\w+(?:\s+\w+)?|altas\s+habilidades|superdota\w+)\b",
    re.I,
)


def sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower()


def _palavras(texto: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", sem_acento(texto))


def filtrar_pei(texto: str) -> str:
    """Só as seções permitidas, sem linhas clínicas e com nomes de condição cobertos. Vazio se nada sobrar."""
    saida: list[str] = []
    permitida = False
    for linha in (texto or "").splitlines():
        titulo = re.match(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$", linha)
        if titulo:
            nome = sem_acento(titulo.group(2)).strip(" :*")
            permitida = len(titulo.group(1)) >= 2 and nome.startswith(SECOES_PERMITIDAS)
            if permitida:
                saida.append(f"{titulo.group(2).strip()}:")
            continue
        if not permitida or not linha.strip():
            continue
        if _LINHA_CLINICA.search(linha):
            continue
        saida.append(_CONDICAO.sub("(condição omitida)", linha.rstrip()))
    corpo = "\n".join(saida).strip()
    if not re.search(r"[^\s:]", re.sub(r"^.*:$", "", corpo, flags=re.M)):
        return ""  # só sobraram títulos
    return corpo[:MAX_CARACTERES_POR_PEI].rstrip()


def alunos_citados(mensagem: str, estudantes: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Alunos da turma citados na mensagem e os nomes ambíguos.

    Cita-se pelo nome completo ou pelo primeiro nome. Um primeiro nome que serve a mais de um aluno é ambíguo
    (a não ser que o sobrenome o desfaça).
    """
    palavras = _palavras(mensagem)
    if not palavras or not estudantes:
        return [], []
    texto = " " + " ".join(palavras) + " "
    candidatos = [
        (e, _palavras(str(e.get("nome") or ""))) for e in estudantes if str(e.get("nome") or "").strip()
    ]
    achados: dict[str, dict[str, Any]] = {}
    ambiguos: list[str] = []
    # nome completo ou os primeiros nomes seguidos ("Ana Paula" para "Ana Paula Lima")
    completos = [
        (e, p) for e, p in candidatos if any(f" {' '.join(p[:n])} " in texto for n in range(len(p), 1, -1))
    ]
    for e, _ in completos:
        achados[str(e["estudante_id"])] = e
    por_primeiro: dict[str, list[dict[str, Any]]] = {}
    for e, p in candidatos:
        if p and len(p[0]) >= 3:
            por_primeiro.setdefault(p[0], []).append(e)
    for primeiro, grupo in por_primeiro.items():
        if f" {primeiro} " not in texto:
            continue
        if any(str(e["estudante_id"]) in achados for e in grupo):
            continue  # já resolvido pelo nome completo
        if len(grupo) == 1:
            achados[str(grupo[0]["estudante_id"])] = grupo[0]
        else:
            ambiguos.append(primeiro.capitalize())
    return list(achados.values())[:MAX_ALUNOS], sorted(set(ambiguos))


def _data(valor: Any) -> str:
    if isinstance(valor, (datetime, date)):
        return valor.strftime("%d/%m/%Y")
    return ""


def montar_texto(
    citados: list[dict[str, Any]], peis: dict[str, dict[str, Any]], ambiguos: list[str]
) -> str:
    """Bloco para o contexto da conversa; vazio se ninguém foi citado."""
    linhas: list[str] = []
    for aluno in citados:
        nome = str(aluno.get("nome") or "o aluno").strip()
        pei = peis.get(str(aluno["estudante_id"]))
        corpo = filtrar_pei(str(pei.get("texto") or "")) if pei else ""
        if pei and corpo:
            atualizado = _data(pei.get("updated_at"))
            quando = f", atualizado em {atualizado}" if atualizado else ""
            linhas.append(
                f"PEI de {nome} (só a parte pedagógica{quando}). Este plano manda na adaptação: aplique primeiro o que ele "
                "prevê e diga o que adaptou em termos de tarefa; não cite condição nem laudo; a folha não leva o nome do aluno.\n"
                + corpo
            )
        elif pei:
            linhas.append(
                f"PEI de {nome}: existe, mas sem estratégias pedagógicas registradas. Avise a professora e use o cardápio de adaptações."
            )
        else:
            linhas.append(
                f"{nome}: não há PEI registrado no EduTrilha. Diga isso, use o cardápio de adaptações e pergunte à professora o que ela observa."
            )
    for nome in ambiguos:
        linhas.append(f"O nome \"{nome}\" corresponde a mais de um aluno da turma: pergunte qual é antes de adaptar.")
    return "\n\n".join(linhas)


def _consultar(turma_id: str, mensagem: str) -> str:
    destino = fonte.conexao()
    if not destino:
        return ""
    import psycopg

    argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
    with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
            cur.execute(consultas.montar("turma_estudantes", fonte.modo()), (turma_id,))
            colunas = [c.name for c in cur.description]
            estudantes = [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
            citados, ambiguos = alunos_citados(mensagem, estudantes)
            peis: dict[str, dict[str, Any]] = {}
            if citados:
                # O PEI lê a tabela direto (decisão do Thiago), em qualquer modo: não há view, e o papel tutor_app tem só as colunas liberadas.
                cur.execute(consultas.montar("pei_pedagogico", "cru"), (turma_id,))
                colunas = [c.name for c in cur.description]
                ids = {str(a["estudante_id"]) for a in citados}
                for r in cur.fetchall():
                    d = dict(zip(colunas, r, strict=True))
                    if str(d["estudante_id"]) in ids:
                        peis[str(d["estudante_id"])] = d
    return montar_texto(citados, peis, ambiguos)


def ler_pei_dos_citados(ficha: Ficha | None, selecao: Selecao, mensagem: str) -> str:
    """Texto do PEI dos alunos citados na mensagem, ou ``""``. Nunca levanta erro."""
    if ficha is None or not selecao.tem_turma or not (mensagem or "").strip():
        return ""
    if not any(t.turma_id == selecao.turma_id for t in ficha.turmas):
        return ""
    try:
        return _consultar(str(selecao.turma_id), mensagem)
    except Exception as exc:  # sem ``exc_info``: a mensagem de conexão pode repetir a senha
        logger.warning("contexto: não consegui ler o PEI (%s)", type(exc).__name__)
        return ""

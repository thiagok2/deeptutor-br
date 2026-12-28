"""Ferramenta ``banco_questoes`` para os especialistas: buscar e ver questões do catálogo compartilhado."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from deeptutor.core.tool_protocol import BaseTool, ToolDefinition, ToolParameter, ToolResult
from deeptutor.edutrilha.banco_questoes import repositorio
from deeptutor.edutrilha.banco_questoes.modelo import BLOOM, Questao

logger = logging.getLogger(__name__)

ACOES = ("buscar", "ver", "montar_caderno", "caderno", "meus_cadernos")
LETRAS = "ABCDE"


def formatar(q: Questao) -> str:
    """Uma questão em Markdown. Começa com ``[ID]``; o gabarito vai numa linha à parte (só folha do professor)."""
    linhas = []
    if q.texto_base:
        linhas.append(f"> {q.texto_base}")
        linhas.append("")
    if q.marcador_figura():
        linhas += [q.marcador_figura(), ""]
    linhas.append(f"**{q.enunciado_com_id()}**")
    for i, alt in enumerate(q.alternativas):
        linhas.append(f"{LETRAS[i]}) {alt}")
    meta = f"{q.descritor_codigo} · nível {q.nivel} · {q.bloom}"
    linhas.append("")
    linhas.append(f"Gabarito (só na folha do professor): {q.gabarito} | {meta} | revisão: {q.situacao_revisao}")
    if q.nota_pedagogica:
        linhas.append(f"Nota pedagógica (só na folha do professor): {q.nota_pedagogica}")
    return "\n".join(linhas)


def _professor_id() -> str | None:
    """Id do professor no EduTrilha, a partir da conta logada no Tutor."""
    from deeptutor.multi_user.context import get_current_user
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(get_current_user().id)
    return (found[1].get("edutrilha_id") if found else None) or None


def _cadernos(acao: str, kw: dict[str, Any]) -> tuple[bool, str]:
    from deeptutor.edutrilha.banco_questoes import cadernos

    pid = _professor_id()
    if not pid:
        return False, "Cadernos são para professores com conta do EduTrilha. Entregue as questões direto na resposta."
    if acao == "meus_cadernos":
        lista = cadernos.listar(pid)
        if not lista:
            return True, "Você ainda não tem cadernos."
        return True, "\n".join(f"- {c['id']}: {c['titulo']} ({c['questoes']} questões, {c['criado_em']})" for c in lista)
    if acao == "caderno":
        achou = cadernos.ler(str(kw.get("caderno_id") or "").strip(), pid)
        if not achou:
            return False, "Caderno não encontrado (ele é do professor que o criou)."
        cab, qs = achou
        return True, cadernos.folhas(cab["titulo"], cab["id"], qs)
    ids = [str(i) for i in (kw.get("ids") or [])]
    if not ids:
        return False, "Informe `ids` das questões (use `buscar` antes) e um `titulo`."
    try:
        cid, qs, faltam = cadernos.criar(pid, str(kw.get("titulo") or ""), ids, str(kw["turma_id"]) if kw.get("turma_id") else None)
    except ValueError as exc:
        return False, str(exc)
    aviso = f"\n\n(Ids que não existem e ficaram de fora: {', '.join(faltam)}.)" if faltam else ""
    return True, cadernos.folhas(str(kw.get("titulo") or "Caderno de questões"), cid, qs) + aviso


def _anos(valor: Any, descritor: str | None) -> list[str]:
    """Os anos em que buscar, como o banco grava ("4º ano").

    Com ano: ele, venha como vier do modelo ("4", "4º Ano", "4o ano"). Sem ano e com código da BNCC: o ano do código
    (EF04MA03 → 4º; EF35LP04 → 3º, 4º e 5º; EF89LP04 → 8º e 9º). Sem nada: o 9º. Achado de 28/12 nos parceiros leves:
    o modelo escrevia o ano de outro jeito ou nem mandava, e a busca exata devolvia zero questões.
    """
    import re

    from deeptutor.edutrilha.pratica.anos import ano_avaliado, numero_do_ano

    if numero_do_ano(str(valor or "")):
        return [ano_avaliado(str(valor))]
    codigo = re.fullmatch(r"EF(\d)(\d)[A-Z]{2}\d{2}", str(descritor or "").upper())
    if codigo:
        primeiro, ultimo = int(codigo.group(1)), int(codigo.group(2))
        if primeiro == 0:
            return [f"{ultimo}º ano"]
        return [f"{n}º ano" for n in range(primeiro, ultimo + 1)]
    return ["9º ano"]


def executar(**kw: Any) -> tuple[bool, str]:
    acao = str(kw.get("acao") or "buscar")
    if acao not in ACOES:
        return False, f"Ação desconhecida: {acao}. Use {', '.join(ACOES)}."
    if acao in ("montar_caderno", "caderno", "meus_cadernos"):
        return _cadernos(acao, kw)
    if acao == "ver":
        ids = [str(i).strip().strip("[]") for i in (kw.get("ids") or []) if str(i).strip()]
        if not ids:
            return False, "Informe `ids` (ex.: MT9-3FA2C1)."
        achadas = [q for q in (repositorio.ver(i) for i in ids[:20]) if q]
        if not achadas:
            return False, "Nenhuma dessas questões existe no banco."
        return True, "\n\n---\n\n".join(formatar(q) for q in achadas)
    componente = str(kw.get("componente") or "").upper()
    if componente not in ("MT", "LP"):
        return False, "Informe `componente`: MT (Matemática) ou LP (Língua Portuguesa)."
    bloom = str(kw.get("bloom") or "").upper() or None
    if bloom and bloom not in BLOOM:
        return False, f"`bloom` deve ser um de: {', '.join(BLOOM)}."
    nivel = kw.get("nivel")
    descritor = str(kw["descritor"]).upper() if kw.get("descritor") else None
    limite = int(kw.get("quantidade") or 10)
    achadas: list[Questao] = []
    for ano in _anos(kw.get("ano"), descritor):
        if len(achadas) >= limite:
            break
        achadas += repositorio.buscar(
            componente=componente,
            ano_avaliado=ano,
            descritor_codigo=descritor,
            nivel=int(nivel) if nivel not in (None, "") else None,
            bloom=bloom,
            excluir_ids=[str(i).strip("[]") for i in (kw.get("excluir_ids") or [])] + [q.id for q in achadas],
            limite=limite - len(achadas),
        )
    if not achadas:
        return True, "Nenhuma questão encontrada com esses filtros. Relaxe o nível ou o Bloom, ou gere uma questão nova."
    return True, f"{len(achadas)} questão(ões):\n\n" + "\n\n---\n\n".join(formatar(q) for q in achadas)


class BancoQuestoesTool(BaseTool):
    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="banco_questoes",
            description=(
                "Busca questões prontas no banco compartilhado de questões (itens do EduTrilha e variantes do Tutor), "
                "por componente, descritor, nível da escala e degrau de Bloom. Use antes de inventar questões em "
                "simulados, testes e atividades. Cada questão tem um [ID] que deve aparecer no início do enunciado "
                "impresso. acao='buscar' lista; acao='ver' traz questões por id; acao='montar_caderno' (titulo, ids) cria o caderno do professor e devolve a Folha do aluno e a Folha do professor prontas para imprimir; acao='caderno' (caderno_id) reabre; acao='meus_cadernos' lista."
            ),
            parameters=[
                ToolParameter(name="acao", type="string", description="buscar (padrão), ver, montar_caderno, caderno ou meus_cadernos.", required=False, enum=list(ACOES)),
                ToolParameter(name="componente", type="string", description="MT ou LP (obrigatório em buscar).", required=False, enum=["MT", "LP"]),
                ToolParameter(name="ano", type="string", description="Ano da turma, ex.: '4º ano'. Sem ano, vale o do código da BNCC (EF04MA03: 4º); sem os dois, o 9º.", required=False),
                ToolParameter(name="descritor", type="string", description="Código do descritor, ex.: D15.", required=False),
                ToolParameter(name="nivel", type="integer", description="Nível da escala.", required=False),
                ToolParameter(name="bloom", type="string", description="Degrau de Bloom.", required=False, enum=list(BLOOM)),
                ToolParameter(name="quantidade", type="integer", description="Quantas questões (padrão 10, máx. 100).", required=False),
                ToolParameter(name="excluir_ids", type="array", description="ids a não repetir (já usados na estação).", required=False, items={"type": "string"}),
                ToolParameter(name="titulo", type="string", description="Para montar_caderno: título do caderno.", required=False),
                ToolParameter(name="caderno_id", type="string", description="Para acao='caderno': id do caderno (CAD-...).", required=False),
                ToolParameter(name="turma_id", type="string", description="Opcional: turma do caderno.", required=False),
                ToolParameter(name="ids", type="array", description="Para ver e montar_caderno: ids das questões, na ordem do caderno.", required=False, items={"type": "string"}),
            ],
        )

    async def execute(self, **kwargs: Any) -> ToolResult:
        try:
            ok, texto = await asyncio.to_thread(executar, **kwargs)
        except Exception as exc:  # banco fora do ar não derruba o turno
            logger.warning("banco_questoes falhou: %s", type(exc).__name__)
            return ToolResult(content="O banco de questões está indisponível agora. Siga criando as questões você mesmo.", success=False)
        return ToolResult(content=texto, success=ok)

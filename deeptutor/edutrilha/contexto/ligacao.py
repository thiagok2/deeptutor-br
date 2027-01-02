"""Ligação do contexto da conversa ao turno (design §3.1). Falha aberta: erro aqui nunca derruba o chat.

Dois passos, cada um chamado por uma linha do upstream:

* ``aplicar``  (``apply_learning_policy``): decide pelo papel da tela (``edutrilha/papel.py``); valida a seleção que veio em ``config.edutrilha_contexto`` e a
  guarda como ``edutrilha_selecao`` (só identificadores). Todo valor vindo do cliente com o nome do
  bloco é descartado: o texto nunca vem do navegador (P1).
* ``juntar``   (``executor``): monta o texto na hora, a partir da Ficha do servidor, e o junta ao
  ``learner_profile_prompt``. O texto não é gravado com o turno; só os identificadores.
"""

from __future__ import annotations

import logging
from typing import Any

from deeptutor.edutrilha import catalogo
from deeptutor.edutrilha.contexto.avaliacao import ler_estacao
from deeptutor.edutrilha.contexto.bloco import montar_bloco
from deeptutor.edutrilha.contexto.selecao import Selecao
from deeptutor.edutrilha.papel import (  # noqa: F401  (MODO_*: nomes usados pela tela e pelos testes)
    MODO_CHAVE,
    MODO_NORMAS,
    MODO_PROFESSOR,
    Papel,
    alcance,
    modo_pedido,
    papel_da_tela,
    usa_contexto,
)

logger = logging.getLogger(__name__)

CHAVE = "edutrilha_selecao"
# Teto de rodadas do turno (lido pelo executor e por ``AgenticLoopPipeline.effective_max_rounds``). Só o servidor põe.
CHAVE_TETO = "edutrilha_teto_rodadas"
CHAVES_PROIBIDAS = (CHAVE, "edutrilha_contexto_bloco", CHAVE_TETO)


def _selecao_para_dict(s: Selecao) -> dict[str, str]:
    return {k: v for k, v in (("turma_id", s.turma_id), ("componente", s.componente), ("faixa", s.faixa)) if v}


def destino(papel: Papel, payload: dict[str, Any]) -> tuple[str | None, Selecao | None]:
    """Para onde o turno vai: ``(parceiro, seleção)``. A seleção é ``None`` quando o turno não leva turma.

    Um lugar só, usado pelo turno (``aplicar``) e pela tela (``/contexto/parceiro``), para que o parceiro mostrado
    seja sempre o que responde (spec 20261226-1810). Normas da rede, se pedidas e se a rede tem; senão turma e
    estação (docente, ou gestor no modo professor); senão o parceiro do gestor.
    """
    if modo_pedido(payload) == MODO_NORMAS:
        normas = catalogo.normas_da_rede(papel)
        if normas:
            return normas, None
    if not usa_contexto(papel, payload):
        return catalogo.parceiro_do_gestor(papel), None
    selecao = Selecao.de_dict((payload.get("config") or {}).get("edutrilha_contexto"))
    return _parceiro_da_turma(papel, selecao), selecao


def aplicar(policy: dict[str, Any] | None, payload: dict[str, Any]) -> dict[str, Any]:
    """Decide o destino do turno pelo papel da tela (spec 20261226-1810, D8). O navegador só pede; o servidor decide."""
    limpo = {k: v for k, v in payload.items() if k not in CHAVES_PROIBIDAS}
    try:
        if not (policy and policy.get("guiada")):
            return limpo
        leitura = _leitura_pelo_documento(payload)
        if leitura:
            # Leitura imersiva (spec 20270101-1638): o documento aberto responde, pelas ferramentas de leitura, com
            # teto de rodadas (custo); o parceiro não vê o PDF e responderia pelas bases.
            return {**limpo, "consult_partner_id": None, "partner_discussion_group_id": None, CHAVE_TETO: leitura}
        papel = papel_da_tela()
        parceiro, selecao = destino(papel, payload)
        if selecao is None:
            # Sem turma: só o parceiro (do gestor ou de normas); sem parceiro, o turno segue como está.
            return {**limpo, "consult_partner_id": parceiro, "partner_discussion_group_id": None} if parceiro else limpo
        if selecao.tem_turma and papel.e_gestor:
            registrar_consulta_do_gestor(papel, selecao.turma_id)
        # O parceiro vem do de/para pela turma, nunca do navegador: o valor do cliente é descartado.
        return {
            **limpo,
            CHAVE: _selecao_para_dict(selecao),
            "consult_partner_id": parceiro,
            "partner_discussion_group_id": None,
        }
    except Exception:
        logger.warning("contexto: erro inesperado ao ler a seleção; turno segue sem contexto", exc_info=True)
        return limpo


def _turno_de_leitura(payload: dict[str, Any]) -> bool:
    """Turno com um material aberto na Leitura imersiva."""
    return bool(str(payload.get("reading_material_id") or payload.get("readingMaterialId") or "").strip())


def _leitura_pelo_documento(payload: dict[str, Any]) -> int:
    """Teto de rodadas quando o documento aberto responde; ``0`` quando o turno segue o caminho de sempre.

    Chave no ``cota.json`` do sistema (``leitura_pelo_documento``, ``leitura_max_rodadas``): desligar volta ao
    parceiro sem deploy.
    """
    if not _turno_de_leitura(payload):
        return 0
    from deeptutor.edutrilha.cota.config import carregar

    cfg = carregar()
    return max(1, int(cfg.leitura_max_rodadas)) if cfg.leitura_pelo_documento else 0


_consultas_registradas: set[tuple[str, str, str]] = set()


def registrar_consulta_do_gestor(papel: Papel, turma_id: str) -> None:
    """Registra a turma que um gestor usou no modo professor (spec 20261226-1810, R7).

    Uma vez por papel, turma e dia (memória do processo), e só turma do alcance. O gestor vai para o log de auditoria
    (``log_usage``); o administrador como gestor da rede, que ``log_usage`` não grava, vai para o log do servidor.
    Erro nunca derruba o turno.
    """
    try:
        from datetime import date

        chave = (str(papel.chave), turma_id, date.today().isoformat())
        if not papel.chave or chave in _consultas_registradas:
            return
        ficha = alcance(papel)
        turma = next((t for t in (ficha.turmas if ficha else ()) if t.turma_id == turma_id), None)
        if turma is None:
            return
        _consultas_registradas.add(chave)
        if papel.como_rede:
            logger.info("contexto: administrador como gestor da rede %s consultou a turma %s", papel.rede_id, turma_id)
            return
        from deeptutor.multi_user.audit import log_usage

        log_usage("edutrilha_turma", turma_id, "consulta_do_gestor", {"escola_id": turma.escola_id})
    except Exception:
        logger.warning("contexto: não consegui registrar a consulta do gestor", exc_info=False)


def _parceiro_da_turma(papel: Papel, selecao: Selecao) -> str | None:
    """Especialista do catálogo para a seleção; ``None`` em qualquer dúvida (o chat segue sem especialista)."""
    try:
        if not selecao.tem_turma:
            return None
        pid = catalogo.especialista_da_turma(alcance(papel), selecao)
        if not pid:
            return None
        # O parceiro precisa existir e estar atribuído a quem pergunta; senão o chat
        # segue normal (sem isso, cada pergunta da turma terminaria em erro de consulta).
        from deeptutor.multi_user.partner_access import visible_partner_cards

        if not any(p.get("partner_id") == pid for p in visible_partner_cards()):
            logger.info("contexto: parceiro %s não existe ou não está atribuído; chat segue sem especialista", pid)
            return None
        return pid
    except Exception:
        logger.warning("contexto: erro ao resolver o parceiro; turno segue sem especialista", exc_info=True)
        return None


def ficha_da_conta(user_id: str):
    """Ficha do professor logado (cache da própria Ficha) ou ``None``."""
    from deeptutor.edutrilha import ficha as ficha_mod
    from deeptutor.multi_user.identity import get_user_by_id
    from deeptutor.multi_user.paths import get_path_service_for_scope, scope_for_user

    found = get_user_by_id(user_id)
    eid = found[1].get("edutrilha_id") if found else None
    if not eid:
        return None
    raiz = get_path_service_for_scope(scope_for_user(user_id, is_admin=False)).get_user_root()
    return ficha_mod.ficha_do_professor(eid, raiz=raiz)


def texto_do_contexto(
    papel: Papel, selecao_bruta: dict[str, Any], mensagem: str = "", autor_id: str | None = None
) -> str:
    """O bloco do contexto: lê o alcance do papel da tela; o caderno criado fica com ``autor_id`` (a conta real).

    ``autor_id`` difere da conta do papel quando o administrador vê como alguém (o caderno fica com ele).
    """
    from deeptutor.edutrilha.contexto.alcance import recortar

    ficha = alcance(papel)
    selecao = Selecao.de_dict(selecao_bruta)
    dados = ler_estacao(ficha, selecao) if selecao.tem_estacao else None
    # Gestor: o bloco fala só da turma escolhida e da escola dela (D3); o docente segue com a Ficha inteira.
    ficha_do_bloco = recortar(ficha, selecao.turma_id) if papel.e_gestor else ficha
    bloco = montar_bloco(ficha_do_bloco, selecao, dados, papel.perfil or "DOCENTE")
    # Aluno citado pelo nome na mensagem: o PEI dele (só a parte pedagógica) entra no contexto.
    from deeptutor.edutrilha.contexto.pei import ler_pei_dos_citados

    quinzena = _linhas_da_quinzena(ficha, selecao)
    if quinzena:
        bloco = f"{bloco}\n\n{quinzena}" if bloco else quinzena
    pei = ler_pei_dos_citados(ficha, selecao, mensagem)
    if pei:
        bloco = f"{bloco}\n\n{pei}" if bloco else pei
    # Pedido de questões/exercícios/simulado: o caderno do banco já vai montado (banco_questoes/pedido.py).
    from deeptutor.edutrilha.banco_questoes import pedido as pedido_mod
    from deeptutor.edutrilha.banco_questoes.pedido import bloco_do_pedido

    caderno = bloco_do_pedido(user_id=autor_id or papel.conta or "", mensagem=mensagem, selecao=selecao, dados=dados, ficha=ficha)
    if caderno:
        bloco = f"{bloco}\n\n{caderno}" if bloco else caderno
    else:
        # Sem caderno: uma dica curta da rota da pergunta (base, plano, adaptação, registro). A mensagem não é tocada.
        try:
            dica = pedido_mod.dica_de_rota(pedido_mod.rotear(mensagem))
        except Exception:
            dica = ""
        if dica:
            bloco = f"{bloco}\n\n{dica}" if bloco else dica
    return bloco


def _linhas_da_quinzena(ficha: Any, selecao: Selecao) -> str:
    """Ano leve ou de conteúdo: a quinzena da vez entra no contexto (spec 20261227-1700, D6). Falha aberta."""
    try:
        turma = next((t for t in getattr(ficha, "turmas", ()) if t.turma_id == selecao.turma_id), None) if selecao.tem_turma else None
        if turma is None:
            return ""
        from deeptutor.edutrilha.pratica.anos import tipo_do_ano
        from deeptutor.edutrilha.quinzena import modelo as quinzena_mod

        if tipo_do_ano(turma.ano_escolar) not in ("leve", "conteudo"):
            return ""
        from deeptutor.edutrilha.contexto.turma import inicio_do_ano_letivo

        componentes = [selecao.componente] if selecao.componente in ("MT", "LP") else ["MT", "LP"]
        return "\n".join(quinzena_mod.linhas_do_contexto(turma.ano_escolar, componentes, inicio_do_ano_letivo(turma.turma_id)))
    except Exception:
        logger.warning("contexto: sem a quinzena da vez; turno segue sem ela", exc_info=True)
        return ""


def _registrar_conversa(conta: str, selecao_bruta: Any) -> None:
    """Uso do professor (spec 20261227-1700, D7): a conversa com turma conta uma vez por dia. Falha aberta."""
    selecao = Selecao.de_dict(selecao_bruta)
    if not selecao.tem_turma:
        return
    from deeptutor.edutrilha.uso.registrar import registrar

    registrar("conversa", conta=conta, turma_id=selecao.turma_id)


def juntar(atual: str, payload: dict[str, Any]) -> str:
    """``atual`` + o bloco do contexto, ou ``atual`` sem mudança em qualquer dúvida. Síncrona (pode ler o banco)."""
    try:
        if CHAVE not in payload:
            return atual
        from deeptutor.multi_user.context import get_current_user

        papel = papel_da_tela()
        if not (papel.e_docente or papel.e_gestor):
            return atual
        mensagem = str(payload.get("content") or payload.get("message") or "")
        texto = texto_do_contexto(papel, payload.get(CHAVE) or {}, mensagem, autor_id=get_current_user().id)
        _registrar_conversa(get_current_user().id, payload.get(CHAVE) or {})
        if not texto:
            return atual
        return f"{atual}\n\n{texto}" if atual else texto
    except Exception:
        logger.warning("contexto: erro inesperado; turno segue sem contexto", exc_info=True)
        return atual

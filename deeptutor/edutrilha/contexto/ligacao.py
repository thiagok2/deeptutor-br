"""Ligação do contexto da conversa ao turno (design §3.1). Falha aberta: erro aqui nunca derruba o chat.

Dois passos, cada um chamado por uma linha do upstream:

* ``aplicar``  (``apply_learning_policy``): só para o docente; valida a seleção que veio em ``config.edutrilha_contexto`` e a
  guarda como ``edutrilha_selecao`` (só identificadores). Todo valor vindo do cliente com o nome do
  bloco é descartado: o texto nunca vem do navegador (P1).
* ``juntar``   (``executor``): monta o texto na hora, a partir da Ficha do servidor, e o junta ao
  ``learner_profile_prompt``. O texto não é gravado com o turno; só os identificadores.
"""

from __future__ import annotations

import logging
from typing import Any

from deeptutor.edutrilha.contexto.avaliacao import ler_estacao
from deeptutor.edutrilha.contexto.bloco import montar_bloco
from deeptutor.edutrilha.contexto.selecao import Selecao

logger = logging.getLogger(__name__)

CHAVE = "edutrilha_selecao"
CHAVES_PROIBIDAS = (CHAVE, "edutrilha_contexto_bloco")


def _selecao_para_dict(s: Selecao) -> dict[str, str]:
    return {k: v for k, v in (("turma_id", s.turma_id), ("componente", s.componente), ("faixa", s.faixa)) if v}


PERFIS_COM_CONTEXTO = frozenset({"DOCENTE"})  # o recurso é do docente; o gestor que dá aula o usa pelo modo professor
# O gestor que também dá aula escolhe na tela "Como professor"; o turno chega com este valor em ``config``.
MODO_CHAVE = "edutrilha_modo"
MODO_PROFESSOR = "professor"


def e_docente() -> bool:
    from deeptutor.edutrilha.politica_docente import perfil_da_conta
    from deeptutor.edutrilha.ver_como import conta_da_tela

    conta = conta_da_tela()
    return conta is not None and perfil_da_conta(conta) in PERFIS_COM_CONTEXTO


def gestor_da_aula(user_id: str) -> bool:
    """Gestor com turmas na Ficha (dá aula também): pode usar o modo professor. Erro: ``False``."""
    try:
        from deeptutor.edutrilha.gestor.acesso import e_gestor

        if not e_gestor(user_id):
            return False
        ficha = ficha_da_conta(user_id)
        return bool(ficha is not None and ficha.turmas)
    except Exception:
        logger.warning("contexto: não foi possível saber se o gestor dá aula", exc_info=False)
        return False


def ve_turmas() -> bool:
    """Quem lê as turmas pela API do contexto: o docente e o gestor que dá aula (só as turmas da sua Ficha)."""
    from deeptutor.edutrilha.ver_como import conta_da_tela

    conta = conta_da_tela()
    return conta is not None and (e_docente() or gestor_da_aula(conta))


def _como_professor(payload: dict[str, Any]) -> bool:
    """O gestor pediu o modo professor e de fato dá aula (conferido no servidor, nunca só pelo navegador)."""
    from deeptutor.edutrilha.ver_como import conta_da_tela

    if (payload.get("config") or {}).get(MODO_CHAVE) != MODO_PROFESSOR:
        return False
    conta = conta_da_tela()
    return conta is not None and gestor_da_aula(conta)


def aplicar(policy: dict[str, Any] | None, payload: dict[str, Any]) -> dict[str, Any]:
    limpo = {k: v for k, v in payload.items() if k not in CHAVES_PROIBIDAS}
    try:
        if not (policy and policy.get("guiada")):
            return limpo
        if not e_docente() and not _como_professor(payload):
            return _rota_do_gestor(limpo)
        bruto = (payload.get("config") or {}).get("edutrilha_contexto")
        selecao = Selecao.de_dict(bruto)
        # O parceiro vem do de/para pela turma, nunca do navegador: o valor do cliente é descartado.
        return {
            **limpo,
            CHAVE: _selecao_para_dict(selecao),
            "consult_partner_id": _parceiro_da_turma(selecao),
            "partner_discussion_group_id": None,
        }
    except Exception:
        logger.warning("contexto: erro inesperado ao ler a seleção; turno segue sem contexto", exc_info=True)
        return limpo


def _rota_do_gestor(limpo: dict[str, Any]) -> dict[str, Any]:
    """Gestor: a conversa vai direto ao parceiro da sua rede (concedido no login); sem parceiro, segue como está."""
    from deeptutor.edutrilha.gestor.acesso import parceiro_do_turno
    from deeptutor.edutrilha.ver_como import conta_da_tela

    conta = conta_da_tela()
    pid = parceiro_do_turno(conta) if conta else None
    if not pid:
        return limpo
    return {**limpo, "consult_partner_id": pid, "partner_discussion_group_id": None}


def _parceiro_da_turma(selecao: Selecao) -> str | None:
    """Parceiro do de/para para a seleção; ``None`` em qualquer dúvida (o chat segue sem especialista)."""
    try:
        if not selecao.tem_turma:
            return None
        from deeptutor.edutrilha.contexto.parceiro import parceiro_da_selecao
        from deeptutor.edutrilha.ver_como import conta_da_tela

        conta = conta_da_tela()
        pid = parceiro_da_selecao(ficha_da_conta(conta) if conta else None, selecao)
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
    user_id: str, selecao_bruta: dict[str, Any], mensagem: str = "", autor_id: str | None = None
) -> str:
    """O bloco do contexto: lê a Ficha de ``user_id`` (a conta da tela); o caderno criado fica com ``autor_id``.

    ``autor_id`` é a conta real; difere de ``user_id`` quando o administrador vê como alguém (o caderno fica com ele).
    """
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    ficha = ficha_da_conta(user_id)
    selecao = Selecao.de_dict(selecao_bruta)
    dados = ler_estacao(ficha, selecao) if selecao.tem_estacao else None
    bloco = montar_bloco(ficha, selecao, dados, perfil_da_conta(user_id) or "DOCENTE")
    # Aluno citado pelo nome na mensagem: o PEI dele (só a parte pedagógica) entra no contexto.
    from deeptutor.edutrilha.contexto.pei import ler_pei_dos_citados

    pei = ler_pei_dos_citados(ficha, selecao, mensagem)
    if pei:
        bloco = f"{bloco}\n\n{pei}" if bloco else pei
    # Pedido de questões/exercícios/simulado: o caderno do banco já vai montado (banco_questoes/pedido.py).
    from deeptutor.edutrilha.banco_questoes import pedido as pedido_mod
    from deeptutor.edutrilha.banco_questoes.pedido import bloco_do_pedido

    caderno = bloco_do_pedido(user_id=autor_id or user_id, mensagem=mensagem, selecao=selecao, dados=dados, ficha=ficha)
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


def juntar(atual: str, payload: dict[str, Any]) -> str:
    """``atual`` + o bloco do contexto, ou ``atual`` sem mudança em qualquer dúvida. Síncrona (pode ler o banco)."""
    try:
        if CHAVE not in payload:
            return atual
        from deeptutor.edutrilha.ver_como import conta_da_tela
        from deeptutor.multi_user.context import get_current_user

        conta = conta_da_tela()
        if conta is None:
            return atual
        mensagem = str(payload.get("content") or payload.get("message") or "")
        texto = texto_do_contexto(conta, payload.get(CHAVE) or {}, mensagem, autor_id=get_current_user().id)
        if not texto:
            return atual
        return f"{atual}\n\n{texto}" if atual else texto
    except Exception:
        logger.warning("contexto: erro inesperado; turno segue sem contexto", exc_info=True)
        return atual

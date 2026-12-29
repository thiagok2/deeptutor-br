"""O que um professor ou gestor pode fazer no Tutor (spec home guiada).

O molde "aprendiz" do upstream é um contrato fechado, feito para crianças, e
não serve aqui (design, seção 5). Esta política é do fork e entra pela ligação
em ``multi_user/learning_access.py``. O resto do bloqueio (cortar ferramentas,
busca na web, base de conhecimento e parceiros; recusar modo fora da lista)
é do próprio upstream.

Cada perfil do EduTrilha tem a sua linha em ``POLITICA_POR_PERFIL``. Hoje os
três são iguais; para dar mais ao gestor da rede basta trocar uma linha.
"""

from __future__ import annotations

import logging
from copy import deepcopy
from typing import Any

from deeptutor.edutrilha.auth import ROLE_PRIORITY

logger = logging.getLogger(__name__)

POLITICA_DOCENTE: dict[str, Any] = {
    "age_band": "",
    "locked_persona": "",  # sem o tutor socrático do molde infantil
    "allowed_capabilities": ["chat", "deep_question", "mastery_path"],
    "default_capability": "chat",
    # ``books``: ler os livros publicados pela equipe (spec 20261228-0008, D2); criar fica fechado por perfil
    # (``livros/publicacao.py``).
    "allowed_surfaces": ["chat", "books"],
    # Marca a conta da home guiada (lida por ``superficie_das_bases``).
    "guiada": True,
    "reading": {"allow_upload": True, "material_ids": [], "extensions": []},
}

# Aluno da Prática (specs/20261227-0037-pratica-do-aluno, D1 e D2): nenhum modo de IA e nenhuma superfície do
# upstream. Cuidado: o upstream lê ``allowed_surfaces or ["chat", "reading"]``, então lista VAZIA libera chat e leitura.
# Por isso a lista tem só uma superfície que nenhuma rota do upstream usa.
PERFIL_ALUNO = "ALUNO"
SUPERFICIE_DO_ALUNO = "pratica"
POLITICA_ALUNO: dict[str, Any] = {
    "age_band": "",
    "locked_persona": "",
    "allowed_capabilities": [],  # todo turno de chat é recusado (``apply_learning_policy``)
    "default_capability": "",
    "allowed_surfaces": [SUPERFICIE_DO_ALUNO],
    "reading": {"allow_upload": False, "material_ids": [], "extensions": []},
}

POLITICA_POR_PERFIL: dict[str, dict[str, Any]] = {
    "DOCENTE": POLITICA_DOCENTE,
    "GESTOR_ESCOLAR": POLITICA_DOCENTE,  # hoje igual ao docente
    "GESTOR_REDE": POLITICA_DOCENTE,  # hoje igual ao docente
    PERFIL_ALUNO: POLITICA_ALUNO,
}
PERFIL_PADRAO = "DOCENTE"  # o mais restrito entre os professores; vale para conta sem perfil gravado (nunca para aluno)


def perfil_da_conta(user_id: str) -> str | None:
    """Perfil do EduTrilha da conta vinculada, ou ``None`` se ela não é vinculada."""
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(user_id)
    if found is None:
        return None
    _, record = found
    if not record.get("edutrilha_id"):
        return None
    perfil = str(record.get("edutrilha_role") or "")
    if perfil == PERFIL_ALUNO:
        return PERFIL_ALUNO  # nunca cai no padrão DOCENTE: isso daria o chat ao aluno
    return perfil if perfil in ROLE_PRIORITY else PERFIL_PADRAO


def politica_da_conta(user_id: str) -> dict[str, Any] | None:
    """Política da conta vinculada que não é administradora; senão ``None``."""
    from deeptutor.multi_user.identity import get_user_by_id

    perfil = perfil_da_conta(user_id)
    if perfil is None:
        return None
    found = get_user_by_id(user_id)
    if found is not None and found[1].get("role") == "admin":
        return None
    return deepcopy(POLITICA_POR_PERFIL.get(perfil, POLITICA_DOCENTE))


def superficie_dos_cadernos() -> str:
    """Cadernos e notas: só a conta da home guiada os usa; as demais seguem o upstream (bloqueado)."""
    from deeptutor.multi_user.learning_access import current_learning_policy

    policy = current_learning_policy()
    if policy is not None and policy.get("guiada"):
        return "chat"
    return ""


def superficie_das_bases() -> str:
    """Superfície da leitura da lista de bases de conhecimento.

    O chat abre perguntando quais bases existem e não deixa enviar a primeira
    mensagem sem essa resposta. O upstream manda essa leitura para ``reading``,
    que o professor não tem; sem este desvio ele recebia "Falha ao carregar
    bases de conhecimento". A resposta continua filtrada pela política (sem
    bases), então o desvio não abre nada.
    """
    from deeptutor.multi_user.learning_access import current_learning_policy

    policy = current_learning_policy()
    if policy is not None and policy.get("guiada"):
        return "chat"
    return "reading"


def conceder_modelo(user_id: str) -> bool:
    """Concede à conta o modelo ativo do Administrador (``models.llm``).

    Conta que não é administradora só enxerga os modelos concedidos; sem isso
    o chat não responde. Refeita a cada login, então uma troca de modelo do
    Administrador vale no próximo login de cada pessoa.
    """
    from deeptutor.multi_user.grants import save_grant
    from deeptutor.multi_user.model_access import admin_catalog

    llm = admin_catalog().get("services", {}).get("llm", {})
    profile_id = str(llm.get("active_profile_id") or "")
    model_id = str(llm.get("active_model_id") or "")
    if not profile_id or not model_id:
        logger.warning("Sem modelo ativo do Administrador: o professor ficará sem modelo")
        return False
    from deeptutor.edutrilha.catalogo import parceiros_para_conceder, refeitos_no_login
    from deeptutor.multi_user.grants import load_grant

    # Os especialistas que o Administrador atribuiu à mão ficam; antes o login os apagava
    # (spec 20261223-0859-acesso-por-perfil). Os do catálogo (do gestor, especialistas, normas da rede) são refeitos
    # a cada login, pelo vínculo de hoje (spec 20261226-1810, D10).
    refeitos = refeitos_no_login()
    atribuidos = [
        pid
        for item in (load_grant(user_id).get("partners") or [])
        if (pid := str(item.get("partner_id") or item.get("id") or "").strip()) and pid not in refeitos
    ]
    do_catalogo = parceiros_para_conceder(user_id)
    # O do gestor vem primeiro (é o que a conversa dele usa); depois os atribuídos e o resto do catálogo.
    do_gestor = [pid for pid in do_catalogo if pid in refeitos.do_gestor]
    parceiros = [*do_gestor, *atribuidos, *do_catalogo]
    save_grant(
        user_id,
        {
            "models": {"llm": [{"profile_id": profile_id, "model_ids": [model_id]}]},
            # O gestor recebe primeiro o parceiro da sua rede (é o que a conversa dele usa).
            "partners": [{"partner_id": pid} for pid in dict.fromkeys(parceiros)],
            "enabled_tools": [],
            "mcp_tools": [],
            "cli_apps": [],
            "exec_enabled": False,
        },
    )
    return True

"""O administrador vê o Tutor como uma pessoa (specs/20261223-1021-ver-como-pessoa).

Não é "entrar como": o administrador continua ele mesmo. O que muda é **de quem é a tela** — perfil, política, Ficha,
turmas e parceiro. Todo o código do EduTrilha que lê esses dados pergunta uma coisa só::

    conta_da_tela()   # a própria conta; a da pessoa vista, para o administrador; ou None

Escrita (histórico, memória, cadernos, cota) continua com a conta real (``get_current_user()``).

A escolha fica no servidor, por administrador, e vale por ``VALIDADE``. Início, sorteio e fim vão para a auditoria.

Há uma segunda forma, exclusiva com a primeira (spec 20261226-1810, D9): **como gestor da rede**. O administrador
escolhe uma rede, sem pessoa, e a tela passa a ter o papel de gestor dela (``rede_vista``; ver ``edutrilha/papel.py``).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import logging
from pathlib import Path
import random
from typing import Any

logger = logging.getLogger(__name__)

VALIDADE = timedelta(hours=8)
GRUPOS = {"professor": frozenset({"DOCENTE"}), "gestor": frozenset({"GESTOR_ESCOLAR", "GESTOR_REDE"})}
TENTATIVAS_DO_SORTEIO = 15  # o professor sorteado precisa ter turmas; cada tentativa lê a Ficha


class VerComoRecusado(ValueError):
    """Pedido inválido: quem pede não é administrador, ou a conta não pode ser vista."""


def _arquivo(admin_id: str) -> Path:
    from deeptutor.multi_user import paths

    return paths.SYSTEM_ROOT / "edutrilha" / "ver_como" / f"{admin_id}.json"


def _conta(conta_id: str) -> dict[str, Any] | None:
    """A conta que pode ser vista: ligada ao EduTrilha, ativa e não administradora; senão ``None``."""
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(conta_id)
    if found is None:
        return None
    rec = found[1]
    if not rec.get("edutrilha_id") or rec.get("role") == "admin" or rec.get("disabled"):
        return None
    return {"username": found[0], **rec}


def _registrar(acao: str, conta_id: str | None, **extra: Any) -> None:
    from deeptutor.multi_user.audit import log_admin_action

    log_admin_action(f"edutrilha.ver_como.{acao}", target_user_id=conta_id, summary=extra or None)


# --- a pergunta que o resto do código faz -----------------------------------------------------


def _escolha(admin_id: str) -> dict[str, Any] | None:
    """A escolha guardada e ainda válida (``conta`` ou ``rede``), ou ``None``."""
    try:
        dados = json.loads(_arquivo(admin_id).read_text(encoding="utf-8"))
        desde = datetime.fromisoformat(str(dados["desde"]))
    except FileNotFoundError:
        return None
    except Exception:
        logger.warning("ver como: escolha ilegível; volta à tela do administrador", exc_info=False)
        return None
    if datetime.now(timezone.utc) - desde > VALIDADE:
        return None
    return dados


def pessoa_vista(admin_id: str) -> str | None:
    """A conta que o administrador está vendo, ou ``None`` (sem escolha, vencida ou conta que não vale mais)."""
    conta_id = str((_escolha(admin_id) or {}).get("conta") or "")
    return conta_id if conta_id and _conta(conta_id) is not None else None


def rede_vista(admin_id: str) -> str | None:
    """A rede que o administrador escolheu para usar como gestor dela, ou ``None``."""
    return str((_escolha(admin_id) or {}).get("rede") or "") or None


def conta_da_tela() -> str | None:
    """De quem são o perfil, a política, a Ficha e o parceiro desta tela."""
    from deeptutor.multi_user.context import get_current_user

    user = get_current_user()
    return pessoa_vista(user.id) if user.is_admin else user.id


def politica_vista(admin_id: str) -> dict[str, Any] | None:
    """A política da tela do administrador: a da pessoa vista, a do gestor da rede escolhida, ou ``None`` (tudo).

    Chamada por ``multi_user/learning_access.learning_policy_for_user`` (uma linha do fork no upstream).
    """
    from deeptutor.multi_user.learning_access import learning_policy_for_user

    from deeptutor.edutrilha.ferramentas.modo import modo_do_gestor
    from deeptutor.edutrilha.politica_docente import PERFIS_DE_GESTOR, perfil_da_conta, politica_da_conta, politica_do_perfil

    vista = pessoa_vista(admin_id)
    if vista:
        # Vendo um gestor, vale o modo que o administrador escolheu na tela (o dele, não o da pessoa; spec 20261229-0144).
        if perfil_da_conta(vista) in PERFIS_DE_GESTOR:
            return politica_da_conta(vista, modo=modo_do_gestor(admin_id, is_admin=True))
        return learning_policy_for_user(vista)
    if rede_vista(admin_id):
        return politica_do_perfil("GESTOR_REDE", modo_do_gestor(admin_id, is_admin=True))
    return None


def para_o_status(user_id: str, is_admin: bool) -> tuple[str | None, dict[str, Any] | None]:
    """Perfil da tela e quem é visto (pessoa ou rede), para o status de login (fora do contexto da requisição)."""
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    if not is_admin:
        return perfil_da_conta(user_id), None
    vista = pessoa_vista(user_id)
    if vista is not None:
        return perfil_da_conta(vista), resumo(vista)
    rede = rede_vista(user_id)
    if rede is not None:
        dados = resumo_da_rede(rede)
        # Mesmo formato da pessoa vista (a faixa e a home já o leem), com a rede junto e sem conta.
        return "GESTOR_REDE", {"conta_id": None, "nome": dados["nome"] if dados else "", "perfil": "GESTOR_REDE", "rede": dados}
    return perfil_da_conta(user_id), None


# --- iniciar, sortear, encerrar (só administrador; as rotas conferem) ----------------------------


def iniciar(admin_id: str, conta_id: str) -> dict[str, Any]:
    conta = _conta(conta_id)
    if conta is None:
        raise VerComoRecusado("Esta conta não pode ser vista: precisa estar ligada ao EduTrilha e ativa.")
    _gravar(admin_id, {"conta": conta_id})
    _registrar("inicio", conta_id)
    return resumo(conta_id)


def _gravar(admin_id: str, escolha: dict[str, str]) -> None:
    """Grava a escolha; uma só por administrador (pessoa ou rede), então uma substitui a outra."""
    arquivo = _arquivo(admin_id)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(json.dumps({**escolha, "desde": datetime.now(timezone.utc).isoformat()}), encoding="utf-8")


def iniciar_rede(admin_id: str, rede_id: str) -> dict[str, Any]:
    """Começa a usar o papel de gestor da rede (sem pessoa). Só rede ativa com turma."""
    rede = resumo_da_rede(rede_id)
    if rede is None or not rede.get("turmas"):
        raise VerComoRecusado("Esta rede não pode ser usada: precisa estar ativa e ter turmas.")
    _gravar(admin_id, {"rede": rede_id})
    _registrar("inicio_rede", None, rede=rede_id)
    return rede


def encerrar(admin_id: str) -> None:
    conta = pessoa_vista(admin_id)
    rede = rede_vista(admin_id)
    _arquivo(admin_id).unlink(missing_ok=True)
    if rede:
        _registrar("fim_rede", None, rede=rede)
    else:
        _registrar("fim", conta)


def _candidatos(grupo: str, atual: str | None) -> list[str]:
    """Contas do grupo em ordem sorteada; a pessoa vista agora vai por último ("sortear outro")."""
    from deeptutor.multi_user.identity import load_users

    perfis = GRUPOS[grupo]
    contas = [
        str(rec["id"])
        for rec in load_users().values()
        if str(rec.get("edutrilha_role") or "") in perfis and _conta(str(rec.get("id"))) is not None
    ]
    random.shuffle(contas)
    return sorted(contas, key=lambda c: c == atual)  # estável: só empurra a atual para o fim


def sortear(admin_id: str, grupo: str) -> dict[str, Any] | None:
    """Começa a ver como alguém do grupo (``professor``: docente com turmas; ``gestor``). ``None`` se não há ninguém."""
    if grupo not in GRUPOS:
        raise VerComoRecusado("Grupo desconhecido.")
    candidatos = _candidatos(grupo, atual=pessoa_vista(admin_id))
    for conta_id in candidatos[:TENTATIVAS_DO_SORTEIO]:
        if grupo == "professor" and not _tem_turmas(conta_id):
            continue
        return iniciar(admin_id, conta_id)
    return None


def _tem_turmas(conta_id: str) -> bool:
    try:
        from deeptutor.edutrilha.contexto.ligacao import ficha_da_conta

        ficha = ficha_da_conta(conta_id)
        return bool(ficha is not None and ficha.turmas)
    except Exception:
        return False


def resumo(conta_id: str | None) -> dict[str, Any] | None:
    """O que a faixa do alto mostra: nome e perfil da pessoa vista."""
    conta = _conta(conta_id) if conta_id else None
    if conta is None:
        return None
    return {
        "conta_id": conta_id,
        "nome": str(conta.get("full_name") or conta["username"]),
        "perfil": str(conta.get("edutrilha_role") or "DOCENTE"),
    }


# --- redes para o "como gestor da rede" (D9) -----------------------------------------------------


def redes_com_turma() -> list[dict[str, Any]] | None:
    """As redes ativas com turma, para a escolha (nome, UF, município, escolas e turmas). ``None``: banco fora."""
    from deeptutor.edutrilha.contexto.alcance import redes_com_turma as ler

    return ler()


def resumo_da_rede(rede_id: str) -> dict[str, Any] | None:
    """O que a faixa do alto mostra da rede escolhida; ``None`` se a rede não existe ou o banco não responde."""
    return next((r for r in (redes_com_turma() or []) if r["rede_id"] == rede_id), None)

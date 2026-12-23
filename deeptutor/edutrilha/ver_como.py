"""O administrador vê o Tutor como uma pessoa (specs/20261223-1021-ver-como-pessoa).

Não é "entrar como": o administrador continua ele mesmo. O que muda é **de quem é a tela** — perfil, política, Ficha,
turmas e parceiro. Todo o código do EduTrilha que lê esses dados pergunta uma coisa só::

    conta_da_tela()   # a própria conta; a da pessoa vista, para o administrador; ou None

Escrita (histórico, memória, cadernos, cota) continua com a conta real (``get_current_user()``).

A escolha fica no servidor, por administrador, e vale por ``VALIDADE``. Início, sorteio e fim vão para a auditoria.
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


def pessoa_vista(admin_id: str) -> str | None:
    """A conta que o administrador está vendo, ou ``None`` (sem escolha, vencida ou conta que não vale mais)."""
    try:
        dados = json.loads(_arquivo(admin_id).read_text(encoding="utf-8"))
        desde = datetime.fromisoformat(str(dados["desde"]))
        conta_id = str(dados["conta"])
    except FileNotFoundError:
        return None
    except Exception:
        logger.warning("ver como: escolha ilegível; volta à tela do administrador", exc_info=False)
        return None
    if datetime.now(timezone.utc) - desde > VALIDADE or _conta(conta_id) is None:
        return None
    return conta_id


def conta_da_tela() -> str | None:
    """De quem são o perfil, a política, a Ficha e o parceiro desta tela."""
    from deeptutor.multi_user.context import get_current_user

    user = get_current_user()
    return pessoa_vista(user.id) if user.is_admin else user.id


def para_o_status(user_id: str, is_admin: bool) -> tuple[str | None, dict[str, Any] | None]:
    """Perfil da tela e a pessoa vista, para o status de login (que não passa pelo contexto da requisição)."""
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    vista = pessoa_vista(user_id) if is_admin else None
    if is_admin and vista is None:
        return perfil_da_conta(user_id), None
    return perfil_da_conta(vista or user_id), resumo(vista)


# --- iniciar, sortear, encerrar (só administrador; as rotas conferem) ----------------------------


def iniciar(admin_id: str, conta_id: str) -> dict[str, Any]:
    conta = _conta(conta_id)
    if conta is None:
        raise VerComoRecusado("Esta conta não pode ser vista: precisa estar ligada ao EduTrilha e ativa.")
    arquivo = _arquivo(admin_id)
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    arquivo.write_text(
        json.dumps({"conta": conta_id, "desde": datetime.now(timezone.utc).isoformat()}), encoding="utf-8"
    )
    _registrar("inicio", conta_id)
    return resumo(conta_id)


def encerrar(admin_id: str) -> None:
    arquivo = _arquivo(admin_id)
    conta = pessoa_vista(admin_id)
    arquivo.unlink(missing_ok=True)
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

"""Rotas da cota: ``/api/edutrilha/cota``. Registradas em ``modules/manifests/server.json``.

Permissão **no servidor**: o professor só vê a própria cota; a equipe é do administrador
e do gestor de rede (o gestor escolar entra quando a Ficha existir). Zerar e dar mais
gravam no log de auditoria; se a auditoria falhar, a ação não é desfeita.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from deeptutor.edutrilha.cota import estado as estado_mod
from deeptutor.edutrilha.cota.verificacao import estado_da_conta
from deeptutor.multi_user.context import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter()

GESTORES_DA_EQUIPE = {"GESTOR_REDE"}  # + administrador; o gestor escolar depende da Ficha


class Zerar(BaseModel):
    alvo: Literal["janela", "semana", "ambas"]


class Extra(BaseModel):
    janela_uu: float = Field(ge=0, le=1e9)
    semana_uu: float = Field(ge=0, le=1e9)
    ate: float


def _quem():
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    user = get_current_user()
    return user, perfil_da_conta(user.id)


def _exige_equipe():
    user, funcao = _quem()
    if not (user.is_admin or funcao in GESTORES_DA_EQUIPE):
        raise HTTPException(status_code=403, detail="Sem permissão para ver a equipe.")
    return user


def _exige_admin():
    user, _ = _quem()
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Somente o administrador.")
    return user


def _raiz(user_id: str):
    """Mesma pasta que ``get_owner_path_service().get_user_root()`` vê quando o professor está logado."""
    from deeptutor.multi_user.paths import get_path_service_for_scope, scope_for_user

    return get_path_service_for_scope(scope_for_user(user_id, is_admin=False)).get_user_root()


def _contas_da_equipe() -> list[tuple[str, dict]]:
    from deeptutor.multi_user.identity import load_users

    return [
        (nome, rec)
        for nome, rec in load_users().items()
        if rec.get("edutrilha_id") and rec.get("role") != "admin" and not rec.get("disabled")
    ]


def _conta(user_id: str) -> tuple[str, dict]:
    for nome, rec in _contas_da_equipe():
        if rec.get("id") == user_id:
            return nome, rec
    raise HTTPException(status_code=404, detail="Professor não encontrado.")


def _auditar(acao: str, alvo: str, resumo: dict) -> None:
    try:
        from deeptutor.multi_user.audit import log_admin_action

        log_admin_action(acao, alvo, resumo)
    except Exception:
        logger.warning("cota: auditoria falhou (%s); a ação foi mantida", acao, exc_info=True)


@router.get("")
async def minha_cota():
    user, funcao = _quem()
    return estado_da_conta(user.id, funcao, raiz=None if user.is_admin else _raiz(user.id), admin=user.is_admin)


def _exige_alcance(ator, rec: dict) -> None:
    """Gestor de rede só mexe em professor da própria rede (a mesma regra da Ficha)."""
    from deeptutor.edutrilha.ficha.api import na_rede_do_ator

    if not na_rede_do_ator(ator, rec["edutrilha_id"]):
        raise HTTPException(status_code=404, detail="Professor não encontrado.")


@router.get("/equipe")
async def equipe():
    from deeptutor.edutrilha.ficha.api import na_rede_do_ator

    ator = _exige_equipe()
    linhas = []
    for nome, rec in _contas_da_equipe():
        if not na_rede_do_ator(ator, rec["edutrilha_id"]):
            continue
        funcao = str(rec.get("edutrilha_role") or "DOCENTE")
        est = estado_da_conta(rec["id"], funcao, raiz=_raiz(rec["id"]))
        linhas.append(
            {
                "id": rec["id"],
                "nome": str(rec.get("full_name") or nome),
                "funcao": funcao,
                **{k: est.get(k) for k in ("janela_pct", "semana_pct", "bloqueado", "janela_renova_em", "semana_renova_em")},
            }
        )
    linhas.sort(key=lambda l: -(l.get("semana_pct") or 0))
    return {"professores": linhas}


@router.post("/{user_id}/zerar")
async def zerar(user_id: str, corpo: Zerar):
    ator = _exige_equipe()
    _, rec = _conta(user_id)
    _exige_alcance(ator, rec)
    estado_mod.zerar(user_id, corpo.alvo, time.time(), ator.username, raiz=_raiz(user_id))
    _auditar("cota_zerar", user_id, {"alvo": corpo.alvo})
    return {"ok": True}


@router.post("/{user_id}/extra")
async def dar_extra(user_id: str, corpo: Extra):
    ator = _exige_admin()
    _conta(user_id)
    raiz = _raiz(user_id)
    conta = estado_mod.ler(user_id, raiz=raiz)
    conta["extra"] = {"ate": corpo.ate, "janela_uu": corpo.janela_uu, "semana_uu": corpo.semana_uu}
    if not estado_mod.gravar(user_id, conta, raiz=raiz):
        raise HTTPException(status_code=500, detail="Não consegui gravar.")
    _auditar("cota_extra", user_id, {**conta["extra"], "por": ator.username})
    return {"ok": True}


@router.get("/historico")
async def historico():
    _exige_admin()
    try:
        from deeptutor.multi_user.audit import _audit_file

        arquivo = _audit_file()
        linhas = arquivo.read_text("utf-8").splitlines() if arquivo.exists() else []
    except Exception:
        logger.warning("cota: não consegui ler a auditoria", exc_info=True)
        return {"eventos": []}
    eventos = []
    for linha in reversed(linhas):
        try:
            ev = json.loads(linha)
        except ValueError:
            continue
        if str(ev.get("action", "")).startswith("cota_"):
            eventos.append(ev)
        if len(eventos) >= 200:
            break
    return {"eventos": eventos}

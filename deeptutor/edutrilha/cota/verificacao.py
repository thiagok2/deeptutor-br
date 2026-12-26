"""Bloqueio da cota no início de cada turno.

**Falha aberta**: só ``Bloqueio`` vira ``PermissionError``. Qualquer outro erro
(disco, registro de uso, configuração, relógio, bug) é registrado e o turno segue.
"""

from __future__ import annotations

from datetime import datetime
import logging
from pathlib import Path
import time
from typing import Any
from zoneinfo import ZoneInfo

from deeptutor.edutrilha.cota import config as cfgmod
from deeptutor.edutrilha.cota import estado as estado_mod
from deeptutor.edutrilha.cota import regras
from deeptutor.edutrilha.cota.medicao import CARACTERES_POR_TOKEN, uu_da_chamada, uu_total

logger = logging.getLogger(__name__)


class Bloqueio(Exception):
    """Decisão deliberada de barrar o turno (a única que chega ao professor)."""


def _hora(instante: float, fuso: str) -> str:
    d = datetime.fromtimestamp(instante, ZoneInfo(fuso))
    return d.strftime("%H:%M") if abs(instante - time.time()) < 20 * 3600 else d.strftime("%d/%m às %H:%M")


def mensagem_de_bloqueio(e: regras.Estado, fuso: str) -> str:
    quando = _hora(e.renova_em, fuso) if e.renova_em else "em breve"
    limite = "da janela de uso de algumas horas" if e.motivo == "janela" else "de uso da semana"
    return (
        f"Você chegou ao limite {limite}. O uso volta a liberar {quando}. "
        "Enquanto isso, você pode reler suas conversas e notas."
    )


def _uso(
    conta: dict[str, Any], agora: float, cfg: cfgmod.Config, raiz: Path | None = None
) -> tuple[float, float]:
    from deeptutor.services.llm.usage_ledger import usage_records

    ini_j = regras.inicio_de_contagem_janela(conta, agora, cfg)
    ini_s = regras.inicio_de_contagem_semana(conta, agora, cfg)
    menor = min(x for x in (ini_j, ini_s) if x is not None)
    pares = [
        (r["created_at"], r["summaries"][0])
        for r in usage_records(menor, agora + 1, path=raiz / "usage.sqlite3" if raiz else None)
        if r.get("summaries") and r["summaries"][0]
    ]
    uso_j = uu_total(pares, cfg.pesos, a_partir_de=ini_j) if ini_j is not None else 0.0
    return uso_j, uu_total(pares, cfg.pesos, a_partir_de=ini_s)


def _por_resposta(raiz: Path | None, agora: float, cfg: cfgmod.Config) -> list[float]:
    """UU de cada resposta (agrupadas por ``turn_id``), da mais antiga para a mais nova, nesta semana."""
    from deeptutor.services.llm.usage_ledger import usage_records

    ini = regras.inicio_da_semana(agora, cfg.fuso)
    grupos: dict[str, float] = {}
    for r in usage_records(ini, agora + 1, path=raiz / "usage.sqlite3" if raiz else None):
        resumo = (r.get("summaries") or [None])[0]
        if resumo:
            chave = str(r.get("turn_id") or r.get("activity_id"))
            grupos[chave] = grupos.get(chave, 0.0) + uu_da_chamada(resumo, cfg.pesos)
    return list(grupos.values())


def avaliar(user_id: str, funcao: str | None, payload: dict[str, Any], *, agora: float | None = None) -> None:
    """Levanta ``Bloqueio`` ou retorna. Pode levantar outros erros: ``verificar_turno`` os engole."""
    cfg = cfgmod.carregar()
    if not cfg.ativa:
        return
    agora = time.time() if agora is None else agora
    conta = estado_mod.ler(user_id)
    if regras.janela_vigente(conta, agora, cfg.janela_horas) is None:
        conta = estado_mod.abrir_janela(user_id, agora)  # a janela conta desde a primeira mensagem
    uso_j, uso_s = _uso(conta, agora, cfg)
    e = regras.estado(agora, uso_j, uso_s, conta, cfg, funcao)
    if e.bloqueado:
        raise Bloqueio(mensagem_de_bloqueio(e, cfg.fuso))
    pesado = len(str(payload.get("content") or "")) / CARACTERES_POR_TOKEN
    if cfg.por_mensagem_max_uu and pesado > cfg.por_mensagem_max_uu:
        raise Bloqueio(
            "Essa mensagem é grande demais. Envie só o trecho que importa e peça de forma mais específica."
        )


def verificar_turno(policy: dict[str, Any] | None, payload: dict[str, Any]) -> None:
    """Ponto único chamado por ``apply_learning_policy``. Nunca derruba o chat por erro de medição."""
    try:
        if not policy or not policy.get("guiada"):
            return  # só a conta da home guiada tem cota
        from deeptutor.edutrilha.politica_docente import perfil_da_conta
        from deeptutor.multi_user.context import get_current_user

        user = get_current_user()
        if user.is_admin:
            return
        avaliar(user.id, perfil_da_conta(user.id), payload)
    except Bloqueio as exc:
        raise PermissionError(str(exc)) from None
    except Exception:
        logger.warning("cota: erro inesperado; deixando o turno seguir", exc_info=True)


def estado_da_conta(
    user_id: str,
    funcao: str | None,
    *,
    raiz: Path | None = None,
    admin: bool = False,
    agora: float | None = None,
) -> dict[str, Any]:
    """Estado para o medidor e a tela da equipe. Só lê (não abre janela). Nunca levanta:
    com erro, devolve ``livre`` e ``erro: true`` (o medidor some, o uso segue)."""
    try:
        cfg = cfgmod.carregar()
        agora = time.time() if agora is None else agora
        if admin or not cfg.ativa:
            return {"ativa": cfg.ativa, "livre": True, "bloqueado": False}
        conta = estado_mod.ler(user_id, raiz=raiz)
        uso_j, uso_s = _uso(conta, agora, cfg, raiz)
        respostas: list[float] = []
        try:
            respostas = _por_resposta(raiz, agora, cfg)
        except Exception:
            logger.warning("cota: sem o detalhe por resposta", exc_info=True)
        recentes = [x for x in respostas[-20:] if x > 0]
        media = sum(recentes) / len(recentes) if recentes else None
        e = regras.estado(agora, uso_j, uso_s, conta, cfg, funcao, media_uu=media)
        limite_j = cfg.perfil_da_funcao(funcao)["janela_uu"]
        return {
            "ultima_resposta_pct": round(100 * respostas[-1] / limite_j, 1) if respostas and limite_j else None,
            "ativa": True,
            "livre": e.livre,
            "bloqueado": e.bloqueado,
            "motivo": e.motivo,
            "renova_em": e.renova_em,
            "janela_pct": round(e.janela_pct * 100),
            "semana_pct": round(e.semana_pct * 100),
            "janela_aberta": e.janela_aberta,
            "janela_renova_em": e.janela_renova_em,
            "semana_renova_em": e.semana_renova_em,
            "perguntas_janela": e.perguntas_janela,
            "perguntas_semana": e.perguntas_semana,
            "aviso": e.aviso,
            "mensagem": mensagem_de_bloqueio(e, cfg.fuso) if e.bloqueado else "",
            "conversa_longa_tokens": cfg.conversa_longa_tokens,
        }
    except Exception:
        logger.warning("cota: não consegui montar o estado de %s", user_id, exc_info=True)
        return {"ativa": False, "livre": True, "bloqueado": False, "erro": True}

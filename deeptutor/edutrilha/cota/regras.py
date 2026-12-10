"""Regras da cota: função pura, sem disco, sem relógio (o relógio entra como argumento)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from deeptutor.edutrilha.cota.config import Config

AVISO = 0.8


@dataclass(frozen=True)
class Estado:
    livre: bool  # administrador, cota desligada ou conta sem perfil
    bloqueado: bool = False
    motivo: str = ""  # "janela" | "semana" | "" (o que libera por último)
    renova_em: float | None = None
    janela_pct: float = 0.0
    semana_pct: float = 0.0
    janela_aberta: bool = False
    janela_renova_em: float | None = None
    semana_renova_em: float | None = None
    perguntas_janela: int | None = None
    perguntas_semana: int | None = None
    aviso: bool = False  # passou de 80% em algum limite


def inicio_da_semana(agora: float, fuso: str) -> float:
    """Segunda-feira 00:00 do fuso, em epoch UTC."""
    tz = ZoneInfo(fuso)
    d = datetime.fromtimestamp(agora, tz)
    segunda = (d - timedelta(days=d.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    return segunda.timestamp()


def fim_da_semana(agora: float, fuso: str) -> float:
    tz = ZoneInfo(fuso)
    ini = datetime.fromtimestamp(inicio_da_semana(agora, fuso), tz)
    return (ini + timedelta(days=7)).timestamp()  # calendário local: respeita mudança de horário


def janela_vigente(estado_conta: dict[str, Any], agora: float, horas: float) -> float | None:
    """Início da janela se ainda vale; ``None`` se não há ou se já passou (a próxima mensagem abre outra)."""
    inicio = estado_conta.get("janela_inicio")
    if not isinstance(inicio, (int, float)):
        return None
    return float(inicio) if agora < float(inicio) + horas * 3600 else None


def _maior(*valores: Any) -> float:
    return max((float(v) for v in valores if isinstance(v, (int, float))), default=0.0)


def inicio_de_contagem_janela(estado_conta: dict[str, Any], agora: float, cfg: Config) -> float | None:
    """A partir de quando contar o uso da janela (respeita a zeragem); ``None`` = sem janela aberta."""
    inicio = janela_vigente(estado_conta, agora, cfg.janela_horas)
    if inicio is None:
        return None
    return _maior(inicio, estado_conta.get("zerado_janela_em"))


def inicio_de_contagem_semana(estado_conta: dict[str, Any], agora: float, cfg: Config) -> float:
    return _maior(inicio_da_semana(agora, cfg.fuso), estado_conta.get("zerado_semana_em"))


def _limites(cfg: Config, funcao: str | None, estado_conta: dict[str, Any], agora: float) -> tuple[float, float]:
    perfil = cfg.perfil_da_funcao(funcao)
    janela, semana = perfil["janela_uu"], perfil["semana_uu"]
    extra = estado_conta.get("extra") or {}
    ate = extra.get("ate")
    if isinstance(ate, (int, float)) and agora < float(ate):
        janela += max(0.0, float(extra.get("janela_uu") or 0))
        semana += max(0.0, float(extra.get("semana_uu") or 0))
    return janela, semana


def estado(
    agora: float,
    uso_janela: float,
    uso_semana: float,
    estado_conta: dict[str, Any] | None,
    cfg: Config,
    funcao: str | None,
    *,
    admin: bool = False,
    media_uu: float | None = None,
) -> Estado:
    """Estado da cota de uma conta. ``uso_janela`` só vale se há janela vigente."""
    if admin or not cfg.ativa:
        return Estado(livre=True)
    conta = estado_conta or {}
    lim_j, lim_s = _limites(cfg, funcao, conta, agora)
    vigente = janela_vigente(conta, agora, cfg.janela_horas)
    aberta = vigente is not None
    usado_j = max(0.0, uso_janela) if aberta else 0.0
    usado_s = max(0.0, uso_semana)
    renova_j = vigente + cfg.janela_horas * 3600 if aberta else None
    renova_s = fim_da_semana(agora, cfg.fuso)

    estourou_j = aberta and usado_j >= lim_j
    estourou_s = usado_s >= lim_s
    motivo, renova = "", None
    if estourou_j or estourou_s:
        # o professor só volta quando liberam todos os limites estourados
        candidatos = [(renova_j, "janela")] * estourou_j + [(renova_s, "semana")] * estourou_s
        renova, motivo = max(candidatos, key=lambda c: c[0])

    media = media_uu if media_uu and media_uu > 0 else cfg.media_inicial_uu
    pj = usado_j / lim_j if lim_j else 0.0
    ps = usado_s / lim_s if lim_s else 0.0
    return Estado(
        livre=False,
        bloqueado=bool(motivo),
        motivo=motivo,
        renova_em=renova,
        janela_pct=min(pj, 1.0),
        semana_pct=min(ps, 1.0),
        janela_aberta=aberta,
        janela_renova_em=renova_j,
        semana_renova_em=renova_s,
        perguntas_janela=int(max(0.0, lim_j - usado_j) / media),
        perguntas_semana=int(max(0.0, lim_s - usado_s) / media),
        aviso=max(pj, ps) >= AVISO,
    )

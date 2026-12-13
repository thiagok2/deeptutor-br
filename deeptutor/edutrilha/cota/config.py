"""Configuração da cota. **Sempre ligada**: não há interruptor. Arquivo ausente ou quebrado usa os limites padrão; o arquivo só ajusta números."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import logging
from pathlib import Path
import time
from typing import Any

logger = logging.getLogger(__name__)

PESOS_PADRAO = {"entrada": 1.0, "cache": 0.1, "saida": 4.0}
PERFIL_PADRAO = {"janela_uu": 400_000.0, "semana_uu": 3_000_000.0}
CACHE_SEGUNDOS = 30.0


@dataclass(frozen=True)
class Config:
    ativa: bool = True  # sempre ligada (decisão de 13/12/2026); o administrador só ajusta os limites
    fuso: str = "America/Maceio"
    janela_horas: float = 5.0
    pesos: dict[str, float] = field(default_factory=lambda: dict(PESOS_PADRAO))
    por_mensagem_max_uu: float = 60_000.0
    media_inicial_uu: float = 10_000.0
    perfis: dict[str, dict[str, float]] = field(default_factory=lambda: {"padrao": dict(PERFIL_PADRAO)})
    perfil_por_funcao: dict[str, str] = field(default_factory=dict)

    def perfil_da_funcao(self, funcao: str | None) -> dict[str, float]:
        nome = self.perfil_por_funcao.get(funcao or "", "padrao")
        return self.perfis.get(nome) or self.perfis.get("padrao") or dict(PERFIL_PADRAO)


def _numero(valor: Any, padrao: float, *, minimo: float = 0.0) -> float:
    try:
        n = float(valor)
    except (TypeError, ValueError):
        return padrao
    return n if n == n and n >= minimo else padrao  # descarta NaN e negativos


def interpretar(bruto: Any) -> Config:
    """Converte o JSON em ``Config``; valor inválido cai no padrão, nunca levanta."""
    if not isinstance(bruto, dict):
        return Config()
    pesos = {k: _numero((bruto.get("pesos") or {}).get(k), v) for k, v in PESOS_PADRAO.items()}
    perfis: dict[str, dict[str, float]] = {}
    for nome, valores in (bruto.get("perfis") or {"padrao": {}}).items():
        if isinstance(valores, dict):
            perfis[str(nome)] = {
                "janela_uu": _numero(valores.get("janela_uu"), PERFIL_PADRAO["janela_uu"], minimo=1.0),
                "semana_uu": _numero(valores.get("semana_uu"), PERFIL_PADRAO["semana_uu"], minimo=1.0),
            }
    perfis.setdefault("padrao", dict(PERFIL_PADRAO))
    return Config(
        ativa=True,  # sem interruptor
        fuso=str(bruto.get("fuso") or "America/Maceio"),
        janela_horas=_numero(bruto.get("janela_horas"), 5.0, minimo=0.1),
        pesos=pesos,
        por_mensagem_max_uu=_numero(bruto.get("por_mensagem_max_uu"), 60_000.0),
        media_inicial_uu=_numero(bruto.get("media_inicial_uu"), 10_000.0, minimo=1.0),
        perfis=perfis,
        perfil_por_funcao={str(k): str(v) for k, v in (bruto.get("perfil_por_funcao") or {}).items()},
    )


_cache: dict[str, tuple[float, Config]] = {}


def carregar(caminho: Path | None = None, *, agora: float | None = None) -> Config:
    """Lê ``cota.json`` (cache de 30 s). Qualquer problema vira ``Config()`` (limites padrão, cota ligada)."""
    try:
        if caminho is None:
            # Configuração do SISTEMA (pasta do admin), igual para todos: o caminho do
            # usuário logado seria a pasta do próprio professor, que não tem o arquivo.
            from deeptutor.multi_user.paths import get_admin_path_service

            caminho = get_admin_path_service().get_settings_dir() / "cota.json"
        chave = str(caminho)
        t = time.time() if agora is None else agora
        guardado = _cache.get(chave)
        if guardado and t - guardado[0] < CACHE_SEGUNDOS:
            return guardado[1]
        cfg = interpretar(json.loads(caminho.read_text("utf-8"))) if caminho.exists() else Config()
        _cache[chave] = (t, cfg)
        return cfg
    except Exception:
        logger.warning("cota.json ilegível; usando os limites padrão", exc_info=True)
        return Config()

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
# Gestor: mesma lógica do professor, só ampliada (2×; spec 20261224-1643-custo-por-pergunta).
PERFIS_PADRAO = {"padrao": dict(PERFIL_PADRAO), "gestor": {"janela_uu": 800_000.0, "semana_uu": 6_000_000.0}}
FUNCAO_PADRAO = {"GESTOR_REDE": "gestor", "GESTOR_ESCOLAR": "gestor"}
CONVERSA_LONGA_TOKENS = 20_000.0
# Leitura imersiva (spec 20270101-1638): com um PDF aberto, o próprio documento responde (o parceiro não vê o PDF).
# Cada rodada reenvia o pedido inteiro (~15 mil tokens), então o custo cresce com as rodadas: o teto as segura.
LEITURA_MAX_RODADAS = 2
CACHE_SEGUNDOS = 30.0


@dataclass(frozen=True)
class Config:
    ativa: bool = True  # sempre ligada (decisão de 13/12/2026); o administrador só ajusta os limites
    fuso: str = "America/Maceio"
    janela_horas: float = 5.0
    pesos: dict[str, float] = field(default_factory=lambda: dict(PESOS_PADRAO))
    por_mensagem_max_uu: float = 60_000.0
    media_inicial_uu: float = 10_000.0
    perfis: dict[str, dict[str, float]] = field(default_factory=lambda: {k: dict(v) for k, v in PERFIS_PADRAO.items()})
    perfil_por_funcao: dict[str, str] = field(default_factory=lambda: dict(FUNCAO_PADRAO))
    conversa_longa_tokens: float = CONVERSA_LONGA_TOKENS  # a tela sugere conversa nova a partir daqui
    leitura_pelo_documento: bool = True  # desligado: turno de leitura vai ao parceiro, como antes
    leitura_max_rodadas: int = LEITURA_MAX_RODADAS  # rodadas de busca/leitura antes de responder

    def perfil_da_funcao(self, funcao: str | None) -> dict[str, float]:
        """Limites da função. Nenhum fica abaixo do ``padrao`` (o do professor): a cota de outro perfil só amplia."""
        base = self.perfis.get("padrao") or dict(PERFIL_PADRAO)
        nome = self.perfil_por_funcao.get(funcao or "", "padrao")
        perfil = self.perfis.get(nome) or base
        return {k: max(perfil.get(k, v), v) for k, v in base.items()}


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
    perfis: dict[str, dict[str, float]] = {k: dict(v) for k, v in PERFIS_PADRAO.items()}  # o arquivo sobrepõe
    for nome, valores in (bruto.get("perfis") or {}).items():
        if isinstance(valores, dict):
            antes = perfis.get(str(nome), PERFIL_PADRAO)
            perfis[str(nome)] = {
                "janela_uu": _numero(valores.get("janela_uu"), antes["janela_uu"], minimo=1.0),
                "semana_uu": _numero(valores.get("semana_uu"), antes["semana_uu"], minimo=1.0),
            }
    funcoes = dict(FUNCAO_PADRAO)
    funcoes.update({str(k): str(v) for k, v in (bruto.get("perfil_por_funcao") or {}).items()})
    return Config(
        ativa=True,  # sem interruptor
        fuso=str(bruto.get("fuso") or "America/Maceio"),
        janela_horas=_numero(bruto.get("janela_horas"), 5.0, minimo=0.1),
        pesos=pesos,
        por_mensagem_max_uu=_numero(bruto.get("por_mensagem_max_uu"), 60_000.0),
        media_inicial_uu=_numero(bruto.get("media_inicial_uu"), 10_000.0, minimo=1.0),
        perfis=perfis,
        perfil_por_funcao=funcoes,
        conversa_longa_tokens=_numero(bruto.get("conversa_longa_tokens"), CONVERSA_LONGA_TOKENS, minimo=1.0),
        leitura_pelo_documento=bruto.get("leitura_pelo_documento") is not False,  # só ``false`` desliga
        leitura_max_rodadas=int(_numero(bruto.get("leitura_max_rodadas"), LEITURA_MAX_RODADAS, minimo=1.0)),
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

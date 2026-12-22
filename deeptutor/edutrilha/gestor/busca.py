"""Busca automática do parceiro do gestor: a rede do gestor entra na consulta e cada base traz mais texto.

Quando a pergunta cita outra rede municipal de Alagoas, o resumo da ficha dessa rede vai junto com os trechos:
sem ele, a comparação depende da busca por semelhança, e o modelo completa com número de outra rede.

A busca automática (antes da resposta) usa a pergunta como veio. Sem o nome da rede, "Estamos no balanço do PME antigo"
traz trechos de outras redes (as 102 fichas são parecidas) e da ficha do município Roteiro, pela palavra "roteiro".
Com o nome, a busca híbrida (vetor + palavras) puxa a rede certa. Se a pergunta já cita outro município de Alagoas,
a consulta fica como veio: o gestor quer aquele município.

Falha vira ``None`` (busca sem ajuste), nunca erro.
"""

from __future__ import annotations

from functools import lru_cache
import json
import logging
from pathlib import Path
import re
import unicodedata
from typing import Any

logger = logging.getLogger(__name__)

_MAPA = Path(__file__).with_name("mapa_parceiros_gestor.json")
# Resumo de cada rede municipal de Alagoas, tirado da ficha (specs/20261220-1500-parceiros-gestor/resumos_municipios.py).
_RESUMOS = Path(__file__).with_name("resumos_municipios_al.json")
# Quantas outras redes citadas na pergunta entram com o resumo (cada uma tem cerca de 4 mil caracteres).
MAX_OUTRAS_REDES = 3
# Texto por base na busca automática. O padrão do DeepTutor é 4.000: cerca de 2 trechos de 512 tokens, e o último cortado.
CARACTERES_POR_BASE = 8000
# Nomes de município que também são palavras comuns: só contam escritos com inicial maiúscula.
AMBIGUOS = frozenset({"roteiro", "pilar", "campestre", "capela", "batalha", "maravilha", "cajueiro", "carneiros",
                      "messias", "palestina", "belem", "anadia", "atalaia", "penedo", "satuba"})


def _sem_acento(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


@lru_cache(maxsize=1)
def _mapa() -> dict[str, Any]:
    return json.loads(_MAPA.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _resumos() -> dict[str, str]:
    return json.loads(_RESUMOS.read_text(encoding="utf-8"))


def _cita(texto: str, nome: str) -> bool:
    alvo = re.escape(_sem_acento(nome))
    base = _sem_acento(texto)
    if _sem_acento(nome).lower() in AMBIGUOS:
        return re.search(rf"(?<!\w){alvo}(?!\w)", base) is not None
    return re.search(rf"(?<!\w){alvo}(?!\w)", base, re.IGNORECASE) is not None


def ajuste_da_busca(partner_id: str) -> dict[str, Any] | None:
    """Ajuste da busca automática do parceiro do gestor; ``None`` para qualquer outro parceiro."""
    try:
        rede = (_mapa().get("busca") or {}).get(partner_id)
    except Exception:  # noqa: BLE001 - mapa ilegível: busca sem ajuste
        logger.warning("mapa_parceiros_gestor.json ilegível; busca sem ajuste", exc_info=True)
        return None
    if not rede:
        return None
    return {"rede": rede, "caracteres_por_base": CARACTERES_POR_BASE}


def consulta_da_busca(pergunta: str, ajuste: dict[str, Any] | None) -> str:
    """A pergunta, com o nome da rede na frente quando não cita a rede nem outro município de Alagoas."""
    rede = (ajuste or {}).get("rede")
    if not rede or not pergunta.strip():
        return pergunta
    if _cita(pergunta, rede):
        return pergunta
    try:
        municipios = _mapa().get("municipios_al") or []
    except Exception:  # noqa: BLE001
        municipios = []
    if any(_cita(pergunta, m) for m in municipios):
        return pergunta
    return f"{rede}: {pergunta}"


def outras_redes_citadas(pergunta: str, ajuste: dict[str, Any] | None) -> list[str]:
    """Os municípios de Alagoas que a pergunta cita, fora a rede do parceiro, na ordem em que aparecem."""
    rede = (ajuste or {}).get("rede")
    if not rede or not pergunta.strip():
        return []
    try:
        municipios = _mapa().get("municipios_al") or []
    except Exception:  # noqa: BLE001
        return []
    base = _sem_acento(pergunta).lower()
    citados = [m for m in municipios if m != rede and _cita(pergunta, m)]
    # Nome contido em outro ("Palmeira dos Índios" não cita "Índios"): fica o mais longo.
    citados = [m for m in citados if not any(m != o and _sem_acento(m).lower() in _sem_acento(o).lower() for o in citados)]
    citados.sort(key=lambda m: base.find(_sem_acento(m).lower()))
    return citados[:MAX_OUTRAS_REDES]


def resumo_das_outras_redes(pergunta: str, ajuste: dict[str, Any] | None) -> str:
    """O resumo da ficha de cada outra rede citada na pergunta; texto vazio se não cita nenhuma."""
    nomes = outras_redes_citadas(pergunta, ajuste)
    if not nomes:
        return ""
    try:
        resumos = _resumos()
    except Exception:  # noqa: BLE001 - sem o arquivo, a busca segue sem o resumo
        logger.warning("resumos_municipios_al.json ilegível; busca sem o resumo das outras redes", exc_info=True)
        return ""
    blocos = [f"## {nome} (outra rede citada na pergunta)\n{resumos[nome]}" for nome in nomes if nome in resumos]
    return "\n\n".join(blocos)

"""Redes do gestor e parceiro do gestor. Falha sempre vira lista vazia (nega), nunca erro: sem rede, sem parceiro."""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from pathlib import Path
from typing import Any

from deeptutor.edutrilha.gestor import consultas

logger = logging.getLogger(__name__)

PERFIS_GESTOR = frozenset({"GESTOR_REDE", "GESTOR_ESCOLAR"})
_MAPA = Path(__file__).with_name("mapa_parceiros_gestor.json")


@dataclass(frozen=True)
class RedeDoGestor:
    funcao: str
    rede_id: str
    rede_nome: str
    esfera: str  # MUNICIPAL ou ESTADUAL
    uf: str
    municipio: str = ""
    codigo_ibge: str = ""
    escola_id: str = ""


def _mapa() -> dict[str, Any]:
    return json.loads(_MAPA.read_text(encoding="utf-8"))


def parceiro_por_rede(mapa: dict[str, Any], rede: RedeDoGestor) -> str | None:
    """O parceiro que um mapa (``municipal`` por IBGE, ``estadual`` por UF) indica para a rede; ``None`` se nenhum.

    Rede municipal: pelo ``codigo_ibge`` (nunca pelo nome). Rede estadual: pela UF.
    """
    if rede.esfera == "MUNICIPAL":
        return (mapa.get("municipal") or {}).get(rede.codigo_ibge or "") or None
    if rede.esfera == "ESTADUAL":
        return (mapa.get("estadual") or {}).get(rede.uf or "") or None
    return None


def parceiros_do_gestor(redes: list[RedeDoGestor] | tuple[RedeDoGestor, ...]) -> list[str]:
    """Ids dos parceiros que o vínculo indica, sem repetir e na ordem dos vínculos (só vínculos de gestor)."""
    mapa = _mapa()
    achados: list[str] = []
    for r in redes:
        parceiro = parceiro_por_rede(mapa, r) if r.funcao in PERFIS_GESTOR else None
        if parceiro and parceiro not in achados:
            achados.append(parceiro)
    return achados


def _de_linha(linha: dict[str, Any]) -> RedeDoGestor:
    return RedeDoGestor(
        funcao=str(linha.get("funcao") or ""),
        rede_id=str(linha.get("rede_id") or ""),
        rede_nome=str(linha.get("rede_nome") or ""),
        esfera=str(linha.get("esfera") or ""),
        uf=str(linha.get("uf") or ""),
        municipio=str(linha.get("municipio") or ""),
        codigo_ibge=str(linha.get("codigo_ibge") or ""),
        escola_id=str(linha.get("escola_id") or ""),
    )


def _ler(sql: str, ids: list[str]) -> list[RedeDoGestor]:
    """Lê redes do banco do EduTrilha. Sem conexão, sem ids ou com erro: ``[]`` (nega, não derruba o login).

    Lê as tabelas ``identidade`` direto (como o PEI), sem visões: o papel de leitura do Tutor precisa de
    ``SELECT`` nelas (pedido 16).
    """
    from deeptutor.edutrilha.ficha import fonte

    ids = [i for i in ids if i]
    linhas = fonte.consultar(sql, (ids,)) if ids else None
    return [_de_linha(linha) for linha in linhas or []]


def redes_do_gestor(pessoa_id: str) -> list[RedeDoGestor]:
    """Vínculos do gestor com redes."""
    return _ler(consultas.GESTOR_REDES, [pessoa_id])


def redes_por_id(rede_ids: list[str]) -> list[RedeDoGestor]:
    """As redes pedidas (administrador "como gestor da rede")."""
    return _ler(consultas.REDES_POR_ID, rede_ids)


def redes_das_escolas(escola_ids: list[str]) -> list[RedeDoGestor]:
    """As redes das escolas (a rede do docente)."""
    return _ler(consultas.REDES_DAS_ESCOLAS, escola_ids)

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


def parceiros_do_gestor(redes: list[RedeDoGestor] | tuple[RedeDoGestor, ...]) -> list[str]:
    """Ids dos parceiros que o vínculo indica, sem repetir e na ordem dos vínculos.

    Rede municipal: pelo ``codigo_ibge`` (nunca pelo nome). Rede estadual: pela UF.
    Rede sem código, fora das quatro ou de outra função: nada.
    """
    mapa = _mapa()
    achados: list[str] = []
    for r in redes:
        if r.funcao not in PERFIS_GESTOR:
            continue
        if r.esfera == "MUNICIPAL":
            parceiro = mapa["municipal"].get(r.codigo_ibge or "")
        elif r.esfera == "ESTADUAL":
            parceiro = mapa["estadual"].get(r.uf or "")
        else:
            parceiro = None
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


def redes_do_gestor(pessoa_id: str) -> list[RedeDoGestor]:
    """Vínculos do gestor com redes, lidos do banco do EduTrilha (somente leitura, prazo curto).

    Lê as tabelas ``identidade`` direto (como o PEI), sem visões: o papel de leitura do Tutor precisa de
    ``SELECT`` nelas (pedido 16). Sem conexão ou com erro: ``[]``.
    """
    from deeptutor.edutrilha.ficha import fonte

    destino = fonte.conexao()
    if not destino or not pessoa_id:
        return []
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
                cur.execute(consultas.GESTOR_REDES, ([pessoa_id],))
                colunas = [c.name for c in cur.description]
                return [_de_linha(dict(zip(colunas, r, strict=True))) for r in cur.fetchall()]
    except Exception:  # sem banco, sem permissão ou prazo: nega, não derruba o login
        logger.warning("Não foi possível ler as redes do gestor", exc_info=False)
        return []

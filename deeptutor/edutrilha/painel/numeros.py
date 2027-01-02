"""Os números do Painel do administrador (specs/20261226-2200-painel-do-administrador, D2).

Uma função por widget, com a mesma chave da lista ``WIDGETS`` da tela. Cada uma lê uma fonte e
devolve só contagens: nunca nome, e-mail ou id. ``resumo`` chama todas, cada uma no seu ``try``;
a que falha vira ``None`` ("—" na tela) sem derrubar as outras.

Para um widget novo: uma função aqui, uma linha em ``CONTAGENS`` e uma linha em ``itens.ts``.
"""

from __future__ import annotations

from collections.abc import Callable
import logging
import time
from typing import Any

logger = logging.getLogger(__name__)

DIA = 86400.0
CACHE_SEGUNDOS = 60.0
PERFIS = ("DOCENTE", "GESTOR_ESCOLAR", "GESTOR_REDE")


def _contas() -> list[dict[str, Any]]:
    from deeptutor.multi_user.identity import load_users

    return list(load_users().values())


def _perfil(rec: dict[str, Any]) -> str:
    """O grupo da conta no widget: admin, um dos perfis do EduTrilha ou "outros" (sem vínculo)."""
    if str(rec.get("role") or "") == "admin":
        return "admin"
    if not rec.get("edutrilha_id"):
        return "outros"
    perfil = str(rec.get("edutrilha_role") or "DOCENTE")
    return perfil if perfil in PERFIS else "DOCENTE"


def usuarios(agora: float) -> dict[str, int]:
    por: dict[str, int] = {p: 0 for p in (*PERFIS, "admin", "outros")}
    for rec in _contas():
        por[_perfil(rec)] += 1
    return {"total": sum(por.values()), **por}


def _ultimo_uso(conta_id: str) -> float | None:
    """Quando a conta conversou pela última vez: a última gravação do seu histórico de conversa."""
    from deeptutor.multi_user.paths import get_path_service_for_scope, scope_for_user

    raiz = get_path_service_for_scope(scope_for_user(conta_id, is_admin=False)).get_user_root()
    tempos = [p.stat().st_mtime for p in (raiz / "chat_history.db", raiz / "chat_history.db-wal") if p.exists()]
    return max(tempos) if tempos else None


def ativos(agora: float) -> dict[str, int]:
    """Contas (sem o admin) que conversaram nos últimos 7 e 30 dias."""
    sete = trinta = 0
    for rec in _contas():
        if _perfil(rec) == "admin" or not rec.get("id"):
            continue
        quando = _ultimo_uso(str(rec["id"]))
        if quando is None:
            continue
        if agora - quando <= 30 * DIA:
            trinta += 1
            if agora - quando <= 7 * DIA:
                sete += 1
    return {"sete_dias": sete, "trinta_dias": trinta}


def bases(agora: float) -> dict[str, int]:
    """Bases de conhecimento da biblioteca do administrador (as que os parceiros recebem)."""
    from deeptutor.api.routers.knowledge import get_kb_manager

    return {"total": len(get_kb_manager().list_knowledge_bases())}


def questoes(agora: float) -> dict[str, int] | None:
    """Questões do banco (``tutor.questoes``) em uso: sem as removidas e as aposentadas."""
    from deeptutor.edutrilha.ficha import fonte

    linhas = fonte.consultar(
        "select count(*) as total, count(*) filter (where componente = 'LP') as portugues, "
        "count(*) filter (where componente = 'MT') as matematica from tutor.questoes "
        "where removido_em is null and situacao_revisao <> 'APOSENTADO'"
    )
    if not linhas:
        return None
    return {chave: int(linhas[0][chave]) for chave in ("total", "portugues", "matematica")}


def _ids_dos_parceiros() -> list[str]:
    from deeptutor.multi_user.partner_access import visible_partner_cards

    return [str(c.get("partner_id") or "") for c in visible_partner_cards() if c.get("partner_id")]


def _ids_do_gestor(chaves: tuple[str, ...] = ("municipal", "estadual", "padrao")) -> set[str]:
    import json
    from pathlib import Path

    from deeptutor.edutrilha import gestor

    mapa = json.loads((Path(gestor.__file__).parent / "mapa_parceiros_gestor.json").read_text(encoding="utf-8"))
    ids: set[str] = set()
    for chave in chaves:
        valores = (mapa.get(chave) or {}).values()
        ids.update(v for v in valores if isinstance(v, str) and (chave != "padrao" or v.startswith("parceiro-")))
    return ids


def parceiros(agora: float) -> dict[str, int]:
    """Parceiros que existem, separando os do gestor (por município e da rede estadual) e os especialistas (por
    componente); o resto fica em "outros"."""
    from deeptutor.edutrilha import catalogo
    from deeptutor.edutrilha.contexto.parceiro import especialistas_do_componente

    ids = set(_ids_dos_parceiros())
    do_gestor = ids & _ids_do_gestor()
    especialistas = (ids - do_gestor) & set(catalogo.especialistas())
    return {
        "total": len(ids),
        "do_gestor": len(do_gestor),
        "municipios": len(do_gestor & _ids_do_gestor(("municipal",))),
        "estaduais": len(do_gestor & _ids_do_gestor(("estadual",))),
        "especialistas": len(especialistas),
        "portugues": len(especialistas & especialistas_do_componente("LP")),
        "matematica": len(especialistas & especialistas_do_componente("MT")),
        "outros": len(ids) - len(do_gestor) - len(especialistas),
    }


def uso_por_ano(agora: float) -> dict[str, Any] | None:
    """Uso do professor por ano nos últimos 30 dias (spec 20261227-1700, R6)."""
    from deeptutor.edutrilha.uso import por_ano

    return por_ano.ler()


def mensagens(agora: float) -> dict[str, int]:
    """Fale com a equipe: quantas esperam resposta e o total (spec 20270102-1410)."""
    from deeptutor.edutrilha.mensagens import repositorio

    return repositorio.contar()


CONTAGENS: dict[str, Callable[[float], Any]] = {
    "usuarios": usuarios,
    "ativos": ativos,
    "bases": bases,
    "questoes": questoes,
    "parceiros": parceiros,
    "uso_por_ano": uso_por_ano,
    "mensagens": mensagens,
}

_cache: dict[str, Any] = {}


def resumo(agora: float | None = None) -> dict[str, Any]:
    agora = time.time() if agora is None else agora
    guardado = _cache.get("resumo")
    if guardado and agora - guardado["gerado_em"] < CACHE_SEGUNDOS:
        return guardado
    numeros: dict[str, Any] = {}
    for chave, contar in CONTAGENS.items():
        try:
            numeros[chave] = contar(agora)
        except Exception:
            logger.warning("painel: contagem %s indisponível", chave, exc_info=True)
            numeros[chave] = None
    feito = {"numeros": numeros, "gerado_em": agora}
    _cache["resumo"] = feito
    return feito


def limpar_cache() -> None:
    _cache.clear()

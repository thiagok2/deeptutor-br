"""Os números do Painel do gestor (specs/20261226-2350-painel-do-gestor, D3 e D4).

Alcance:
- gestor da rede: contas com alguma escola numa rede dele;
- gestor escolar: contas com alguma escola igual a uma escola dele (só a escola, não a rede);
- administrador "como gestor da rede": contas com escola na rede escolhida.

Só totais saem daqui: nunca id, nome ou número de uma pessoa. O "geral" é a soma de todas as contas não admin.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
import time
from typing import Any

from deeptutor.edutrilha.painel import uso as uso_mod
from deeptutor.edutrilha.papel import GESTOR_ESCOLAR, Papel

logger = logging.getLogger(__name__)

GESTOR_REDE_PERFIL = "GESTOR_REDE"
DIA = 86400.0
DIAS = 7
CACHE_ALCANCE = 60.0
CACHE_GERAL = 300.0


@dataclass(frozen=True)
class Alcance:
    tipo: str  # "rede" ou "escola"
    nome: str
    contas: tuple[tuple[str, str], ...]  # (conta_id, perfil)
    ids: frozenset[str] = frozenset()  # as redes ou escolas do vínculo
    escolas: tuple[tuple[str, frozenset[str]], ...] = ()  # (conta_id, escolas dela dentro do alcance)


def _contas() -> list[dict[str, Any]]:
    """Contas do EduTrilha (não admin, ativas, com vínculo)."""
    from deeptutor.multi_user.identity import load_users

    return [
        rec
        for rec in load_users().values()
        if rec.get("id") and rec.get("edutrilha_id") and rec.get("role") != "admin" and not rec.get("disabled")
    ]


def _perfil(rec: dict[str, Any]) -> str:
    return str(rec.get("edutrilha_role") or "DOCENTE")


def _redes(papel: Papel) -> list:
    """As redes do papel, pela mesma fonte do catálogo (vínculo do gestor, ou a rede escolhida pelo administrador)."""
    from deeptutor.edutrilha.catalogo import redes_do_papel

    return list(redes_do_papel(papel))


def _escolas_do_gestor(papel: Papel) -> tuple:
    """As escolas da ficha do gestor (para o nome da escola e como reserva do vínculo)."""
    from deeptutor.edutrilha import ficha as ficha_mod
    from deeptutor.multi_user.identity import get_user_by_id

    if not papel.conta:
        return ()
    found = get_user_by_id(str(papel.conta))
    eid = found[1].get("edutrilha_id") if found else None
    if not eid:
        return ()
    ficha = ficha_mod.ficha_do_professor(str(eid), raiz=uso_mod.raiz_da_conta(str(papel.conta)))
    return tuple(ficha.escolas) if ficha else ()


def _onde(papel: Papel) -> tuple[str, set[str], str] | None:
    """(tipo, ids, nome): as escolas do gestor escolar, ou as redes do gestor da rede; ``None`` se não dá para saber."""
    redes = _redes(papel) if (papel.e_gestor or papel.como_rede) else []
    if papel.tipo == GESTOR_ESCOLAR and not papel.como_rede:
        minhas = _escolas_do_gestor(papel)
        ids = {r.escola_id for r in redes if getattr(r, "escola_id", "")} or {e.escola_id for e in minhas}
        if not ids:
            return None
        nomes = [e.nome for e in minhas if e.escola_id in ids]
        nome = nomes[0] if len(ids) == 1 and nomes else (f"{len(ids)} escolas" if len(ids) > 1 else "Sua escola")
        return "escola", ids, nome
    if not (papel.e_gestor or papel.como_rede):
        return None
    ids = {r.rede_id for r in redes if r.rede_id}
    nomes = sorted({r.rede_nome for r in redes if r.rede_id and r.rede_nome})
    if not ids:  # reserva: as redes das escolas da ficha do gestor
        minhas = _escolas_do_gestor(papel)
        ids = {e.rede_id for e in minhas if e.rede_id}
        nomes = sorted({e.rede_nome for e in minhas if e.rede_nome})
    if not ids:
        return None
    return "rede", ids, " e ".join(nomes)


def contas_do_alcance(papel: Papel) -> Alcance | None:
    """Quem o gestor alcança; ``None`` quando não dá para saber (sem vínculo, banco fora)."""
    from deeptutor.edutrilha import ficha as ficha_mod

    onde = _onde(papel)
    if onde is None:
        return None
    tipo, ids, nome = onde
    contas = _contas()
    vinculos = ficha_mod.escolas_dos_professores([str(r["edutrilha_id"]) for r in contas])
    if vinculos is None:
        return None
    dentro, escolas = [], []
    for rec in contas:
        suas = vinculos.get(str(rec["edutrilha_id"]), ())
        minhas = frozenset(e.escola_id for e in suas if (e.escola_id if tipo == "escola" else e.rede_id) in ids)
        if minhas:
            dentro.append((str(rec["id"]), _perfil(rec)))
            escolas.append((str(rec["id"]), minhas))
    return Alcance(tipo, nome, tuple(dentro), frozenset(ids), tuple(escolas))


def _somar(contas: list[str], desde: float, ativas: set[str] | None = None) -> dict[str, Any]:
    """Soma o uso das contas; com ``ativas``, guarda ali quem usou (só para contar escolas, nunca sai daqui)."""
    total, ativos, parcial = uso_mod.Uso(), 0, False
    for conta in contas:
        u = uso_mod.uso_da_conta(conta, desde)
        if u is None:
            parcial = True
            continue
        total += u
        ativos += u.ativo
        if u.ativo and ativas is not None:
            ativas.add(conta)
    return {
        "cadastrados": len(contas),
        "ativos": ativos,
        "conversas": total.conversas,
        "respostas": total.respostas,
        "tokens": total.tokens,
        "parcial": parcial,
    }


def _turmas(papel: Papel) -> tuple[int, set[str]] | None:
    """(quantas turmas, escolas com turma) do alcance."""
    from deeptutor.edutrilha.papel import alcance

    ficha = alcance(papel)
    return (len(ficha.turmas), {t.escola_id for t in ficha.turmas if t.escola_id}) if ficha is not None else None


def _escolas_usando(alc: Alcance, ativas: set[str], com_turma: set[str]) -> int:
    """Escolas com turma em que algum professor ou gestor escolar usou. O gestor da rede não conta por uma escola."""
    perfis = dict(alc.contas)
    usando: set[str] = set()
    for conta, escolas in alc.escolas:
        if conta in ativas and perfis.get(conta) != GESTOR_REDE_PERFIL:
            usando |= escolas
    return len(usando & com_turma)


_cache: dict[str, tuple[float, Any]] = {}


def _guardado(chave: str, validade: float, agora: float, calcular):
    item = _cache.get(chave)
    if item and agora - item[0] < validade:
        return item[1]
    valor = calcular()
    _cache[chave] = (agora, valor)
    return valor


def numeros_do_alcance(papel: Papel, agora: float) -> dict[str, Any] | None:
    desde = agora - DIAS * DIA

    def calcular():
        alc = contas_do_alcance(papel)
        if alc is None:
            return None
        ativas: set[str] = set()
        somado = _somar([c for c, _ in alc.contas], desde, ativas)
        try:
            turmas = _turmas(papel)
        except Exception:
            logger.warning("painel do gestor: turmas indisponíveis", exc_info=False)
            turmas = None
        try:  # spec 20261227-1700 (R6): uso por ano, só das contas do alcance
            from deeptutor.edutrilha.uso import por_ano

            uso_por_ano = por_ano.ler([c for c, _ in alc.contas])
        except Exception:
            logger.warning("painel do gestor: uso por ano indisponível", exc_info=False)
            uso_por_ano = None
        try:  # diagnósticos e meta do Ideb (pedido de 02/01)
            from deeptutor.edutrilha.painel import aprendizagem

            alunos = aprendizagem.ler(alc.tipo, set(alc.ids))
        except Exception:
            logger.warning("painel do gestor: aprendizagem indisponível", exc_info=False)
            alunos = None
        return {
            "tipo": alc.tipo,
            "nome": alc.nome,
            "uso_por_ano": uso_por_ano,
            "professores": sum(1 for _, p in alc.contas if p == "DOCENTE"),
            "professores_ativos": sum(1 for c, p in alc.contas if p == "DOCENTE" and c in ativas),
            "turmas": turmas[0] if turmas else None,
            "escolas": len(turmas[1]) if turmas else None,
            "escolas_usando": _escolas_usando(alc, ativas, turmas[1]) if turmas else None,
            "aprendizagem": alunos,
            **somado,
        }

    return _guardado(f"alcance:{papel.chave}", CACHE_ALCANCE, agora, calcular)


def numeros_gerais(agora: float) -> dict[str, Any]:
    desde = agora - DIAS * DIA
    return _guardado("geral", CACHE_GERAL, agora, lambda: _somar([str(r["id"]) for r in _contas()], desde))


def questoes_disponiveis(agora: float) -> int | None:
    """Questões em uso no banco do Tutor (pedido de 02/01): a mesma conta do Painel do administrador."""
    from deeptutor.edutrilha.painel import numeros

    def calcular():
        lidas = numeros.questoes(agora)
        return lidas["total"] if lidas else None

    return _guardado("questoes", CACHE_GERAL, agora, calcular)


def resumo(papel: Papel, agora: float | None = None) -> dict[str, Any]:
    agora = time.time() if agora is None else agora
    feito: dict[str, Any] = {"dias": DIAS, "gerado_em": agora}
    for chave, ler in (
        ("alcance", lambda: numeros_do_alcance(papel, agora)),
        ("geral", lambda: numeros_gerais(agora)),
        ("questoes", lambda: questoes_disponiveis(agora)),
    ):
        try:
            feito[chave] = ler()
        except Exception:
            logger.warning("painel do gestor: números %s indisponíveis", chave, exc_info=True)
            feito[chave] = None
    return feito


def limpar_cache() -> None:
    _cache.clear()

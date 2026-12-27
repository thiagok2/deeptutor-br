"""O alcance da conta: as turmas que ela pode usar no modo professor (spec 20261226-1810, D1).

| Perfil          | Turmas                                       |
|-----------------|----------------------------------------------|
| Docente         | as da própria Ficha (como antes)             |
| Gestor escolar  | as das escolas do vínculo                    |
| Gestor da rede  | as de todas as escolas da rede do vínculo    |
| Admin como rede | as da rede escolhida (spec 20261226-1810 D9) |

O resultado é uma ``Ficha`` (mesmo tipo da Ficha do professor), para que tudo o que já confere "a turma está na
Ficha" (estação, página da turma, nomes, PEI, bloco, especialista) passe a conferir o alcance sem mudar.
A Ficha de identidade (nome, escola e perfil na tela) não é esta: continua em ``ficha_da_conta``.

Falha nega: sem banco, sem vínculo ou erro, ``None`` (ou a última cópia boa, marcada ``atual=False``).
"""

from __future__ import annotations

from dataclasses import replace
import logging
import time
from typing import TYPE_CHECKING

from deeptutor.edutrilha.ficha.modelos import Escola, Ficha

if TYPE_CHECKING:
    from deeptutor.edutrilha.papel import Papel

logger = logging.getLogger(__name__)

VALIDADE_SEGUNDOS = 600.0
RESERVA_SEGUNDOS = 24 * 3600.0

_cache: dict[str, tuple[float, Ficha]] = {}  # pela chave do papel: a conta, ou "rede:<id>"


def _perfil(conta: str) -> str | None:
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    return perfil_da_conta(conta)


def _pessoa(conta: str) -> str:
    from deeptutor.multi_user.identity import get_user_by_id

    found = get_user_by_id(conta)
    return str((found[1] if found else {}).get("edutrilha_id") or "")


def _escopo(pessoa: str) -> tuple[list[str], list[str]]:
    """(redes, escolas) do vínculo de gestor: o gestor da rede alcança a rede; o escolar, a escola."""
    from deeptutor.edutrilha.gestor.rede import redes_do_gestor

    redes: list[str] = []
    escolas: list[str] = []
    for v in redes_do_gestor(pessoa):
        if v.funcao == "GESTOR_REDE" and v.rede_id:
            redes.append(v.rede_id)
        elif v.funcao == "GESTOR_ESCOLAR" and v.escola_id:
            escolas.append(v.escola_id)
    return list(dict.fromkeys(redes)), list(dict.fromkeys(escolas))


def _buscar(redes: list[str], escolas: list[str]) -> tuple[list[dict], list[dict]] | None:
    """(turmas, faixas) das escolas alcançadas; ``None`` se não foi possível ler o banco."""
    from deeptutor.edutrilha.contexto import consultas
    from deeptutor.edutrilha.ficha import consultas as consultas_ficha
    from deeptutor.edutrilha.ficha import fonte

    destino = fonte.conexao()
    if not destino:
        return None
    try:
        import psycopg

        argumentos = destino if isinstance(destino, dict) else {"conninfo": destino}
        with psycopg.connect(**argumentos, connect_timeout=fonte.PRAZO_SEGUNDOS, autocommit=True) as conn:
            conn.read_only = True
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {fonte.PRAZO_SEGUNDOS * 1000}")
                ids = list(escolas)
                if redes:
                    cur.execute(consultas.ESCOLAS_DAS_REDES, (redes,))
                    ids.extend(str(linha[0]) for linha in cur.fetchall())
                ids = list(dict.fromkeys(ids))
                if not ids:
                    return [], []
                cur.execute(consultas.montar("turma_detalhes", fonte.modo(), por_escolas=True), (ids,))
                colunas = [c.name for c in cur.description]
                turmas = [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
                faixas: list[dict] = []
                if turmas:
                    cur.execute(
                        consultas_ficha.montar("turma_faixas", fonte.modo()),
                        ([str(t["turma_id"]) for t in turmas],),
                    )
                    colunas = [c.name for c in cur.description]
                    faixas = [dict(zip(colunas, r, strict=True)) for r in cur.fetchall()]
        return turmas, faixas
    except Exception as exc:
        # sem ``exc_info``: o erro de conexão pode repetir o URL (e a senha)
        logger.warning("alcance: não consegui ler as turmas (%s)", type(exc).__name__)
        return None


def montar_alcance(pessoa: str, turmas: list[dict], faixas: list[dict], base: Ficha | None = None) -> Ficha:
    """A Ficha do alcance: escolas com turma (na ordem das turmas) e turmas com as estações."""
    from deeptutor.edutrilha.ficha.fonte import montar_ficha

    linhas_turma = [
        {
            "turma_id": t["turma_id"],
            "turma_nome": t.get("nome") or t.get("turma_nome") or "",
            "etapa": t.get("etapa") or "",
            "ano_escolar": t.get("ano_escolar") or "",
            "escola_id": t.get("escola_id") or "",
            "tipo_vinculo": "GESTAO",
            "demonstracao": t.get("demonstracao"),
        }
        for t in sorted(turmas, key=lambda t: (str(t.get("escola_nome") or ""), str(t.get("ano_escolar") or ""), str(t.get("nome") or "")))
    ]
    ficha = montar_ficha(pessoa, [], linhas_turma, faixas) or Ficha(pessoa)
    escolas: dict[str, Escola] = {}
    for t in turmas:
        eid = str(t.get("escola_id") or "")
        if eid and eid not in escolas:
            escolas[eid] = Escola(eid, str(t.get("escola_nome") or ""), "GESTAO", "", str(t.get("rede_nome") or ""))
    # A turma em que o gestor também dá aula fica, mesmo se a escola estiver fora do vínculo de gestão.
    proprias = tuple(t for t in (base.turmas if base else ()) if t.turma_id not in {x.turma_id for x in ficha.turmas})
    for e in (base.escolas if base else ()):
        if any(t.escola_id == e.escola_id for t in proprias):
            escolas.setdefault(e.escola_id, e)
    return replace(
        ficha,
        nome_exibicao=base.nome_exibicao if base else "",
        cargo=base.cargo if base else "",
        especialidade=base.especialidade if base else "",
        escolas=tuple(sorted(escolas.values(), key=lambda e: e.nome)),
        turmas=ficha.turmas + proprias,
    )


def ficha_do_alcance(conta: str | None, agora: float | None = None) -> Ficha | None:
    """O alcance de uma conta (atalho de ``alcance_do_papel`` para quem só tem a conta)."""
    from deeptutor.edutrilha.papel import de_perfil

    return alcance_do_papel(de_perfil(conta, _perfil(conta)) if conta else None, agora)


def alcance_do_papel(papel: Papel | None, agora: float | None = None) -> Ficha | None:
    """As turmas que o papel alcança, como uma Ficha; ``None`` em dúvida.

    Docente: a própria Ficha. Gestor: as turmas da escola ou da rede do vínculo (e as em que dá aula). Administrador
    "como gestor da rede": as turmas da rede escolhida.
    """
    if papel is None or papel.chave is None:
        return None
    from deeptutor.edutrilha.contexto import ligacao

    try:
        if papel.e_docente:
            return ligacao.ficha_da_conta(papel.conta)
        if not papel.e_gestor:
            return None
        agora = time.time() if agora is None else agora
        guardada = _cache.get(papel.chave)
        if guardada and agora - guardada[0] < VALIDADE_SEGUNDOS:
            return guardada[1]
        if papel.como_rede:
            pessoa, redes, escolas, base = "", [papel.rede_id], [], None
        else:
            pessoa = _pessoa(papel.conta)
            redes, escolas = _escopo(pessoa) if pessoa else ([], [])
            base = ligacao.ficha_da_conta(papel.conta)
        lido = _buscar(redes, escolas) if (redes or escolas) else ([], [])
        if lido is None:
            if guardada and agora - guardada[0] < RESERVA_SEGUNDOS:
                return replace(guardada[1], atual=False)
            return base
        ficha = replace(montar_alcance(pessoa, lido[0], lido[1], base), buscada_em=agora)
        _cache[papel.chave] = (agora, ficha)
        return ficha
    except Exception:
        logger.warning("alcance: erro inesperado; sem turmas", exc_info=True)
        return None


def alcanca_turmas(conta: str | None) -> bool:
    ficha = ficha_do_alcance(conta)
    return bool(ficha is not None and ficha.turmas)


def recortar(ficha: Ficha | None, turma_id: str | None) -> Ficha | None:
    """Só a turma escolhida e a escola dela (o bloco do gestor não mistura escolas, D3)."""
    if ficha is None or not turma_id:
        return ficha
    turma = next((t for t in ficha.turmas if t.turma_id == turma_id), None)
    if turma is None:
        return replace(ficha, turmas=())
    escola = tuple(e for e in ficha.escolas if e.escola_id == turma.escola_id)
    return replace(ficha, turmas=(turma,), escolas=escola)


_redes: tuple[float, list[dict]] | None = None


def redes_com_turma(agora: float | None = None) -> list[dict] | None:
    """Redes com turma, para o administrador escolher (D9): id, nome, UF, município, escolas, turmas.

    Cache de ``VALIDADE_SEGUNDOS``; banco fora usa a última lista; sem nenhuma, ``None``.
    """
    global _redes
    from deeptutor.edutrilha.contexto import consultas
    from deeptutor.edutrilha.ficha import fonte

    agora = time.time() if agora is None else agora
    if _redes and agora - _redes[0] < VALIDADE_SEGUNDOS:
        return _redes[1]
    linhas = fonte.consultar(consultas.redes_com_turma(fonte.modo()))
    if linhas is None:
        return _redes[1] if _redes else None
    redes = [
        {
            "rede_id": str(r["rede_id"]),
            "nome": str(r.get("rede_nome") or ""),
            "uf": str(r.get("uf") or ""),
            "municipio": str(r.get("municipio") or ""),
            "esfera": str(r.get("esfera") or ""),
            "escolas": int(r.get("escolas") or 0),
            "turmas": int(r.get("turmas") or 0),
        }
        for r in linhas
    ]
    _redes = (agora, redes)
    return redes


def limpar_cache() -> None:
    global _redes
    _cache.clear()
    _redes = None

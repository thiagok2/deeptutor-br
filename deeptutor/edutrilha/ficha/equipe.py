"""A equipe da rede no EduTrilha (spec 20261231-1710-equipe-com-todos-os-professores, D1).

Todas as pessoas com vínculo ativo numa escola, com função de docente ou de gestor escolar, tenham ou não conta no
Tutor. Uma consulta só à view de contrato ``tutor_leitura.professor_escolas`` (a mesma que a Ficha já lê), filtrada
pela rede de quem pergunta. A view não tem CPF, telefone, e-mail nem dado de aluno.

Cache de 5 min por conjunto de redes; se o banco não responde, a última leitura guardada serve. Nunca levanta: sem
dado, ``None``, e a tela cai para a lista só de contas.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
import time

from deeptutor.edutrilha.ficha import fonte
from deeptutor.edutrilha.ficha.modelos import Escola

logger = logging.getLogger(__name__)

FUNCOES_DA_EQUIPE = ("DOCENTE", "GESTOR_ESCOLAR")  # P1: os perfis que usam o Tutor
VALIDADE_SEGUNDOS = 300.0

COLUNAS = ("professor_id", "nome_exibicao", "funcao", "escola_id", "escola_nome", "rede_id", "rede_nome")


@dataclass(frozen=True)
class PessoaDaEquipe:
    professor_id: str
    nome: str
    funcoes: tuple[str, ...]
    escolas: tuple[Escola, ...]

    @property
    def funcao(self) -> str:
        """A função para a tela: gestor escolar ganha de docente (é o papel que a pessoa tem no Tutor)."""
        return "GESTOR_ESCOLAR" if "GESTOR_ESCOLAR" in self.funcoes else (self.funcoes[0] if self.funcoes else "")


_cache: dict[tuple[str, ...] | None, tuple[float, list[PessoaDaEquipe]]] = {}


def sql_da_equipe(com_rede: bool) -> str:
    filtro = " AND rede_id::text = ANY(%s)" if com_rede else ""
    return (
        f"SELECT {', '.join(COLUNAS)} FROM tutor_leitura.professor_escolas"
        f" WHERE funcao = ANY(%s){filtro} ORDER BY professor_id, escola_nome"
    )


def agrupar(linhas: list[dict]) -> list[PessoaDaEquipe]:
    """Uma pessoa por ``professor_id``: funções e escolas sem repetir, na ordem em que vieram."""
    por: dict[str, dict] = {}
    for l in linhas:
        pid = str(l.get("professor_id") or "")
        if not pid:
            continue
        p = por.setdefault(pid, {"nome": "", "funcoes": [], "escolas": {}})
        p["nome"] = p["nome"] or str(l.get("nome_exibicao") or "").strip()
        funcao = str(l.get("funcao") or "")
        if funcao and funcao not in p["funcoes"]:
            p["funcoes"].append(funcao)
        eid = str(l.get("escola_id") or "")
        if eid and eid not in p["escolas"]:
            p["escolas"][eid] = Escola(
                escola_id=eid,
                nome=str(l.get("escola_nome") or ""),
                funcao=funcao,
                rede_id=str(l.get("rede_id") or ""),
                rede_nome=str(l.get("rede_nome") or ""),
            )
    return [
        PessoaDaEquipe(pid, p["nome"], tuple(p["funcoes"]), tuple(p["escolas"].values()))
        for pid, p in por.items()
    ]


def pessoas_da_equipe(redes: set[str] | None, agora: float | None = None) -> list[PessoaDaEquipe] | None:
    """A equipe das ``redes`` (``None`` = todas, para o administrador). Conjunto vazio = ninguém."""
    try:
        agora = time.time() if agora is None else agora
        chave = None if redes is None else tuple(sorted(redes))
        if chave == ():
            return []
        guardada = _cache.get(chave)
        if guardada and agora - guardada[0] < VALIDADE_SEGUNDOS:
            return guardada[1]
        argumentos: tuple = (list(FUNCOES_DA_EQUIPE),) if chave is None else (list(FUNCOES_DA_EQUIPE), list(chave))
        linhas = fonte.consultar(sql_da_equipe(chave is not None), argumentos)
        if linhas is None:
            return guardada[1] if guardada else None  # banco fora: a última leitura, mesmo velha
        pessoas = agrupar(linhas)
        _cache[chave] = (agora, pessoas)
        return pessoas
    except Exception:
        logger.warning("equipe: erro inesperado", exc_info=True)
        return None


def limpar_cache() -> None:
    _cache.clear()

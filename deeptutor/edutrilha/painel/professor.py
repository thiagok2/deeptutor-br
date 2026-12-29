"""Dados do Painel do professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D5).

Um lugar só com o que a tela precisa: os anos das turmas (com as turmas e quais especialistas existem), se a rede tem o
parceiro pedagógico (o de normas e regras) e quantos livros a conta lê. O id do especialista não vai à tela: na conversa,
o servidor escolhe pela turma e pelo componente, como sempre.

Sem nome de pessoa e sem dado de aluno: só nome de turma e de escola, como o chat já mostra.
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
import re
from typing import Any

from deeptutor.edutrilha.papel import GESTOR_REDE, Papel

logger = logging.getLogger(__name__)

COMPONENTES = ("MT", "LP")
TURMAS_POR_ANO = 40  # o gestor da rede no modo professor alcança muitas turmas; o resto se escolhe no chat


@dataclass(frozen=True)
class Especialistas:
    """``(componente, ano)`` → parceiro do mapa, e os parceiros que a conta enxerga (existem e estão atribuídos)."""

    mapa: dict[tuple[str, str], str]
    visiveis: frozenset[str]

    def tem(self, componente: str, ano: str) -> bool:
        pid = self.mapa.get((componente, ano))
        return bool(pid and pid in self.visiveis)


def _especialistas() -> Especialistas:
    from deeptutor.edutrilha.contexto.parceiro import _mapa

    try:
        from deeptutor.multi_user.partner_access import visible_partner_cards

        visiveis = frozenset(str(p.get("partner_id") or "") for p in visible_partner_cards())
    except Exception:
        logger.warning("painel do professor: parceiros visíveis indisponíveis", exc_info=False)
        visiveis = frozenset()
    return Especialistas(_mapa(), visiveis)


def _ordem(ano: str) -> tuple[int, int]:
    """1º ao 9º, depois as séries do médio (``"1S"``), por último o que não tem ano."""
    achado = re.fullmatch(r"(\d+)(S?)", ano)
    if not achado:
        return (2, 0)
    return (1 if achado.group(2) else 0, int(achado.group(1)))


def anos_das_turmas(ficha: Any, especialistas: Especialistas) -> list[dict[str, Any]]:
    """Os anos da Ficha (ou do alcance do gestor), em ordem, cada um com as turmas e os especialistas MT e LP."""
    from deeptutor.edutrilha.contexto.parceiro import ano_chave

    if ficha is None:
        return []
    escolas = {e.escola_id: e.nome for e in getattr(ficha, "escolas", ())}
    grupos: dict[str, dict[str, Any]] = {}
    for turma in getattr(ficha, "turmas", ()):
        ano = ano_chave(turma.ano_escolar)
        grupo = grupos.setdefault(
            ano,
            {
                "ano": ano,
                "rotulo": (turma.ano_escolar or "").strip() or "Outras turmas",
                "turmas": [],
                "turmas_total": 0,
                "especialistas": {c: bool(ano) and especialistas.tem(c, ano) for c in COMPONENTES},
            },
        )
        grupo["turmas_total"] += 1
        if len(grupo["turmas"]) < TURMAS_POR_ANO:
            grupo["turmas"].append(
                {
                    "turma_id": turma.turma_id,
                    "escola_id": turma.escola_id,
                    "nome": turma.nome,
                    "escola": escolas.get(turma.escola_id, ""),
                }
            )
    return [grupos[a] for a in sorted(grupos, key=_ordem)]


def _perfil(papel: Papel) -> str:
    if papel.perfil:
        return papel.perfil
    if papel.como_rede or papel.tipo == GESTOR_REDE:
        return "GESTOR_REDE"
    return "GESTOR_ESCOLAR" if papel.e_gestor else "DOCENTE"


def _livros(papel: Papel) -> int | None:
    from deeptutor.edutrilha.livros.publicacao import permissao_para

    try:
        return len(permissao_para(_perfil(papel)).books)
    except Exception:
        logger.warning("painel do professor: livros indisponíveis", exc_info=False)
        return None


def _pedagogico(papel: Papel) -> bool:
    from deeptutor.edutrilha import catalogo

    try:
        return catalogo.normas_da_rede(papel) is not None
    except Exception:
        logger.warning("painel do professor: parceiro pedagógico indisponível", exc_info=False)
        return False


def resumo(papel: Papel) -> dict[str, Any]:
    """O que o painel mostra. Cada parte falha sozinha (sem turmas, sem parceiro, livros ``None``)."""
    from deeptutor.edutrilha.papel import alcance, ve_turmas

    try:
        ficha = alcance(papel) if ve_turmas(papel) else None
        anos = anos_das_turmas(ficha, _especialistas())
    except Exception:
        logger.warning("painel do professor: turmas indisponíveis", exc_info=True)
        anos = []
    return {
        "tem_turma": any(a["turmas"] for a in anos),
        "anos": anos,
        "pedagogico": _pedagogico(papel),
        "livros": _livros(papel),
    }

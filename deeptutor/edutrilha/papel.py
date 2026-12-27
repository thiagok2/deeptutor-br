"""Papel da tela: quem a pessoa é nesta tela e o que pode (spec 20261226-1810, D8). Um lugar só.

| Tipo             | Quem                                                         | Turmas (modo professor)        |
|------------------|--------------------------------------------------------------|--------------------------------|
| ``docente``      | professor (e o administrador vendo como um professor)        | as suas, sempre                |
| ``gestor_escolar`` | gestor da escola                                           | as da escola, no modo professor |
| ``gestor_rede``  | gestor da rede (e o administrador "como gestor da rede")     | as da rede, no modo professor  |
| ``admin``        | administrador na própria tela: tudo como no DeepTutor        | nenhuma                        |
| ``aluno``        | aluno da Prática (só questões, sem IA; spec 20261227-0037)  | nenhuma                        |
| ``outro``        | conta sem vínculo com o EduTrilha, ou erro                   | nenhuma                        |

O resto do código pergunta só aqui: ``papel_da_tela()`` e as funções abaixo. Falha nega (``outro``).
"""

from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from deeptutor.edutrilha.ficha.modelos import Ficha

logger = logging.getLogger(__name__)

DOCENTE = "docente"
GESTOR_ESCOLAR = "gestor_escolar"
GESTOR_REDE = "gestor_rede"
ADMIN = "admin"
OUTRO = "outro"
ALUNO = "aluno"  # aluno da Prática: só resolve questões, sem IA (specs/20261227-0037-pratica-do-aluno, D1)
GESTORES = frozenset({GESTOR_ESCOLAR, GESTOR_REDE})
_POR_PERFIL = {"DOCENTE": DOCENTE, "GESTOR_ESCOLAR": GESTOR_ESCOLAR, "GESTOR_REDE": GESTOR_REDE, "ALUNO": ALUNO}

# O turno pede um modo em ``config.edutrilha_modo``; o servidor confere aqui se pode.
MODO_CHAVE = "edutrilha_modo"
MODO_PROFESSOR = "professor"
MODO_NORMAS = "normas"


@dataclass(frozen=True)
class Papel:
    tipo: str
    conta: str | None = None  # a conta da tela; ``None`` no "como gestor da rede" e no administrador
    perfil: str | None = None  # o perfil do EduTrilha, como o bloco do modelo o nomeia
    rede_id: str | None = None  # só no "como gestor da rede" (o administrador escolheu a rede)

    @property
    def e_docente(self) -> bool:
        return self.tipo == DOCENTE

    @property
    def e_aluno(self) -> bool:
        return self.tipo == ALUNO

    @property
    def e_gestor(self) -> bool:
        return self.tipo in GESTORES

    @property
    def como_rede(self) -> bool:
        return self.rede_id is not None and self.conta is None

    @property
    def chave(self) -> str | None:
        """Identifica o papel em caches e registros: a conta, ou a rede no "como gestor da rede"."""
        return self.conta or (f"rede:{self.rede_id}" if self.rede_id else None)


NENHUM = Papel(OUTRO)


def de_perfil(conta: str | None, perfil: str | None) -> Papel:
    tipo = _POR_PERFIL.get(perfil or "")
    return Papel(tipo, conta, perfil) if conta and tipo else NENHUM


def papel_da_conta(conta: str | None) -> Papel:
    """O papel de uma conta (sem olhar o administrador)."""
    if not conta:
        return NENHUM
    from deeptutor.edutrilha.politica_docente import perfil_da_conta

    return de_perfil(conta, perfil_da_conta(conta))


def papel_da_tela() -> Papel:
    """O papel de quem está na tela agora; administrador vendo alguém recebe o papel dessa pessoa."""
    try:
        from deeptutor.edutrilha import ver_como
        from deeptutor.multi_user.context import get_current_user

        user = get_current_user()
        if not user.is_admin:
            return papel_da_conta(user.id)
        vista = ver_como.pessoa_vista(user.id)
        if vista:
            return papel_da_conta(vista)
        rede = ver_como.rede_vista(user.id)
        if rede:
            return Papel(GESTOR_REDE, None, "GESTOR_REDE", rede)
        return Papel(ADMIN)
    except Exception:
        logger.warning("papel: não consegui saber quem está na tela; nega", exc_info=False)
        return NENHUM


# --- o que o papel pode -------------------------------------------------------------------------


def alcance(papel: Papel) -> Ficha | None:
    """As turmas do papel (a Ficha do docente; as da escola ou rede do gestor); ``None`` sem turmas."""
    from deeptutor.edutrilha.contexto.alcance import alcance_do_papel

    return alcance_do_papel(papel)


def alcanca_turmas(papel: Papel) -> bool:
    if not (papel.e_docente or papel.e_gestor):
        return False
    ficha = alcance(papel)
    return bool(ficha is not None and ficha.turmas)


def pode_modo_professor(papel: Papel) -> bool:
    """Gestor (de verdade ou o administrador como gestor da rede) que alcança alguma turma."""
    return papel.e_gestor and alcanca_turmas(papel)


def ve_turmas(papel: Papel) -> bool:
    """Quem lê turmas pela API do contexto: o docente e o gestor que pode o modo professor."""
    return papel.e_docente or pode_modo_professor(papel)


def turmas_da_tela() -> Ficha | None:
    """O alcance de quem está na tela, só se pode ver turmas; senão ``None``. As rotas usam só isto."""
    papel = papel_da_tela()
    return alcance(papel) if ve_turmas(papel) else None


def modo_pedido(payload: dict[str, Any]) -> str | None:
    return (payload.get("config") or {}).get(MODO_CHAVE)


def usa_contexto(papel: Papel, payload: dict[str, Any]) -> bool:
    """O turno vai com turma e estação: docente sempre; gestor só no modo professor e se pode."""
    if papel.e_docente:
        return True
    return modo_pedido(payload) == MODO_PROFESSOR and pode_modo_professor(papel)


def para_a_tela(papel: Papel) -> dict[str, Any]:
    """O papel como a tela o lê (``/meu-parceiro``)."""
    from deeptutor.edutrilha import catalogo

    return {
        "tipo": papel.tipo,
        "como_rede": papel.como_rede,
        "rede_id": papel.rede_id,
        "pode_modo_professor": pode_modo_professor(papel),
        "normas": catalogo.normas_da_rede(papel) is not None,
    }

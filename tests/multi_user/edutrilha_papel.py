"""Papéis prontos para os testes do EduTrilha (spec 20261226-1810, D8): põem um papel na tela sem login."""

from __future__ import annotations

from deeptutor.edutrilha import papel as papel_mod
from deeptutor.edutrilha.contexto import ligacao
from deeptutor.edutrilha.papel import Papel

DOCENTE = Papel("docente", "u1", "DOCENTE")
GESTOR_REDE = Papel("gestor_rede", "g1", "GESTOR_REDE")
GESTOR_ESCOLAR = Papel("gestor_escolar", "g2", "GESTOR_ESCOLAR")
ADMIN = Papel("admin")
ADMIN_COMO_REDE = Papel("gestor_rede", None, "GESTOR_REDE", "r1")


def na_tela(monkeypatch, papel: Papel) -> None:
    """``papel_da_tela()`` devolve ``papel`` (no módulo do papel e no nome importado pela ligação)."""
    monkeypatch.setattr(papel_mod, "papel_da_tela", lambda: papel)
    monkeypatch.setattr(ligacao, "papel_da_tela", lambda: papel)

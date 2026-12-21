"""Gestor (escola ou rede): de que rede ele é e, daí, qual parceiro do gestor o atende.

Spec ``specs/20261220-1500-parceiros-gestor`` (design §2a). Só leitura, sem nome, CPF ou contato.
"""

from deeptutor.edutrilha.gestor.acesso import e_gestor, parceiro_do_turno, parceiros_da_conta
from deeptutor.edutrilha.gestor.rede import RedeDoGestor, parceiros_do_gestor, redes_do_gestor

__all__ = [
    "RedeDoGestor",
    "e_gestor",
    "parceiro_do_turno",
    "parceiros_da_conta",
    "parceiros_do_gestor",
    "redes_do_gestor",
]

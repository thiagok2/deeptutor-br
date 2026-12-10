"""A Ficha do professor: só o que a tela e os atalhos precisam. Nenhum dado de estudante.

Dos grupos de estação entram apenas rótulos e a **quantidade** de alunos, nunca ids de alunos.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class Faixa:
    componente: str
    faixa: str
    nome: str
    nivel_complexidade: int | None
    quantidade: int


@dataclass(frozen=True)
class Escola:
    escola_id: str
    nome: str
    funcao: str = ""
    rede_id: str = ""
    rede_nome: str = ""


@dataclass(frozen=True)
class Turma:
    turma_id: str
    nome: str
    etapa: str = ""
    ano_escolar: str = ""
    escola_id: str = ""
    tipo_vinculo: str = ""
    demonstracao: bool = False
    faixas: tuple[Faixa, ...] = ()


@dataclass(frozen=True)
class Ficha:
    professor_id: str
    nome_exibicao: str = ""
    cargo: str = ""
    especialidade: str = ""
    demonstracao: bool = False
    escolas: tuple[Escola, ...] = ()
    turmas: tuple[Turma, ...] = ()
    buscada_em: float = 0.0
    atual: bool = True  # False quando é a cópia de reserva (o banco não respondeu)

    @property
    def escola_principal(self) -> Escola | None:
        return self.escolas[0] if self.escolas else None

    def para_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def de_dict(cls, bruto: dict[str, Any]) -> "Ficha":
        return cls(
            professor_id=str(bruto["professor_id"]),
            nome_exibicao=str(bruto.get("nome_exibicao") or ""),
            cargo=str(bruto.get("cargo") or ""),
            especialidade=str(bruto.get("especialidade") or ""),
            demonstracao=bool(bruto.get("demonstracao")),
            escolas=tuple(Escola(**e) for e in bruto.get("escolas") or []),
            turmas=tuple(
                Turma(**{**t, "faixas": tuple(Faixa(**f) for f in t.get("faixas") or [])})
                for t in bruto.get("turmas") or []
            ),
            buscada_em=float(bruto.get("buscada_em") or 0.0),
            atual=bool(bruto.get("atual", True)),
        )

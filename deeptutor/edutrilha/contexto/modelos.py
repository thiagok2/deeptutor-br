"""Dados da avaliação de uma estação. Só o que o bloco pode usar; nada de nome ou documento (design §6)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Descritor:
    codigo: str
    tema: str = ""
    descricao: str = ""


@dataclass(frozen=True)
class AlunoNaEstacao:
    """Um aluno do grupo. ``estudante_id`` nunca chega ao modelo: vira um código (``codigos.py``)."""

    estudante_id: str
    proficiencia: float | None = None
    nivel: int | None = None
    acertos: int | None = None
    itens_validos: int | None = None
    # código do descritor -> (acertos, itens)
    descritores: dict[str, tuple[int, int]] = field(default_factory=dict)

    @property
    def tem_resultado(self) -> bool:
        return self.proficiencia is not None


@dataclass(frozen=True)
class DadosDaEstacao:
    turma_id: str
    componente: str
    faixa: str
    alunos: tuple[AlunoNaEstacao, ...] = ()
    descritores: dict[str, Descritor] = field(default_factory=dict)
    demonstracao: bool = False

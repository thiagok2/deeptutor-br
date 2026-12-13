"""Questão do catálogo. O ``id`` é a chave e vai no início do enunciado impresso/exibido."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

BLOOM = ("LEMBRAR", "ENTENDER", "APLICAR", "ANALISAR", "AVALIAR", "CRIAR")


@dataclass
class Questao:
    id: str
    origem: str  # EDUTRILHA | TUTOR_VARIANTE | TUTOR_NOVO
    componente: str  # MT | LP
    ano_avaliado: str
    descritor_codigo: str
    enunciado: str
    alternativas: list[str]
    gabarito: str
    nivel: int | None = None
    bloom: str | None = None
    texto_base: str | None = None
    nota_pedagogica: str | None = None
    figura_svg: str | None = None
    figura_descricao: str | None = None
    semente_id: str | None = None
    item_edutrilha_id: str | None = None
    situacao_revisao: str = "REVISADO_IA"
    portao: dict[str, Any] | None = field(default=None)

    def marcador_figura(self) -> str | None:
        """Linha que a tela de impressão troca pela imagem (``[[figura:ID]]``); ``None`` sem figura."""
        return f"[[figura:{self.id}]]" if self.figura_svg else None

    def enunciado_com_id(self) -> str:
        return f"[{self.id}] {self.enunciado}"

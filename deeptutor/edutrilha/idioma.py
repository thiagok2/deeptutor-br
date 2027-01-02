"""O Tutor do EduTrilha é só em português (spec 20270101-2353).

Os pedidos curtos do upstream (sugestão da próxima pergunta no chat e na leitura) usam o texto em inglês e não dizem em
que idioma responder: o modelo às vezes escreve em inglês. Esta linha vai no fim do pedido do sistema.
"""

from __future__ import annotations

LINHA_PT = "\n\nWrite the line in Brazilian Portuguese (português do Brasil), whatever the language of the material."


def linha_de_idioma(language: str | None) -> str:
    """A linha para pt (o padrão do fork); vazio para zh, que o upstream já trata com o pedido em chinês."""
    codigo = str(language or "pt").strip().lower()
    return "" if codigo.startswith("zh") else LINHA_PT

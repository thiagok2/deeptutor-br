"""Grava as fichas de ``livros/fichas.yaml`` nos livros do admin (spec 20270102-1141, 16b). Sem IA.

Uso: .venv/bin/python livros/scripts/aplicar_fichas.py            # mostra o que muda
     .venv/bin/python livros/scripts/aplicar_fichas.py --aplicar  # grava

Só os campos escritos no arquivo mudam; o resto da ficha (e o texto, a capa e a publicação) fica como está.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

from deeptutor.edutrilha.livros.ficha import Ficha, LivroNaoEncontrado, _acervo, gravar_ficha, ler_ficha

ARQUIVO = Path(__file__).resolve().parents[1] / "fichas.yaml"


def juntar(atual: dict[str, str], todos: dict[str, str], do_livro: dict[str, str]) -> Ficha:
    return Ficha(**{**atual, **todos, **do_livro})


def main(argv: list[str]) -> int:
    dados = yaml.safe_load(ARQUIVO.read_text(encoding="utf-8"))
    aplicar, faltam = "--aplicar" in argv, 0
    for book_id, campos in dados["livros"].items():
        try:
            book = _acervo(book_id).load_book(book_id)
        except LivroNaoEncontrado:
            print(f"{book_id}: não está neste acervo")
            faltam += 1
            continue
        atual = ler_ficha(book)
        nova = juntar(atual, dados.get("todos") or {}, campos or {})
        limpa = nova.limpa()
        mudou = [f"{k}: {atual.get(k, '—')} → {limpa.get(k, '—')}" for k in Ficha.model_fields if atual.get(k) != limpa.get(k)]
        print(f"{book.title}: {'; '.join(mudou) or 'sem mudança'}")
        if aplicar and mudou:
            gravar_ficha(book_id, nova)
    print("gravado" if aplicar else "nada gravado (use --aplicar)")
    return 1 if faltam else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

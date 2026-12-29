"use client";

/**
 * Estante em prateleira (spec 20261228-1625-capa-por-ia, D5): a página "Livros" mostra as capas em pé, lado a lado,
 * com uma tábua embaixo de cada fileira e o título inteiro sob cada capa. Substitui a grade de cartões do upstream;
 * no `BookLibrary.tsx` entra só a chamada.
 *
 * A tábua é desenhada em cada livro, de ponta a ponta da célula, sem espaço entre as colunas: lado a lado, os
 * pedaços viram uma prateleira contínua. Como as capas têm a mesma largura e a mesma proporção, as tábuas de uma
 * fileira ficam na mesma altura, qualquer que seja o tamanho do título embaixo.
 */
import { useState } from "react";
import { useTranslation } from "react-i18next";

import type { Book } from "@/lib/book-types";
import { libraryItemKey } from "@/lib/learning-library";

import { LivroNaPrateleira } from "./LivroNaPrateleira";
import { usePublicados } from "./publicacao";

export interface EstanteProps {
  livros: Book[];
  onSelectBook: (id: string) => void;
  onDeleteBook: (id: string) => void;
}

export function Estante({ livros, onSelectBook, onDeleteBook }: EstanteProps) {
  const { t } = useTranslation();
  const [apagando, setApagando] = useState<string | null>(null);
  const publicados = usePublicados(); // só o admin recebe (spec 20261228-0008, D3)

  return (
    <ul
      aria-label={t("My library")}
      data-testid="estante"
      className="grid grid-cols-2 gap-y-8 sm:grid-cols-[repeat(auto-fill,minmax(170px,1fr))]"
    >
      {livros.map((livro) => {
        const chave = libraryItemKey(livro, livro.id);
        return (
          <LivroNaPrateleira
            key={chave}
            livro={livro}
            publicado={publicados.has(livro.id)}
            confirmandoApagar={apagando === chave}
            onAbrir={() => onSelectBook(livro.id)}
            onApagar={() => {
              if (apagando === chave) {
                onDeleteBook(livro.id);
                setApagando(null);
              } else {
                setApagando(chave);
              }
            }}
          />
        );
      })}
    </ul>
  );
}

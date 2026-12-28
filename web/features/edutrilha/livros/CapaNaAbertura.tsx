"use client";

/**
 * Fork (EduTrilha): a capa grande no alto da página de abertura do livro (specs/20261228-1625-capa-por-ia, R4.2).
 * Sem capa gerada, não mostra nada: a abertura fica como sempre foi.
 */

import { useState } from "react";

import { capaGerada, enderecoDaCapa } from "./capa";

export function CapaNaAbertura({
  book,
}: {
  book?: { id: string; title?: string; metadata?: Record<string, unknown> | null } | null;
}) {
  const [falhou, setFalhou] = useState(false);
  if (!book) return null;
  const imagem = enderecoDaCapa(book.id, capaGerada(book.metadata));
  if (!imagem || falhou) return null;
  return (
    <figure data-testid="capa-na-abertura" className="mx-auto w-full max-w-[260px]">
      <img
        src={imagem}
        alt={book.title ? `Capa: ${book.title}` : "Capa do livro"}
        onError={() => setFalhou(true)}
        className="aspect-[3/4] w-full rounded-r-lg rounded-l-sm object-cover shadow-[0_18px_36px_-18px_rgba(30,58,138,0.45),inset_4px_0_0_rgba(15,23,42,0.12)]"
      />
    </figure>
  );
}

"use client";

/**
 * Fork (EduTrilha): a ficha no topo do livro (specs/20261228-1540-vitrine-dos-livros, R3.3): a linha
 * "Autor · Revisão" para todos e, para o administrador, o botão da ficha. Guarda a ficha salva no próprio estado.
 */

import { useState } from "react";

import { capaGerada, type CapaGerada } from "./capa";
import { fichaDoLivro, linhaDaFicha, type FichaDoLivro } from "./ficha";
import { BotaoDaFicha } from "./FichaDoLivro";

export function FichaNoLivro({ book }: { book: { id: string; metadata?: Record<string, unknown> | null } }) {
  const [salva, setSalva] = useState<{ id: string; ficha: FichaDoLivro } | null>(null);
  const ficha = fichaDoLivro(salva?.id === book.id ? { ...book.metadata, edutrilha_ficha: salva.ficha } : book.metadata);
  const linha = linhaDaFicha(ficha);
  // Spec 20261228-1625-capa-por-ia: a capa gerada ou apagada no modal vale até o livro recarregar.
  const [capaNova, setCapaNova] = useState<{ id: string; capa: CapaGerada | null } | null>(null);
  const capa = capaNova?.id === book.id ? capaNova.capa : capaGerada(book.metadata);
  return (
    <div className="flex flex-col gap-1.5">
      {linha ? <p className="px-1 text-[11.5px] leading-snug text-[#3b5590] dark:text-[#bfd3ff]">{linha}</p> : null}
      <BotaoDaFicha bookId={book.id} ficha={ficha} variante="texto"
        onSalvo={(nova) => setSalva({ id: book.id, ficha: nova })}
        capa={capa}
        onCapa={(nova) => setCapaNova({ id: book.id, capa: nova })}
      />
    </div>
  );
}

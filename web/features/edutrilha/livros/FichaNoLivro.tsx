"use client";

/**
 * Fork (EduTrilha): a ficha no topo do livro (specs/20261228-1540-vitrine-dos-livros, R3.3): a linha
 * "Autor · Revisão" para todos e, para o administrador, o botão da ficha. Guarda a ficha salva no próprio estado.
 */

import { useEffect, useState } from "react";

import { capaGerada, type CapaGerada } from "./capa";
import { EVENTO_TITULO, fichaDoLivro, linhaDaFicha, type FichaDoLivro } from "./ficha";
import { BotaoDaFicha } from "./FichaDoLivro";
import { BotaoDePublicar } from "./PublicacaoNaFicha";

/** O título trocado nesta tela (vale até o livro recarregar). */
function useTituloNovo(bookId: string): string | null {
  const [novo, setNovo] = useState<{ id: string; titulo: string } | null>(null);
  useEffect(() => {
    const ouvir = (e: Event) => {
      const d = (e as CustomEvent<{ bookId: string; titulo: string }>).detail;
      if (d?.bookId === bookId) setNovo({ id: bookId, titulo: d.titulo });
    };
    window.addEventListener(EVENTO_TITULO, ouvir);
    return () => window.removeEventListener(EVENTO_TITULO, ouvir);
  }, [bookId]);
  return novo?.id === bookId ? novo.titulo : null;
}

/** O título do livro na barra lateral: inteiro, sem cortar, e já com a troca feita na ficha. */
export function TituloDoLivro({ book, semTitulo }: { book: { id: string; title?: string | null }; semTitulo: string }) {
  const titulo = useTituloNovo(book.id) ?? (book.title || semTitulo);
  return (
    <div data-testid="titulo-do-livro" className="text-sm font-semibold leading-snug text-[var(--foreground)]">
      {titulo}
    </div>
  );
}

export function FichaNoLivro({
  book,
}: {
  book: { id: string; title?: string | null; metadata?: Record<string, unknown> | null };
}) {
  const tituloNovo = useTituloNovo(book.id);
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
        titulo={tituloNovo ?? book.title ?? ""}
      />
      {/* Spec 20261228-0008 (D3): publicar sem abrir a ficha. Só o admin vê. */}
      <BotaoDePublicar bookId={book.id} />
    </div>
  );
}

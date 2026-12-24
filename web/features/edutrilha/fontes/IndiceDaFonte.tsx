"use client";

import { useMemo, useState } from "react";
import { ChevronRight, Search } from "lucide-react";

import type { ItemDoIndice } from "./fontes";

/** A partir daqui o índice ganha busca e as subseções começam recolhidas. */
const LISTA_LONGA = 25;

const normal = (t: string) =>
  t
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

/**
 * Fork (EduTrilha): índice da página da fonte (pedido de 24/12: arquivos grandes ficam difíceis sem índice).
 * Seções `##` com as `###` de dentro; com lista longa, uma busca que acha seção ou subseção (ex.: o nome da escola).
 */
export function IndiceDaFonte({ itens }: { itens: ItemDoIndice[] }) {
  const [busca, setBusca] = useState("");
  const total = itens.reduce((n, i) => n + 1 + i.filhos.length, 0);
  const longa = total > LISTA_LONGA;

  const filtrados = useMemo(() => {
    const q = normal(busca.trim());
    if (!q) return itens;
    return itens
      .map((i) => {
        const filhos = i.filhos.filter((f) => normal(f.titulo).includes(q));
        return normal(i.titulo).includes(q) || filhos.length ? { ...i, filhos } : null;
      })
      .filter((i): i is ItemDoIndice => i !== null);
  }, [busca, itens]);

  if (itens.length < 2 && total < 3) return null;
  const buscando = busca.trim().length > 0;

  return (
    <nav
      id="indice"
      aria-label="Índice"
      className="mt-6 scroll-mt-4 rounded-2xl border border-[var(--border)] bg-white/70 px-5 py-4 font-sans print:hidden dark:bg-white/5"
    >
      <div className="flex flex-wrap items-center gap-3">
        <h2 className="text-[13px] font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]">
          Índice
        </h2>
        {longa ? (
          <label className="relative ml-auto w-full max-w-[280px]">
            <Search size={14} aria-hidden="true" className="absolute left-2.5 top-1/2 -translate-y-1/2 text-[var(--muted-foreground)]" />
            <input
              type="search"
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
              placeholder="Procurar no índice (ex.: nome da escola)"
              aria-label="Procurar no índice"
              className="h-8 w-full rounded-lg border border-[var(--border)] bg-[var(--background)] pl-8 pr-2 text-[13px] outline-none focus:border-[#2563eb]"
            />
          </label>
        ) : null}
      </div>

      {filtrados.length === 0 ? (
        <p className="mt-3 text-[13px] text-[var(--muted-foreground)]">Nada com esse nome no índice.</p>
      ) : (
        <ol className={`mt-3 space-y-1 text-[13.5px] ${longa && !buscando ? "sm:columns-2 sm:gap-8" : ""}`}>
          {filtrados.map((item) => (
            <li key={item.id} className="break-inside-avoid">
              <a href={`#${item.id}`} className="text-[var(--foreground)] underline-offset-2 hover:text-[#1e3a8a] hover:underline">
                {item.titulo}
              </a>
              {item.filhos.length ? (
                longa && !buscando ? (
                  <details className="ml-3 mt-0.5 [&[open]>summary_svg]:rotate-90">
                    <summary className="flex cursor-pointer list-none items-center gap-1 text-[12.5px] text-[var(--muted-foreground)] hover:text-[var(--foreground)]">
                      <ChevronRight size={12} aria-hidden="true" className="transition-transform" />
                      {item.filhos.length} {item.filhos.length === 1 ? "item" : "itens"}
                    </summary>
                    <Filhos filhos={item.filhos} />
                  </details>
                ) : (
                  <Filhos filhos={item.filhos} />
                )
              ) : null}
            </li>
          ))}
        </ol>
      )}
    </nav>
  );
}

function Filhos({ filhos }: { filhos: ItemDoIndice["filhos"] }) {
  return (
    <ol className="ml-3 mt-1 space-y-0.5 border-l border-[var(--border)] pl-3 text-[12.5px]">
      {filhos.map((f) => (
        <li key={f.id}>
          <a href={`#${f.id}`} className="text-[var(--muted-foreground)] underline-offset-2 hover:text-[var(--foreground)] hover:underline">
            {f.titulo}
          </a>
        </li>
      ))}
    </ol>
  );
}

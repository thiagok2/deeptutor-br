"use client";

/**
 * Um livro na prateleira (spec 20261228-1625-capa-por-ia, D5): capa em pé, a tábua embaixo e, sob ela, o título
 * inteiro (nunca cortado), a etiqueta "MT · 9º", autor e revisor da ficha (spec da vitrine) e quanto já foi lido.
 */
import { Trash2 } from "lucide-react";
import { useTranslation } from "react-i18next";

import type { Book } from "@/lib/book-types";
import Tooltip from "@/shared/ui/Tooltip";

import { capaGerada, enderecoDaCapa } from "./capa";
import { CapaNaEstante, capaNaEstante } from "./CapaNaEstante";
import { fichaDoLivro, resumoDaFicha, type FichaDoLivro } from "./ficha";

/** Estados que pedem ação ou explicação; "pronto" não aparece (seria a mesma palavra em todo livro). */
const ESTADOS: Partial<Record<Book["status"], string>> = {
  draft: "Rascunho",
  spine_ready: "Sumário",
  compiling: "Gerando",
  paused: "Pausado",
  error: "Com erro",
  archived: "Arquivado",
};

export function urlDaCapa(livro: Book): string | null {
  return enderecoDaCapa(livro.id, capaGerada(livro.metadata));
}

export function linhaDaFicha(ficha: FichaDoLivro | null): string {
  if (!ficha) return "";
  const partes = [ficha.autor ? `Autor: ${ficha.autor}` : "", ficha.revisor ? `Revisão: ${ficha.revisor}` : ""];
  return partes.filter(Boolean).join(" · ");
}

export function LivroNaPrateleira({
  livro,
  publicado = false,
  confirmandoApagar,
  onAbrir,
  onApagar,
}: {
  livro: Book;
  /** Só o admin recebe verdadeiro (spec 20261228-0008, D3): quem só lê não vê selo. */
  publicado?: boolean;
  confirmandoApagar: boolean;
  onAbrir: () => void;
  onApagar: () => void;
}) {
  const { t } = useTranslation();
  const ficha = (livro.metadata?.edutrilha_ficha ?? null) as FichaDoLivro | null;
  const capa = capaNaEstante(livro.title || "", ficha);
  const etiqueta = [capa.componente !== "outro" ? capa.componente : "", capa.ano ? `${capa.ano}º` : ""]
    .filter(Boolean)
    .join(" · ");
  const lido = livro.reading?.percent ?? 0;
  const estado = ESTADOS[livro.status];
  const autoria = linhaDaFicha(ficha);
  const titulo = livro.title || t("Untitled book");
  const info = resumoDaFicha(fichaDoLivro(livro.metadata));
  const botaoDaCapa = (
    <button
      type="button"
      onClick={onAbrir}
      aria-label={titulo}
      className="block w-full cursor-pointer rounded-r-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--primary)]"
    >
      <CapaNaEstante titulo={livro.title || ""} ficha={ficha} imagem={urlDaCapa(livro)} progresso={lido} />
    </button>
  );

  return (
    <li className="group relative flex flex-col" data-testid="livro-na-prateleira">
      {/* Capa em pé, apoiada na tábua. */}
      <div className="relative px-5 pt-2">
        {info ? (
          <Tooltip as="div" label="Sobre este livro" description={info} delay={350}>
            {botaoDaCapa}
          </Tooltip>
        ) : (
          botaoDaCapa
        )}
        {publicado && !estado ? (
          <span className="pointer-events-none absolute left-7 top-4 z-[2] rounded-full bg-emerald-600/95 px-2 py-0.5 text-[10px] font-semibold text-white shadow-sm">
            Publicado
          </span>
        ) : null}
        {estado ? (
          <span className="pointer-events-none absolute left-7 top-4 z-[2] rounded-full bg-white/90 px-2 py-0.5 text-[10px] font-semibold text-slate-700 shadow-sm">
            {estado}
          </span>
        ) : null}
        {livro.can_delete !== false ? (
          <div className="absolute right-6 top-3 z-[2]">
            <Tooltip label={confirmandoApagar ? t("Click again to confirm") : t("Delete book")}>
              <button
                type="button"
                onClick={(e) => {
                  e.stopPropagation();
                  onApagar();
                }}
                aria-label={confirmandoApagar ? t("Click again to confirm") : t("Delete book")}
                className={`rounded-md p-1.5 transition-colors ${
                  confirmandoApagar
                    ? "bg-rose-600 text-white"
                    : "bg-white/85 text-slate-500 hover:text-rose-600 sm:opacity-0 sm:group-hover:opacity-100 sm:focus-visible:opacity-100"
                }`}
              >
                <Trash2 size={13} />
              </button>
            </Tooltip>
          </div>
        ) : null}
      </div>

      {/* A tábua: de ponta a ponta da célula, para emendar com a do vizinho. */}
      <div aria-hidden="true" className="relative -mt-1 h-3 w-full">
        <div className="absolute inset-x-0 top-0 h-2 bg-gradient-to-b from-[#e7ddcb] to-[#d6c7ad] dark:from-[#3a342c] dark:to-[#2b2620]" />
        <div className="absolute inset-x-0 top-2 h-3 bg-gradient-to-b from-[rgba(84,62,32,0.18)] to-transparent" />
      </div>

      {/* Título inteiro e os dados do livro. */}
      <div className="flex flex-1 flex-col gap-1 px-4 pt-3">
        <button
          type="button"
          onClick={onAbrir}
          className="text-left text-[14px] font-semibold leading-snug text-[var(--foreground)] [overflow-wrap:anywhere] hover:text-[var(--primary)]"
        >
          {titulo}
        </button>
        <div className="text-[11px] font-medium text-[var(--muted-foreground)]">
          {[capa.rotulo, etiqueta].filter(Boolean).join(" · ")}
        </div>
        {autoria ? <div className="text-[11px] text-[var(--muted-foreground)]">{autoria}</div> : null}
        {lido > 0 ? (
          <div className="text-[11px] font-medium text-[var(--primary)]">
            {t("{{percent}}% read", { percent: lido })}
          </div>
        ) : null}
      </div>
    </li>
  );
}

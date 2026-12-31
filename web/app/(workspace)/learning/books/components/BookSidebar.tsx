"use client";

import { useState } from "react";
import {
  ArrowLeft,
  Bookmark,
  ChevronLeft,
  ChevronRight,
  Compass,
  Download,
} from "lucide-react";
import { bookApi } from "@/lib/book-api";
import { useTranslation } from "react-i18next";
import { ActivityMark } from "@/components/activity";
import type { ActivityState, MarkTone } from "@/components/activity";
import type { Book, Page } from "@/lib/book-types";
import Tooltip from "@/shared/ui/Tooltip";
import { FichaNoLivro, TituloDoLivro } from "@/features/edutrilha/livros/FichaNoLivro";
import { SoAdmin } from "@/features/edutrilha/SoAdmin";
import { ReconstruirEscondido } from "@/features/edutrilha/livros/AcaoPerigosa";

const STATUS_LABEL: Record<string, string> = {
  pending: "Queued",
  planning: "Planning",
  generating: "Compiling",
  ready: "Ready",
  partial: "Partial",
  error: "Failed",
};

/**
 * A chapter's status as the product's activity vocabulary.
 *
 * The list used to end every row with an uppercase tracked pill spelling the
 * status out — six characters of shouting per row, in a column 232px wide,
 * repeated down the whole chapter list. The mark says the same thing in 12px
 * and animates while the chapter is actually being written, which is the one
 * state a reader watches for.
 *
 * `tone` is what separates the two resting states, which the four-state
 * vocabulary alone cannot: a written chapter and a queued one are both "not
 * running", and a reader scanning the list wants to know which is which at a
 * glance. Written gets a solid blue dot, queued a hollow grey ring.
 */
const PAGE_MARK: Record<string, { state: ActivityState; tone: MarkTone }> = {
  pending: { state: "done", tone: "muted" },
  planning: { state: "running", tone: "muted" },
  generating: { state: "running", tone: "muted" },
  ready: { state: "done", tone: "accent" },
  partial: { state: "error", tone: "muted" },
  error: { state: "error", tone: "muted" },
};

const RESTING_MARK = { state: "done", tone: "muted" } as const;

export interface BookSidebarProps {
  book: Book | null;
  onBackToLibrary: () => void;
  pages?: Page[];
  selectedPageId?: string | null;
  onSelectPage?: (id: string) => void;
  onRebuild?: () => void;
  rebuilding?: boolean;
  visitedPageIds?: string[];
  bookmarkedPageIds?: string[];
}

// fork (EduTrilha): `data-et="livro-capitulos"` nas duas <aside>: largura no computador e gaveta no celular
// (specs/20261231-1253-ajustes-de-layout-e-ux, D6).
export default function BookSidebar({
  book,
  onBackToLibrary,
  pages = [],
  selectedPageId = null,
  onSelectPage,
  onRebuild,
  rebuilding = false,
  visitedPageIds,
  bookmarkedPageIds,
}: BookSidebarProps) {
  const { t } = useTranslation();
  const [collapsed, setCollapsed] = useState(false);

  if (collapsed) {
    return (
      <aside data-et="livro-capitulos" className="flex h-full w-14 flex-col items-center gap-3 bg-[rgb(var(--dt-ink,55_53_47)/0.022)] px-2 py-4">
        <Tooltip label={t("All books")}>
          <button
            onClick={onBackToLibrary}
            aria-label={t("All books")}
            className="inline-flex h-8 w-8 items-center justify-center rounded-md text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)]/40 hover:text-[var(--foreground)]"
          >
            <ArrowLeft className="h-4 w-4" />
          </button>
        </Tooltip>
        <Tooltip label={t("Expand chapters")}>
          <button
            onClick={() => setCollapsed(false)}
            aria-label={t("Expand chapters")}
            className="inline-flex h-8 w-8 items-center justify-center rounded-md text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)]/40 hover:text-[var(--foreground)]"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </Tooltip>
        <div className="mt-1 h-px w-8 bg-[var(--border)]" />
        <div className="flex flex-1 flex-col items-center gap-1 overflow-y-auto">
          {pages.map((page, index) => {
            const active = page.id === selectedPageId;
            return (
              <Tooltip key={page.id} label={page.title || t("Untitled")}>
                <button
                  onClick={() => onSelectPage?.(page.id)}
                  aria-label={page.title || t("Untitled")}
                  className={`inline-flex h-8 w-8 items-center justify-center rounded-md text-[11px] font-semibold ${
                    active
                      ? "bg-[var(--primary)]/15 text-[var(--foreground)]"
                      : "text-[var(--muted-foreground)] hover:bg-[var(--muted)]/40 hover:text-[var(--foreground)]"
                  }`}
                >
                  {page.content_type === "overview" ? (
                    <Compass className="h-3.5 w-3.5" />
                  ) : (
                    index + 1
                  )}
                </button>
              </Tooltip>
            );
          })}
        </div>
      </aside>
    );
  }

  return (
    <aside data-et="livro-capitulos" className="flex h-full w-[232px] flex-col gap-3 bg-[rgb(var(--dt-ink,55_53_47)/0.022)] px-3 py-4">
      <div className="flex items-center justify-between gap-2">
        <button
          onClick={onBackToLibrary}
          className="dt-section-back inline-flex items-center gap-1.5 self-start rounded-md px-2 py-1 text-xs font-medium text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)]/40 hover:text-[var(--foreground)]"
        >
          <ArrowLeft className="h-3.5 w-3.5" /> {t("All books")}
        </button>
        <Tooltip label={t("Collapse chapters")}>
          <button
            onClick={() => setCollapsed(true)}
            aria-label={t("Collapse chapters")}
            className="inline-flex h-7 w-7 items-center justify-center rounded-md text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)]/40 hover:text-[var(--foreground)]"
          >
            <ChevronLeft className="h-3.5 w-3.5" />
          </button>
        </Tooltip>
      </div>

      {book && (
        <div className="px-1">
          {/* fork (EduTrilha): título inteiro, sem cortar, e trocado pela ficha (spec 20261228-0008). */}
          <TituloDoLivro book={book} semTitulo={t("Untitled book")} />
          <div className="mt-0.5 text-[10px] uppercase tracking-wider text-[var(--muted-foreground)]">
            {t(book.status)} ·{" "}
            {t("{{count}} chapters", { count: book.chapter_count || 0 })}
          </div>
        </div>
      )}

      {/* fork (EduTrilha): autor e revisão do livro; botão da ficha só para o admin (specs/20261228-1540-vitrine-dos-livros). */}
      {book && <FichaNoLivro book={book} />}

      {/* fork (EduTrilha): exportar Markdown só para o admin (spec 20261228-0008). */}
      {book && (
        <SoAdmin>
        <a
          href={bookApi.exportUrl(book.id)}
          download
          className="dt-quiet-button h-8 justify-start text-xs font-medium"
        >
          <Download className="h-3.5 w-3.5" />
          {t("Export Markdown")}
        </a>
        </SoAdmin>
      )}

      {/* fork (EduTrilha): o reconstruir saiu daqui para "Opções avançadas", no fim da barra, com aviso forte (spec 20261228-0008). */}

      <section className="flex-1 overflow-y-auto">
        {pages.length === 0 ? (
          <div className="rounded-xl bg-[var(--background)] px-3 py-3 text-xs text-[var(--muted-foreground)]">
            {t("Pages will appear here once the spine is confirmed.")}
          </div>
        ) : (
          <>
            <div className="mb-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-[var(--muted-foreground)]">
              {t("Chapters")}
            </div>
            <ul className="space-y-1">
              {pages.map((page) => {
                const active = page.id === selectedPageId;
                const isOverview = page.content_type === "overview";
                const bookmarked = bookmarkedPageIds?.includes(page.id) ?? false;
                const hint = [
                  page.title || t("Untitled"),
                  t(STATUS_LABEL[page.status] || page.status),
                  bookmarked ? t("Bookmarked") : null,
                ]
                  .filter(Boolean)
                  .join(" · ");
                return (
                  <li key={page.id} className="[&>span]:w-full">
                    <Tooltip label={hint}>
                      <button
                      onClick={() => onSelectPage?.(page.id)}
                      className={`flex w-full items-start justify-between gap-2 rounded-md py-1.5 pr-2 text-left text-xs ${
                        page.parent_page_id ? "pl-5" : "pl-2"
                      } ${
                        active
                          ? "bg-[var(--primary)]/15 text-[var(--foreground)]"
                          : "text-[var(--muted-foreground)] hover:bg-[var(--muted)]/40 hover:text-[var(--foreground)]"
                      }`}
                    >
                      <span className="flex min-w-0 items-start gap-1.5">
                        {isOverview && (
                          <Compass className="mt-[1px] h-3 w-3 shrink-0 text-[var(--primary)]" />
                        )}
                        <span className="line-clamp-2">
                          {page.title || t("Untitled")}
                        </span>
                      </span>
                      <span className="flex shrink-0 items-center gap-1.5">
                        {bookmarked && (
                          <Bookmark
                            className="h-3 w-3 fill-[var(--primary)] text-[var(--primary)]"
                            aria-hidden="true"
                          />
                        )}
                        {/* The row hint carries status and bookmark details;
                            the mark stays compact in the chapter list. */}
                        <span
                          className={`inline-flex items-center ${
                            page.status === "ready" &&
                            visitedPageIds?.includes(page.id)
                              ? "opacity-45"
                              : ""
                          }`}
                        >
                          <ActivityMark
                            {...(PAGE_MARK[page.status] || RESTING_MARK)}
                            className="mt-[1px]"
                          />
                        </span>
                      </span>
                      </button>
                    </Tooltip>
                  </li>
                );
              })}
            </ul>
          </>
        )}
      </section>

      {onRebuild && <ReconstruirEscondido onRebuild={onRebuild} rebuilding={rebuilding} />}
    </aside>
  );
}

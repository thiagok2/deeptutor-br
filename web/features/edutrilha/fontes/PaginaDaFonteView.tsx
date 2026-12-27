"use client";

import Image from "next/image";
import { useMemo } from "react";
import { ArrowUp, ExternalLink, Printer } from "lucide-react";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { IndiceDaFonte } from "./IndiceDaFonte";
import { dataLegivel, indiceDaPagina, type PaginaDaFonte } from "./fontes";

/**
 * Fork (EduTrilha): como a fonte aparece para o gestor. Mesmo texto que o modelo leu, sem o que era instrução para
 * ele, com os links para o Observatório e as fontes oficiais (spec 20261224-0154-fontes-rastreaveis, R2).
 */
export function PaginaDaFonteView({ pagina }: { pagina: PaginaDaFonte }) {
  const data = dataLegivel(pagina.atualizado_em);
  const indice = useMemo(() => indiceDaPagina(pagina.corpo), [pagina.corpo]);
  const temIndice = indice.length >= 2 || indice.some((i) => i.filhos.length > 0);
  return (
    // O app trava a rolagem de html/body: a página rola por conta própria e, na impressão, solta tudo para sair inteira.
    <div className="pagina-da-fonte fixed inset-0 overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable] print:static print:overflow-visible print:bg-white">
      <style>{`@media print { html, body { height: auto !important; overflow: visible !important; } }`}</style>
      <header className="border-b border-[var(--border)] bg-gradient-to-b from-[#2563eb]/[0.08] to-transparent print:border-0 print:bg-none">
        <div className="mx-auto flex max-w-[880px] items-center gap-2 px-6 py-3 text-[12.5px] text-[var(--muted-foreground)]">
          <Image src="/brand/color-logo.png" alt="" width={18} height={18} className="h-[18px] w-[18px]" />
          <span className="font-semibold text-[#1e3a8a] dark:text-[#93b4ff]">EduTrilha Tutor</span>
          <span aria-hidden="true">·</span>
          <span>Fonte usada pelo parceiro</span>
          <button
            type="button"
            onClick={() => window.print()}
            aria-label="Imprimir esta página"
            className="ml-auto inline-flex h-8 w-8 items-center justify-center rounded-lg transition hover:bg-[var(--muted)] hover:text-[var(--foreground)] print:hidden"
          >
            <Printer size={16} aria-hidden="true" />
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-[880px] px-6 pb-16 pt-8">
        <h1 className="text-[26px] font-bold leading-tight text-[var(--foreground)]">{pagina.titulo}</h1>
        <p className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1 font-sans text-[12.5px] text-[var(--muted-foreground)]">
          <span>
            Arquivo <code className="rounded bg-[var(--muted)] px-1 py-0.5 text-[12px]">{pagina.arquivo}</code>
          </span>
          {data ? <span>· atualizado em {data}</span> : null}
          {pagina.observatorio ? (
            <>
              <span aria-hidden="true">·</span>
              <a
                href={pagina.observatorio}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1 font-medium text-[#1e3a8a] underline-offset-2 hover:underline dark:text-[#93b4ff]"
              >
                ver no Observatório <ExternalLink size={12} aria-hidden="true" />
              </a>
            </>
          ) : null}
        </p>

        {pagina.situacao === "sem revisão" ? (
          <p role="note" className="mt-4 rounded-xl border border-[var(--border)] bg-[var(--muted)]/50 px-4 py-2.5 text-[13px] text-[var(--muted-foreground)]">
            Texto da base, sem revisão: é o mesmo arquivo que o parceiro leu.
          </p>
        ) : null}

        {pagina.situacao === "anotação velha" ? (
          <p role="note" className="mt-4 rounded-xl border border-amber-500/30 bg-amber-500/10 px-4 py-2.5 text-[13px] text-[var(--foreground)]">
            Este arquivo mudou depois da última revisão desta página. O texto é o atual, mas alguns links podem faltar.
          </p>
        ) : null}

        {pagina.apresentacao ? (
          <div className="mt-5 text-[15px] text-[var(--muted-foreground)]">
            <MarkdownRenderer content={pagina.apresentacao} variant="prose" learningTextSize={15} />
          </div>
        ) : null}

        {pagina.origem ? (
          <section
            aria-label="De onde vêm estes dados"
            className="mt-6 rounded-2xl border border-[#1e3a8a]/20 bg-white/90 px-5 py-4 shadow-sm print:shadow-none dark:bg-white/5"
          >
            <h2 className="font-sans text-[13px] font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]">
              De onde vêm estes dados
            </h2>
            <div className="mt-2 text-[14px]">
              <MarkdownRenderer content={pagina.origem} variant="prose" learningTextSize={14} />
            </div>
          </section>
        ) : null}

        {temIndice ? <IndiceDaFonte itens={indice} /> : null}

        <article className="mt-8 text-[var(--foreground)]">
          <MarkdownRenderer content={pagina.corpo} variant="prose" learningTextSize={16} />
        </article>
      </main>

      {temIndice ? (
        <a
          href="#indice"
          aria-label="Voltar ao índice"
          className="fixed bottom-5 right-5 inline-flex items-center gap-1 rounded-full border border-[var(--border)] bg-[var(--background)]/95 px-3 py-1.5 font-sans text-[12.5px] text-[var(--muted-foreground)] shadow-sm backdrop-blur transition hover:text-[var(--foreground)] print:hidden"
        >
          <ArrowUp size={13} aria-hidden="true" /> Índice
        </a>
      ) : null}
    </div>
  );
}

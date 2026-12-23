"use client";

/**
 * fork (EduTrilha): o carrossel de telas de cada função na página Sobre
 * (specs/20261223-0815-rodape-e-sobre, requisitos 6 e 7).
 *
 * Uma tela grande, com o título embaixo, e as miniaturas numa fileira (que rola de lado quando não cabe); clicar numa
 * miniatura, ou nas setas, troca a tela grande. Com uma tela só, não há miniaturas nem setas. Tudo vem no HTML do
 * servidor (a tela, o texto alternativo e os títulos), para os buscadores lerem.
 */

import Image from "next/image";
import { useState } from "react";

export interface Tela {
  src: string;
  titulo: string;
  alt: string;
}

const SETA =
  "absolute top-1/2 z-10 -translate-y-1/2 rounded-full border border-[var(--border)] bg-[var(--card)]/90 px-2.5 py-1 text-sm text-[var(--foreground)] shadow-sm hover:bg-[var(--card)]";

export function GaleriaDeTelas({ telas, rotulo, grande = false }: { telas: Tela[]; rotulo: string; grande?: boolean }) {
  const [atual, setAtual] = useState(0);
  const tela = telas[atual];
  const varias = telas.length > 1;
  const ir = (passo: number) => setAtual((i) => (i + passo + telas.length) % telas.length);
  return (
    <div className="space-y-3">
      <figure className="relative min-w-0">
        <div className="relative">
          <Image
            key={tela.src}
            src={tela.src}
            alt={tela.alt}
            width={1280}
            height={800}
            sizes={grande ? "(min-width: 1024px) 900px, 100vw" : "(min-width: 768px) 460px, 100vw"}
            className="h-auto w-full rounded-xl border border-[var(--border)] shadow-[0_12px_32px_-16px_rgba(30,58,138,0.35)]"
          />
          {varias ? (
            <>
              <button type="button" aria-label={`${rotulo}: tela anterior`} onClick={() => ir(-1)} className={`${SETA} left-2`}>
                ‹
              </button>
              <button type="button" aria-label={`${rotulo}: próxima tela`} onClick={() => ir(1)} className={`${SETA} right-2`}>
                ›
              </button>
            </>
          ) : null}
        </div>
        <figcaption className="mt-2 text-xs text-[var(--muted-foreground)]" aria-live="polite">
          {tela.titulo}
          {varias ? ` · ${atual + 1} de ${telas.length}` : null}
        </figcaption>
      </figure>
      {varias ? (
        <ul aria-label={rotulo} className="flex gap-2 overflow-x-auto pb-1">
          {telas.map((t, i) => (
            <li key={t.src} className={grande ? "w-40 shrink-0" : "w-20 shrink-0"}>
              <button
                type="button"
                aria-pressed={i === atual}
                aria-label={`Ver a tela: ${t.titulo}`}
                onClick={() => setAtual(i)}
                className={`block w-full rounded-md border p-0.5 transition ${
                  i === atual
                    ? "border-[var(--primary)] ring-2 ring-[var(--primary)]/30"
                    : "border-[var(--border)] opacity-80 hover:border-[var(--primary)]/60 hover:opacity-100"
                }`}
              >
                <Image src={t.src} alt="" width={320} height={200} sizes="160px" className="h-auto w-full rounded" />
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

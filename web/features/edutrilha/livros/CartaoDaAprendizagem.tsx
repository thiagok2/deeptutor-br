"use client";

/**
 * Fork (EduTrilha): cartão de "Toda a aprendizagem" no padrão claro do Painel (specs/20261228-1540-vitrine-dos-livros,
 * D4). Mesmas props do `LearningCard` do upstream; quando o item é um livro, mostra a capa e a linha da ficha, e o
 * administrador ganha o botão da ficha, fora do link (o clique nele não abre o livro).
 */

import Link from "next/link";
import { useState, type ReactNode } from "react";
import { useTranslation } from "react-i18next";

import { ProgressRing } from "@/components/space/learning/ProgressRing";
import { formatRelativeTime } from "@/lib/relative-time";

import { capaGerada, enderecoDaCapa, type CapaGerada } from "./capa";
import { CapaDoLivro } from "./CapaDoLivro";
import { fichaDoLivro, linhaDaFicha, type FichaDoLivro } from "./ficha";
import { BotaoDaFicha } from "./FichaDoLivro";

interface LivroDaLista {
  id: string;
  content_workspace_id?: string | null;
  metadata?: Record<string, unknown> | null;
}

/** A chave do item de livro no painel do upstream: `book:<workspace>:<id>`. */
export function chaveDoLivro(livro: LivroDaLista): string {
  return `book:${livro.content_workspace_id || ""}:${livro.id}`;
}

export function CartaoDaAprendizagem({
  href,
  onClick,
  title,
  subtitle,
  icon,
  updatedAt,
  progress,
  livro,
  livros,
  chave,
}: {
  href: string;
  onClick?: () => void;
  title: string;
  subtitle?: ReactNode;
  icon: ReactNode;
  updatedAt?: number;
  progress?: number;
  /** O livro do cartão, quando já se sabe qual é. */
  livro?: LivroDaLista;
  /** Ou: a lista de livros e a chave do item, para achar o livro. */
  livros?: LivroDaLista[];
  chave?: string;
}) {
  const { i18n } = useTranslation();
  const doCartao = livro ?? (chave ? livros?.find((l) => chaveDoLivro(l) === chave) : undefined);
  const [salva, setSalva] = useState<FichaDoLivro | null>(null);
  const ficha = doCartao ? fichaDoLivro(salva ? { ...doCartao.metadata, edutrilha_ficha: salva } : doCartao.metadata) : null;
  const linha = ficha ? linhaDaFicha(ficha) : "";
  // Spec 20261228-1625-capa-por-ia (R4.1): a capa gerada aparece na miniatura do cartão.
  const [capaNova, setCapaNova] = useState<{ capa: CapaGerada | null } | null>(null);
  const capa = doCartao ? (capaNova ? capaNova.capa : capaGerada(doCartao.metadata)) : null;
  const imagem = doCartao ? enderecoDaCapa(doCartao.id, capa) : null;

  return (
    <div className="group flex h-full rounded-2xl border border-[#dbe6fb] bg-gradient-to-br from-white to-[#f3f7ff] shadow-[0_8px_24px_-20px_rgba(30,58,138,0.35)] transition hover:-translate-y-0.5 hover:border-[#2563eb]/40 hover:shadow-[0_12px_30px_-18px_rgba(37,99,235,0.45)] dark:border-[#1e3a8a]/40 dark:from-[#1e3a8a]/20 dark:to-[#1e3a8a]/5">
      <Link
        href={href}
        prefetch={false}
        onClick={onClick}
        className="flex min-h-[96px] min-w-0 flex-1 items-center gap-4 rounded-2xl px-4 py-3.5 focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#2563eb]"
      >
        {ficha ? (
          <CapaDoLivro ficha={ficha} imagem={imagem} />
        ) : (
          <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/40 dark:text-[#bfd3ff]">
            {icon}
          </span>
        )}
        <div className="min-w-0 flex-1">
          <h3 title={title} className="line-clamp-2 text-[14.5px] font-semibold leading-snug text-[#1e3a8a] dark:text-[#dbe6ff]">
            {title}
          </h3>
          {linha ? <p className="mt-1 truncate text-[12.5px] text-[#3b5590] dark:text-[#bfd3ff]">{linha}</p> : null}
          {subtitle ? <div className={`${linha ? "mt-0.5 line-clamp-1" : "mt-1 line-clamp-2"} text-xs text-[var(--muted-foreground)]`}>{subtitle}</div> : null}
        </div>
        <div className="flex shrink-0 flex-col items-end gap-2">
          {progress !== undefined ? <ProgressRing value={progress} /> : null}
          {updatedAt !== undefined && Number.isFinite(updatedAt) ? (
            <time dateTime={new Date(updatedAt * 1000).toISOString()} className="text-[11px] text-[var(--muted-foreground)]">
              {formatRelativeTime(updatedAt, i18n.language)}
            </time>
          ) : null}
        </div>
      </Link>
      {doCartao && ficha ? (
        <div className="flex shrink-0 items-start py-2 pr-2">
          <BotaoDaFicha bookId={doCartao.id} ficha={ficha} onSalvo={setSalva} capa={capa} onCapa={(nova) => setCapaNova({ capa: nova })} />
        </div>
      ) : null}
    </div>
  );
}

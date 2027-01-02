"use client";

/**
 * Fork (EduTrilha): as informações do livro (specs/20270102-1141-livros-do-5ano-e-livretos, 16b). Um "i" discreto na
 * linha do título: passar o mouse mostra o resumo; clicar abre os detalhes num modal (capa, autoria, edição,
 * lançamento, palavras-chave e descrição). Vale para todos; campo vazio não aparece.
 */

import { Info, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";

import Tooltip from "@/shared/ui/Tooltip";

import { capaGerada, enderecoDaCapa } from "./capa";
import { corDoAno } from "./coresDoAno";
import { EVENTO_FICHA, fichaDoLivro, linhasDeInfo, palavrasChave, resumoDaFicha, type FichaDoLivro } from "./ficha";

export interface LivroParaInfo {
  id: string;
  title?: string | null;
  description?: string | null;
  metadata?: Record<string, unknown> | null;
}

export function InfoDoLivro({ livro, aviso }: { livro: LivroParaInfo; aviso?: string }) {
  const [aberto, setAberto] = useState(false);
  const botao = useRef<HTMLButtonElement>(null);
  // A ficha salva nesta tela vale até o livro recarregar.
  const [salva, setSalva] = useState<{ id: string; ficha: FichaDoLivro } | null>(null);
  useEffect(() => {
    const ouvir = (e: Event) => {
      const d = (e as CustomEvent<{ bookId: string; ficha: FichaDoLivro }>).detail;
      if (d?.bookId === livro.id) setSalva({ id: livro.id, ficha: d.ficha });
    };
    window.addEventListener(EVENTO_FICHA, ouvir);
    return () => window.removeEventListener(EVENTO_FICHA, ouvir);
  }, [livro.id]);
  const ficha = fichaDoLivro(
    salva?.id === livro.id ? { ...livro.metadata, edutrilha_ficha: salva.ficha } : livro.metadata,
  );

  return (
    <>
      <Tooltip label="Sobre este livro" description={resumoDaFicha(ficha) || undefined} suppressed={aberto}>
        <button
          ref={botao}
          type="button"
          aria-label="Sobre este livro"
          aria-haspopup="dialog"
          onClick={() => setAberto(true)}
          className="rounded-full p-1.5 text-[#64748b] transition hover:bg-[#2563eb]/10 hover:text-[#1e3a8a] dark:text-[#bfd3ff]"
        >
          <Info size={16} strokeWidth={1.8} aria-hidden="true" />
        </button>
      </Tooltip>
      {aberto
        ? createPortal(
            <ModalDeInfo
              livro={livro}
              ficha={ficha}
              aviso={aviso}
              fechar={() => {
                setAberto(false);
                botao.current?.focus();
              }}
            />,
            document.body,
          )
        : null}
    </>
  );
}

function ModalDeInfo({
  livro,
  ficha,
  aviso,
  fechar,
}: {
  livro: LivroParaInfo;
  ficha: FichaDoLivro;
  aviso?: string;
  fechar: () => void;
}) {
  const botaoFechar = useRef<HTMLButtonElement>(null);
  const fecharAtual = useRef(fechar);
  fecharAtual.current = fechar;
  const [semImagem, setSemImagem] = useState(false);
  const imagem = enderecoDaCapa(livro.id, capaGerada(livro.metadata));
  const palavras = palavrasChave(ficha);
  const cor = corDoAno(ficha.ano) ?? "#1e3a8a";

  useEffect(() => {
    botaoFechar.current?.focus();
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") fecharAtual.current();
    };
    document.addEventListener("keydown", tecla);
    return () => document.removeEventListener("keydown", tecla);
  }, []);

  return (
    <div
      className="fixed inset-0 z-[80] flex items-center justify-center bg-[var(--overlay,rgba(15,23,42,0.35))] px-4"
      role="dialog"
      aria-modal="true"
      aria-label="Sobre este livro"
      onClick={fechar}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="max-h-[88vh] w-full max-w-lg overflow-y-auto rounded-2xl border border-[#dbe6fb] bg-[var(--card)] p-5 text-left shadow-xl"
      >
        <div className="mb-4 flex items-start justify-between gap-3">
          <h2 className="text-base font-semibold leading-snug text-[#1e3a8a] dark:text-[#bfd3ff]">{livro.title || "Livro"}</h2>
          <button
            ref={botaoFechar}
            type="button"
            onClick={fechar}
            aria-label="Fechar"
            className="shrink-0 rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--muted)]"
          >
            <X size={16} aria-hidden="true" />
          </button>
        </div>
        <div className="flex flex-col gap-4 sm:flex-row">
          {imagem && !semImagem ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={imagem}
              alt=""
              onError={() => setSemImagem(true)}
              className="aspect-[3/4] w-28 shrink-0 self-start rounded-r-lg rounded-l-sm object-cover shadow-[0_10px_24px_-12px_rgba(15,23,42,0.5)] sm:w-36"
            />
          ) : null}
          <dl className="grid min-w-0 flex-1 grid-cols-[auto_1fr] content-start gap-x-4 gap-y-2 text-[13px]">
            {linhasDeInfo(ficha).map(([rotulo, valor]) => (
              <div key={rotulo} className="contents">
                <dt className="text-[var(--muted-foreground)]">{rotulo}</dt>
                <dd className="min-w-0 font-medium text-[var(--foreground)] [overflow-wrap:anywhere]">{valor}</dd>
              </div>
            ))}
          </dl>
        </div>
        {palavras.length ? (
          <section className="mt-4">
            <h3 className="mb-1.5 text-[12.5px] text-[var(--muted-foreground)]">Palavras-chave</h3>
            <ul className="flex flex-wrap gap-1.5">
              {palavras.map((p) => (
                <li key={p} className="rounded-full border px-2.5 py-0.5 text-[12px] text-[var(--foreground)]" style={{ borderColor: `${cor}59`, backgroundColor: `${cor}12` }}>
                  {p}
                </li>
              ))}
            </ul>
          </section>
        ) : null}
        {livro.description ? (
          <p className="mt-4 text-[13px] leading-relaxed text-[var(--foreground)]">{livro.description}</p>
        ) : null}
        {aviso ? <p className="mt-4 border-t border-[var(--border)] pt-3 text-[12px] leading-snug text-[var(--muted-foreground)]">{aviso}</p> : null}
      </div>
    </div>
  );
}

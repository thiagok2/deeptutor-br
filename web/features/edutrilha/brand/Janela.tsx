"use client";

/**
 * fork (EduTrilha): a janela (modal) das telas do fork: cabeçalho fixo, corpo com rolagem, fecha com Esc, com o X ou
 * clicando fora, e o foco entra no X ao abrir. Quem abre devolve o foco ao próprio botão em `fechar`.
 */

import { X } from "lucide-react";
import { useEffect, useId, useRef, type ReactNode } from "react";
import { createPortal } from "react-dom";

export function Janela({
  titulo,
  apoio,
  abas,
  fechar,
  children,
}: {
  titulo: string;
  apoio?: ReactNode;
  abas?: ReactNode;
  fechar: () => void;
  children: ReactNode;
}) {
  const id = useId();
  const botaoFechar = useRef<HTMLButtonElement>(null);
  const fecharAtual = useRef(fechar);
  useEffect(() => {
    fecharAtual.current = fechar;
  }, [fechar]);
  useEffect(() => {
    botaoFechar.current?.focus();
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") fecharAtual.current();
    };
    document.addEventListener("keydown", tecla);
    return () => document.removeEventListener("keydown", tecla);
  }, []);
  return createPortal(
    <div
      className="fixed inset-0 z-[80] flex items-center justify-center bg-[var(--overlay,rgba(15,23,42,0.35))] px-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby={id}
      onClick={fechar}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="flex max-h-[88vh] w-full max-w-lg flex-col rounded-2xl border border-[#dbe6fb] bg-[var(--card)] text-left shadow-xl"
      >
        <div className={`border-b border-[var(--border)] px-5 pt-4 ${abas ? "" : "pb-4"}`}>
          <div className="flex items-start justify-between gap-3">
            <div>
              <h2 id={id} className="text-lg font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">
                {titulo}
              </h2>
              {apoio ? <p className="mt-0.5 text-[12.5px] text-[var(--muted-foreground)]">{apoio}</p> : null}
            </div>
            <button
              ref={botaoFechar}
              type="button"
              onClick={fechar}
              aria-label="Fechar"
              className="shrink-0 rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--muted)]"
            >
              <X size={18} aria-hidden="true" />
            </button>
          </div>
          {abas}
        </div>
        <div className="overflow-y-auto px-5 py-4">{children}</div>
      </div>
    </div>,
    document.body,
  );
}

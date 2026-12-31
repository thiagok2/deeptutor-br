"use client";

/**
 * fork (EduTrilha): a dica do ícone "i" (specs/20261231-1253-ajustes-de-layout-e-ux, D3 e D5).
 *
 * Tira dos cartões o texto que explica (exemplos, a frase inteira de um aviso), para o cartão ficar baixo. Abre ao
 * passar o mouse, no foco pelo teclado e ao tocar; fecha ao sair o mouse (se não foi fixada por clique ou toque), com
 * Esc ou ao tocar fora. O botão é irmão do cartão, não filho: botão dentro de botão não é HTML válido.
 */

import { Info } from "lucide-react";
import { useEffect, useId, useRef, useState, type ReactNode } from "react";

export function Dica({
  rotulo,
  children,
  lado = "direita",
  className = "",
}: {
  /** Nome do botão para leitor de tela, por exemplo "Mais sobre Leitura imersiva". */
  rotulo: string;
  children: ReactNode;
  /** De que lado do botão a dica se alinha (o lado em que há espaço). */
  lado?: "direita" | "esquerda";
  /** Posição do "i" (por exemplo `absolute right-2 top-2`); sem ela, `relative` no fluxo. */
  className?: string;
}) {
  const id = useId();
  const raiz = useRef<HTMLDivElement>(null);
  /** O ponteiro acabou de apertar o botão: o foco que vem junto é do clique, não do teclado. */
  const peloPonteiro = useRef(false);
  const [passando, setPassando] = useState(false);
  const [noFoco, setNoFoco] = useState(false);
  const [fixada, setFixada] = useState(false);
  const aberta = passando || noFoco || fixada;

  useEffect(() => {
    if (!aberta) return;
    const fechar = () => {
      setPassando(false);
      setNoFoco(false);
      setFixada(false);
    };
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") fechar();
    };
    const fora = (e: PointerEvent) => {
      if (raiz.current && !raiz.current.contains(e.target as Node)) fechar();
    };
    document.addEventListener("keydown", tecla);
    document.addEventListener("pointerdown", fora);
    return () => {
      document.removeEventListener("keydown", tecla);
      document.removeEventListener("pointerdown", fora);
    };
  }, [aberta]);

  return (
    <div ref={raiz} className={`inline-flex ${className || "relative"}`}>
      <button
        type="button"
        aria-label={rotulo}
        aria-expanded={aberta}
        aria-describedby={aberta ? id : undefined}
        onPointerEnter={(e) => e.pointerType === "mouse" && setPassando(true)}
        onPointerLeave={(e) => e.pointerType === "mouse" && setPassando(false)}
        onPointerDown={() => {
          peloPonteiro.current = true;
        }}
        onFocus={() => setNoFoco(!peloPonteiro.current)}
        onBlur={() => setNoFoco(false)}
        onClick={() => {
          peloPonteiro.current = false;
          setNoFoco(false);
          setPassando(false);
          setFixada((f) => !f);
        }}
        className="rounded-full p-1.5 text-[#64748b] transition hover:bg-[#2563eb]/10 hover:text-[#1e3a8a] dark:text-[#bfd3ff]"
      >
        <Info size={16} strokeWidth={1.8} aria-hidden="true" />
      </button>
      {aberta ? (
        <div
          id={id}
          data-et="dica"
          className={`absolute top-full z-50 mt-1.5 w-72 max-w-[calc(100vw-2rem)] rounded-xl border border-[#dbe6fb] bg-white p-3 text-left text-[12.5px] leading-snug text-[#334155] shadow-[0_12px_32px_-12px_rgba(30,58,138,0.35)] dark:border-[#1e3a8a]/50 dark:bg-[var(--card)] dark:text-[var(--foreground)] ${
            lado === "direita" ? "right-0" : "left-0"
          }`}
        >
          {children}
        </div>
      ) : null}
    </div>
  );
}

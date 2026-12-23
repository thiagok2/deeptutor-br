"use client";

import type { ReactNode } from "react";
import { Paperclip } from "lucide-react";

import { useListaGuiada } from "./useListaGuiada";

/**
 * O "+" da caixa de mensagem. Para o professor é só "Anexar arquivo": os outros
 * tipos de recurso voltam quando tiverem conteúdo (spec home guiada, req. 1.2).
 * Para o Administrador, o menu completo de sempre.
 */
export function RecursosOuAnexar({ anexar, children }: { anexar: () => void; children: ReactNode }) {
  const lista = useListaGuiada();
  if (!lista) return <>{children}</>;
  return (
    <button
      type="button"
      aria-label="Anexar arquivo"
      onClick={anexar}
      className="inline-flex h-8 items-center gap-1.5 rounded-lg px-2 text-[14px] font-medium text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)]"
    >
      <Paperclip size={17} strokeWidth={1.7} />
      <span>Anexar arquivo</span>
    </button>
  );
}

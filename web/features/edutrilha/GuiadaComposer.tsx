"use client";

import { useEffect, useState, type ReactNode } from "react";
import { Eye, EyeOff, Paperclip } from "lucide-react";

import { fetchAuthStatus } from "@/lib/auth";

import { definirPrevia, lerPrevia, PREVIA_EVENTO, useListaGuiada } from "./useListaGuiada";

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

function useEhAdministrador(): boolean {
  const [admin, setAdmin] = useState(false);
  useEffect(() => {
    let vivo = true;
    void fetchAuthStatus().then((s) => vivo && setAdmin(Boolean(s?.is_admin)));
    return () => {
      vivo = false;
    };
  }, []);
  return admin;
}

function usePrevia(): boolean {
  const [ligada, setLigada] = useState(false);
  useEffect(() => {
    const sincronizar = () => setLigada(lerPrevia());
    sincronizar();
    window.addEventListener(PREVIA_EVENTO, sincronizar);
    return () => window.removeEventListener(PREVIA_EVENTO, sincronizar);
  }, []);
  return ligada;
}

/** Item do menu do usuário: só o Administrador vê. */
export function PreviaProfessor() {
  const admin = useEhAdministrador();
  const ligada = usePrevia();
  if (!admin) return null;
  const Icone = ligada ? EyeOff : Eye;
  return (
    <button
      type="button"
      onClick={() => definirPrevia(!ligada)}
      className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-[13.5px] text-[var(--muted-foreground)] transition-colors hover:bg-[var(--background)]/50 hover:text-[var(--foreground)]"
    >
      <Icone size={16} strokeWidth={1.7} />
      <span className="truncate">{ligada ? "Voltar à minha tela" : "Ver como professor"}</span>
    </button>
  );
}

/** Faixa que lembra o Administrador de que está vendo a tela do professor. */
export function FaixaPrevia() {
  const admin = useEhAdministrador();
  const ligada = usePrevia();
  if (!admin || !ligada) return null;
  return (
    <div
      role="status"
      className="flex items-center justify-center gap-3 bg-[var(--accent)] px-3 py-1 text-[12.5px] text-[var(--accent-foreground)]"
    >
      <span>Você está vendo como professor.</span>
      <button type="button" onClick={() => definirPrevia(false)} className="font-semibold underline">
        Voltar
      </button>
    </div>
  );
}

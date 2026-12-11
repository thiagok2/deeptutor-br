"use client";

import { pedidoDoContexto, type Grupo } from "./modelo";
import { useContextoDaTela, useResumoDaEstacao } from "./useContexto";

const GRUPOS: Grupo[] = ["explain", "plan", "practice"];

/**
 * Explicar, Planejar e Praticar partindo da turma/estação selecionada (R4.6). Só escreve no
 * campo de mensagem; enviar continua sendo do professor. Sem seleção, não aparece (valem os
 * atalhos genéricos de hoje).
 */
export function AtalhosDoContexto({ onPick, disabled = false }: { onPick: (prompt: string) => void; disabled?: boolean }) {
  const { ativo, turma, estacao } = useContextoDaTela();
  const resumo = useResumoDaEstacao(turma?.id, estacao?.componente, estacao?.faixa);
  if (!ativo || !turma) return null;
  return (
    <div className="mx-auto mt-2 flex w-full max-w-[960px] flex-wrap justify-center gap-2 px-6">
      {GRUPOS.map((g) => {
        const p = pedidoDoContexto(g, turma, estacao, resumo);
        return (
          <button
            key={g}
            type="button"
            disabled={disabled}
            title={p.prompt}
            onClick={() => onPick(p.prompt)}
            className="rounded-full border border-[var(--border)] px-3 py-1 text-[13px] text-[var(--foreground)] transition hover:bg-[var(--muted)] disabled:opacity-50"
          >
            {p.label}
          </button>
        );
      })}
    </div>
  );
}

/** Há seleção? A tela decide entre estes atalhos e os genéricos. */
export function useTemContexto(): boolean {
  const { ativo, turma } = useContextoDaTela();
  return ativo && turma !== null;
}

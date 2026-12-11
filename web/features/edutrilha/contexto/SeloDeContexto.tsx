"use client";

import { X } from "lucide-react";

import { limparSelecao } from "./selecao";
import { anoPorExtenso, rotuloComponente } from "./modelo";
import { useContextoDaTela } from "./useContexto";

/** Selo "Conversando sobre: 7º A · Matemática · estação Básico", com o "x" para remover (R4.2, R4.4). */
export function SeloDeContexto() {
  const { ativo, turma, estacao } = useContextoDaTela();
  if (!ativo || !turma) return null;
  const partes = [
    [turma.nome, anoPorExtenso(turma.ano)].filter(Boolean).join(" ").trim(),
    estacao ? rotuloComponente(estacao.componente) : "",
    estacao ? `estação ${estacao.nome}` : "",
  ].filter(Boolean);
  return (
    <div className="mb-1.5 flex items-center justify-center">
      <span className="inline-flex max-w-full items-center gap-1.5 rounded-full border border-[var(--border)] bg-[var(--muted)] px-3 py-1 text-[12px] text-[var(--foreground)]">
        <span className="truncate">Conversando sobre: {partes.join(" · ")}</span>
        <button
          type="button"
          aria-label="Remover o contexto da conversa"
          onClick={limparSelecao}
          className="inline-flex size-4 shrink-0 items-center justify-center rounded-full hover:bg-[var(--background)]"
        >
          <X size={12} />
        </button>
      </span>
    </div>
  );
}

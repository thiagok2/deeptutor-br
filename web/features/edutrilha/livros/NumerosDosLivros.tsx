"use client";

/** Fork (EduTrilha): os três números do topo de "Toda a aprendizagem" (specs/20261228-1540-vitrine-dos-livros, R1.2). */

import { BookCheck, BookOpenText, Library, type LucideIcon } from "lucide-react";

import { contarLivros } from "./ficha";

export function NumerosDosLivros({ livros }: { livros: { reading?: { percent?: number } }[] }) {
  if (!livros.length) return null;
  const n = contarLivros(livros);
  const quadros: { rotulo: string; valor: number; icone: LucideIcon }[] = [
    { rotulo: "Livros disponíveis", valor: n.disponiveis, icone: Library },
    { rotulo: "Em leitura", valor: n.emLeitura, icone: BookOpenText },
    { rotulo: "Concluídos", valor: n.concluidos, icone: BookCheck },
  ];
  return (
    <section aria-label="Seus livros em números" className="mb-6 grid grid-cols-1 gap-3 sm:grid-cols-3">
      {quadros.map(({ rotulo, valor, icone: Icone }) => (
        <div
          key={rotulo}
          className="flex flex-col gap-1 rounded-2xl border border-[#dbe6fb] bg-gradient-to-br from-white to-[#eef4ff] px-5 py-3.5 shadow-[0_8px_24px_-18px_rgba(30,58,138,0.35)]"
        >
          <span className="flex items-center gap-2 text-[13px] font-medium text-[#3b5590]">
            <Icone size={16} strokeWidth={1.9} aria-hidden="true" />
            {rotulo}
          </span>
          <span className="text-[30px] font-bold leading-tight tabular-nums text-[#1e3a8a]">{valor.toLocaleString("pt-BR")}</span>
        </div>
      ))}
    </section>
  );
}

"use client";

/**
 * Fork (EduTrilha): capa do livro pelo tipo (specs/20261228-1540-vitrine-dos-livros, D4). Ícone e cor pelo tipo;
 * componente e ano na etiqueta. Sem tipo, a capa padrão de livro (R2.3).
 */

import { BarChart3, BookOpen, ListChecks, NotebookText, type LucideIcon } from "lucide-react";

import { etiquetaDaFicha, ROTULO_DO_TIPO, type FichaDoLivro, type TipoDoLivro } from "./ficha";

const VISUAL: Record<TipoDoLivro | "padrao", { icone: LucideIcon; fundo: string; tinta: string }> = {
  serie: { icone: BookOpen, fundo: "bg-[#dbe7fd]", tinta: "text-[#1d4ed8]" },
  questoes: { icone: ListChecks, fundo: "bg-[#e0f2fe]", tinta: "text-[#0369a1]" },
  livreto: { icone: NotebookText, fundo: "bg-[#ecfdf5]", tinta: "text-[#047857]" },
  gestor: { icone: BarChart3, fundo: "bg-[#ede9fe]", tinta: "text-[#6d28d9]" },
  padrao: { icone: BookOpen, fundo: "bg-[#eef2f8]", tinta: "text-[#64748b]" },
};

/** `cartao`: capa de 52×64 com etiqueta; `icone`: quadrado de 40 px, para caber onde hoje vai o ícone. */
export function CapaDoLivro({
  ficha,
  formato = "cartao",
  imagem,
}: {
  ficha: FichaDoLivro;
  formato?: "cartao" | "icone";
  /** Spec 20261228-1625-capa-por-ia (R4.1): com a capa gerada, a miniatura mostra a imagem. */
  imagem?: string | null;
}) {
  const visual = VISUAL[ficha.tipo ?? "padrao"];
  const Icone = visual.icone;
  const etiqueta = etiquetaDaFicha(ficha);
  const titulo = [ficha.tipo ? ROTULO_DO_TIPO[ficha.tipo] : "Livro", etiqueta].filter(Boolean).join(" · ");
  if (imagem && formato === "cartao") {
    return (
      <span
        data-capa="imagem"
        title={titulo}
        className="relative block h-16 w-12 shrink-0 overflow-hidden rounded-r-md rounded-l-sm shadow-[0_6px_14px_-8px_rgba(30,58,138,0.5),inset_3px_0_0_rgba(15,23,42,0.12)]"
      >
        <img src={imagem} alt="" className="h-full w-full object-cover" />
      </span>
    );
  }
  if (formato === "icone") {
    return (
      <span
        data-capa={ficha.tipo ?? "padrao"}
        title={titulo}
        className={`flex h-10 w-10 items-center justify-center rounded-xl ${visual.fundo} ${visual.tinta}`}
      >
        <Icone size={19} strokeWidth={1.9} aria-hidden="true" />
      </span>
    );
  }
  return (
    <span
      data-capa={ficha.tipo ?? "padrao"}
      title={titulo}
      className={`relative flex h-16 w-[52px] shrink-0 flex-col items-center justify-center gap-1 overflow-hidden rounded-lg ${visual.fundo} ${visual.tinta} shadow-[inset_3px_0_0_rgba(15,23,42,0.08)]`}
    >
      <Icone size={20} strokeWidth={1.9} aria-hidden="true" />
      {etiqueta ? <span className="px-0.5 text-center text-[9.5px] font-bold leading-tight tracking-tight">{etiqueta}</span> : null}
    </span>
  );
}

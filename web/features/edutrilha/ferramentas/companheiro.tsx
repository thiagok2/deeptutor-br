"use client";

/**
 * fork (EduTrilha): o companheiro do Caderno só para quem tem a Escrita com IA
 * (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D3). A página do upstream
 * (`co-writer/[docId]/page.tsx`) passa o companheiro por aqui: `companion={companheiroDoFork(Companion)}`.
 *
 * Com `escrita_ia`, o companheiro de sempre. Sem, um aviso curto no lugar (as notas continuam); enquanto a resposta não
 * chega, nada. O servidor recusa o turno de todo jeito (`ferramentas/turno.py`).
 */

import { Sparkles, X } from "lucide-react";
import type { ComponentType } from "react";

import type { NoteCompanionProps } from "@/features/notes/components/note-companion-props";

import { useFerramentas } from "./ferramentas";

/** O mesmo texto da recusa do servidor (`ferramentas/turno.py::MENSAGEM`). */
export const SEM_ESCRITA_IA = "A conversa com a IA no caderno é uma ferramenta do gestor. Suas notas continuam aqui.";

function AvisoSemEscrita({ onClose }: Pick<NoteCompanionProps, "onClose">) {
  return (
    <aside className="dt-note-companion" aria-label="Escrita com IA">
      <header className="dt-note-companion-head">
        <Sparkles size={15} strokeWidth={1.8} className="shrink-0 text-[var(--primary)]" aria-hidden />
        <h2 className="flex-1">Escrita com IA</h2>
        <button className="dt-note-icon-button" aria-label="Fechar" onClick={onClose}>
          <X size={16} strokeWidth={1.7} />
        </button>
      </header>
      <div className="dt-note-companion-welcome">
        <p>{SEM_ESCRITA_IA}</p>
      </div>
    </aside>
  );
}

/** Um invólucro por companheiro: chamado a cada render da página, devolve sempre o mesmo componente (não remonta). */
const involucros = new WeakMap<ComponentType<NoteCompanionProps>, ComponentType<NoteCompanionProps>>();

export function companheiroDoFork(Companheiro: ComponentType<NoteCompanionProps>): ComponentType<NoteCompanionProps> {
  const pronto = involucros.get(Companheiro);
  if (pronto) return pronto;
  function CompanheiroDoFork(props: NoteCompanionProps) {
    const ferramentas = useFerramentas();
    if (ferramentas === null) return null;
    if (!ferramentas.escrita_ia) return <AvisoSemEscrita onClose={props.onClose} />;
    return <Companheiro {...props} />;
  }
  involucros.set(Companheiro, CompanheiroDoFork);
  return CompanheiroDoFork;
}

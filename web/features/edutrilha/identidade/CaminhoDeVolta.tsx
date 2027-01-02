"use client";

/**
 * fork (EduTrilha): "⌂ Início › página" no alto de toda tela (pedido de 29/12, na conferência da spec
 * 20261229-0144-painel-do-professor-e-ferramentas-do-gestor). Leva ao início do perfil da tela: o painel do admin, o do
 * gestor (no modo gestor) ou o do professor (docente e gestor no modo professor), inclusive para o administrador vendo
 * como alguém. Na própria página inicial não aparece. Mora no cabeçalho do fork (`CabecalhoIdentidade`): nenhuma
 * chamada nova no upstream.
 */

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ChevronRight, House } from "lucide-react";

import { TELA_DO_INICIO, useInicioDecidido } from "../painel/inicio";

/** Nome curto das páginas conhecidas; as outras mostram só o "Início". */
const PAGINAS: [string, string][] = [
  ["/painel-do-professor", "Painel do professor"],
  ["/painel-do-gestor", "Painel do gestor"],
  ["/painel", "Painel"],
  ["/learning/books", "Livros"],
  ["/learning/reading", "Leitura imersiva"],
  ["/learning", "Aprendizagem"],
  ["/banco-de-questoes", "Banco de questões"],
  ["/co-writer", "Escrita com IA"], // spec 20261231-2254, D8
  ["/notebooks", "Cadernos"],
  ["/professores", "Equipe e cota"],
  ["/mensagens", "Mensagens"],
  ["/ficha", "Meu resumo"],
  ["/chat", "Conversa"],
];

export function nomeDaPagina(caminho: string): string | null {
  const achada = PAGINAS.find(([p]) => caminho === p || caminho.startsWith(`${p}/`));
  return achada ? achada[1] : null;
}

export function CaminhoDeVolta() {
  const caminho = usePathname() || "";
  const inicio = useInicioDecidido();
  if (!inicio || caminho === inicio || caminho === TELA_DO_INICIO) return null; // em /inicio a pessoa já está indo
  const pagina = nomeDaPagina(caminho);
  return (
    <nav aria-label="Caminho" className="et-topo-inicio flex shrink-0 items-center gap-1 text-[12.5px] max-md:hidden">
      <Link
        href={inicio}
        prefetch={false}
        className="inline-flex items-center gap-1 rounded-full px-2 py-0.5 font-medium text-[#1e3a8a] transition hover:bg-[#1e3a8a]/[0.07] dark:text-[#93b4ff]"
      >
        <House size={14} strokeWidth={2} aria-hidden="true" />
        Início
      </Link>
      {pagina ? (
        <>
          <ChevronRight size={13} className="text-[var(--muted-foreground)]" aria-hidden="true" />
          <span aria-current="page" className="mr-2 text-[var(--muted-foreground)]">
            {pagina}
          </span>
        </>
      ) : null}
    </nav>
  );
}

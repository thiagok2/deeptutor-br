"use client";

/**
 * Fork (EduTrilha): os quatro cartões de "Toda a aprendizagem" para professores e gestores
 * (specs/20261228-0008-livros-publicados, D4, R6). O administrador continua com os cartões do upstream.
 *
 * | Cartão            | Estado                                            | Leva a              |
 * |-------------------|---------------------------------------------------|---------------------|
 * | Livros            | ativo                                             | a estante           |
 * | Prática           | ativo para quem tem turma; senão desabilitado     | o banco de questões |
 * | Trilha de Domínio | desabilitado: "Disponível nos períodos de formação" | —                 |
 * | Leitura imersiva  | ativo para quem tem a leitura (o gestor no modo gestor); senão desabilitado | a leitura |
 *
 * A Leitura imersiva segue `/api/edutrilha/ferramentas` (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor,
 * D9, R6.6); a Trilha de Domínio continua desabilitada para todos.
 */

import Link from "next/link";
import { BookOpen, BookText, ClipboardCheck, Route, type LucideIcon } from "lucide-react";

import { useFerramentas } from "../ferramentas/ferramentas";
import { usePapel } from "../papel/usePapel";
import { useVeTudo } from "../SoAdmin";

export const FORMACAO = "Disponível nos períodos de formação";
export const SEM_TURMA = "Para quem tem turma";
/** A estante vazia de quem só lê (no lugar do convite para criar livro). */
export const SEM_LIVROS_PUBLICADOS = "Os livros da equipe aparecem aqui quando forem publicados.";

interface Caminho {
  titulo: string;
  descricao: string;
  Icone: LucideIcon;
  href?: string;
  /** Texto do cartão desabilitado. */
  fechado?: string;
}

export function caminhosDoProfessor(temTurma: boolean, leitura = false): Caminho[] {
  return [
    { titulo: "Livros", descricao: "Os livros da equipe, para ler e estudar com a turma.", Icone: BookOpen, href: "/learning/books" },
    temTurma
      ? { titulo: "Prática", descricao: "Questões por componente e descritor, com anos e níveis.", Icone: ClipboardCheck, href: "/banco-de-questoes" }
      : { titulo: "Prática", descricao: "Questões por componente e descritor, com anos e níveis.", Icone: ClipboardCheck, fechado: SEM_TURMA },
    { titulo: "Trilha de Domínio", descricao: "Um mapa do que dominar, com revisões.", Icone: Route, fechado: FORMACAO },
    leitura
      ? { titulo: "Leitura imersiva", descricao: "Ler um material com o tutor ao lado.", Icone: BookText, href: "/learning/reading" }
      : { titulo: "Leitura imersiva", descricao: "Ler um material com o tutor ao lado.", Icone: BookText, fechado: FORMACAO },
  ];
}

export function CaminhosDoProfessor() {
  const admin = useVeTudo();
  const papel = usePapel();
  const ferramentas = useFerramentas();
  if (admin) return null;
  const temTurma = papel.docente || papel.podeModoProfessor;
  const leitura = Boolean(ferramentas?.leitura);
  return (
    <section aria-label="Caminhos" data-testid="caminhos-do-professor" className="mb-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      {caminhosDoProfessor(temTurma, leitura).map(({ titulo, descricao, Icone, href, fechado }) => {
        const corpo = (
          <>
            <span
              className={`mb-3 flex h-10 w-10 items-center justify-center rounded-xl ${
                fechado ? "bg-slate-100 text-slate-400 dark:bg-slate-800" : "bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/40 dark:text-[#bfd3ff]"
              }`}
            >
              <Icone size={19} aria-hidden="true" />
            </span>
            <span className="block text-[14.5px] font-semibold text-[#1e3a8a] dark:text-[#dbe6ff]">{titulo}</span>
            <span className="mt-1 block text-[12.5px] leading-snug text-[var(--muted-foreground)]">{descricao}</span>
            {fechado ? <span className="mt-2 block text-[11.5px] font-medium text-slate-500">{fechado}</span> : null}
          </>
        );
        const base = "block h-full rounded-2xl border p-4 text-left";
        return fechado ? (
          <div key={titulo} aria-disabled="true" data-caminho={titulo} className={`${base} cursor-not-allowed border-[var(--border)] bg-[var(--card)] opacity-70`}>
            {corpo}
          </div>
        ) : (
          <Link
            key={titulo}
            href={href ?? "#"}
            prefetch={false}
            data-caminho={titulo}
            className={`${base} border-[#dbe6fb] bg-gradient-to-br from-white to-[#f3f7ff] transition hover:-translate-y-0.5 hover:border-[#2563eb]/40 dark:border-[#1e3a8a]/40 dark:from-[#1e3a8a]/20 dark:to-[#1e3a8a]/5`}
          >
            {corpo}
          </Link>
        );
      })}
    </section>
  );
}

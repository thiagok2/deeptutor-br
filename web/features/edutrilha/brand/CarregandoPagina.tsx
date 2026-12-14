"use client";

/**
 * Carregamento das páginas do EduTrilha: o livro folheando (o mesmo da entrada), mais suave, com uma
 * mensagem genérica. Use onde antes havia só o texto "Carregando…". `dentro` serve para carregar uma
 * parte da página (um painel) sem ocupar a tela inteira.
 */
import { LivroCarregando } from "./LivroCarregando";

export function CarregandoPagina({
  mensagem = "Carregando…",
  dentro = false,
}: {
  mensagem?: string;
  dentro?: boolean;
}) {
  return (
    <div
      role="status"
      aria-live="polite"
      className={`flex flex-col items-center justify-center gap-5 px-6 text-center ${dentro ? "py-14" : "h-full min-h-[60vh]"}`}
    >
      <LivroCarregando className="w-[min(22rem,80vw)] opacity-70" />
      <p className="text-[15px] font-medium text-[#1e3a8a]/80">{mensagem}</p>
    </div>
  );
}

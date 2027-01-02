"use client";

/**
 * fork (EduTrilha): a leitura do livro com mais texto e menos moldura (specs/20261231-1253-ajustes-de-layout-e-ux, D6
 * e D6a). Chamado de `BooksRoute.tsx` (upstream) em três pontos, listados em `specs/docs/como-estender-o-fork.md`:
 *
 * - `mostrarAtividadeDoLivro` (passado à `AtividadeNaLinhaDoLivro`): a barra do gerador ("Esboçar o plano · N/N capítulos") só para quem edita e só com
 *   trabalho de fato (livro ou capítulo não pronto, geração rodando). Os livros montados pelo script (`livros/`) não têm a proposta do gerador, e o upstream os
 *   via como "esboçando o plano" para sempre, mesmo prontos.
 * - `BarraDoLivro`: na linha do título da página (lugar de ações do upstream, `PageBarSlot name="actions"`; no celular,
 *   na linha do título do livro): o botão "Capítulos" do celular e o lugar do botão da atividade.
 * - `AtividadeNaLinhaDoLivro`: desenha a barra do gerador nesse lugar, compacta (`.et-atividade-na-linha`), na
 *   leitura; fora dela, onde sempre esteve.
 *
 * O aviso de livro compartilhado (somente leitura) sai do alto da leitura e vai para o "i" desta mesma linha
 * (corte 11e; desde 02/01/2027 o "i" é o `InfoDoLivro`, com a ficha do livro, e aparece para todos): a faixa do upstream fica no código e o `theme.css` a esconde.
 *
 * O botão "Capítulos" não copia a lista: abre a própria lista do upstream (`[data-et="livro-capitulos"]`), que no
 * celular fica escondida e vira gaveta pelo CSS (`theme.css`, `[data-et-capitulos="aberto"]`).
 */

import { ListTree } from "lucide-react";
import { cloneElement, isValidElement, useEffect, useState, useSyncExternalStore, type ReactElement, type ReactNode } from "react";
import { createPortal } from "react-dom";

import { PageBarSlot } from "@/components/layout/PageChrome";

import { InfoDoLivro, type LivroParaInfo } from "./InfoDoLivro";

/** O aviso do livro compartilhado, agora no fim das informações do livro (o texto do upstream, em português). */
export function avisoDoLivroCompartilhado(podeEditar: boolean): string {
  return podeEditar
    ? "Livro compartilhado: mudanças no conteúdo valem para todos que o acessam. Seu progresso de leitura e suas capturas ficam só para você."
    : "Livro compartilhado (somente leitura): seu progresso de leitura, seus marcadores e suas capturas ficam só para você.";
}

/** O pedaço do detalhe do livro que decide a barra do gerador. */
export interface DetalheParaAtividade {
  book?: { status?: string | null } | null;
  generation?: { working?: boolean | null } | null;
  pages?: { status?: string | null }[] | null;
}

/**
 * A barra do gerador aparece só para quem edita, e some quando não há trabalho nenhum: livro pronto, todos os
 * capítulos prontos e nada rodando (D6, D6a). Um capítulo sendo gerado de novo num livro pronto continua mostrando.
 */
export function mostrarAtividadeDoLivro(podeEditar: boolean, detalhe: DetalheParaAtividade | null | undefined): boolean {
  if (!podeEditar) return false;
  if (!detalhe?.book || detalhe.book.status !== "ready") return true;
  if (detalhe.generation?.working) return true;
  return (detalhe.pages ?? []).some((p) => p.status && p.status !== "ready");
}

// --- o lugar do botão da atividade (a BarraDoLivro cria; a AtividadeNaLinhaDoLivro usa) ------------------------------

let lugar: HTMLElement | null = null;
const ouvintes = new Set<() => void>();
function definirLugar(no: HTMLElement | null) {
  if (lugar === no) return;
  lugar = no;
  ouvintes.forEach((o) => o());
}
function useLugar(): HTMLElement | null {
  return useSyncExternalStore(
    (o) => {
      ouvintes.add(o);
      return () => ouvintes.delete(o);
    },
    () => lugar,
    () => null,
  );
}

/**
 * A barra do gerador: escondida quando não há trabalho (`mostrar` falso), na linha do livro na leitura, e onde sempre
 * esteve nas telas de criar e de estrutura. Escondida, continua montada (`hidden`): o componente do upstream é quem
 * acompanha a geração, e o teste dele (`book-deep-link-loading`) conta com isso.
 */
export function AtividadeNaLinhaDoLivro({
  naLeitura,
  mostrar = true,
  children,
}: {
  naLeitura: boolean;
  mostrar?: boolean;
  children: ReactNode;
}) {
  const alvo = useLugar();
  if (!isValidElement(children)) return <>{children}</>;
  const barra = children as ReactElement<{ className?: string }>;
  if (!mostrar) return cloneElement(barra, { className: "hidden" });
  if (!naLeitura || !alvo) return <>{children}</>;
  return createPortal(cloneElement(barra, { className: "et-atividade-na-linha" }), alvo);
}

// --- a gaveta dos capítulos no celular -----------------------------------------------------------------------------

const RAIZ = "[data-et-livro]";
const LISTA = '[data-et="livro-capitulos"]';

function marcarGaveta(aberta: boolean) {
  const raiz = document.querySelector<HTMLElement>(RAIZ);
  if (!raiz) return;
  if (aberta) raiz.setAttribute("data-et-capitulos", "aberto");
  else raiz.removeAttribute("data-et-capitulos");
}

/** Na linha do título: "Capítulos" (abaixo de 1024 px, na leitura; `theme.css`) e o lugar do botão da atividade. */
export function BarraDoLivro({
  naLeitura,
  livro,
  compartilhado = false,
  podeEditar = false,
}: {
  naLeitura: boolean;
  /** O livro aberto: dá o "i" com as informações dele. */
  livro?: LivroParaInfo | null;
  /** Livro compartilhado (`book.source === "shared"`): o aviso entra nas informações. */
  compartilhado?: boolean;
  podeEditar?: boolean;
}) {
  const [aberta, setAberta] = useState(false);

  useEffect(() => {
    marcarGaveta(aberta);
    if (!aberta) return;
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") setAberta(false);
    };
    // Escolher um capítulo (ou voltar aos livros) na lista fecha a gaveta.
    const clique = (e: MouseEvent) => {
      const alvo = e.target as Element | null;
      if (alvo?.closest(`${LISTA} button, ${LISTA} a`)) setAberta(false);
    };
    document.addEventListener("keydown", tecla);
    document.addEventListener("click", clique);
    return () => {
      document.removeEventListener("keydown", tecla);
      document.removeEventListener("click", clique);
    };
  }, [aberta]);

  // Fora da leitura (ou ao sair da página), a gaveta não fica marcada.
  useEffect(() => {
    if (!naLeitura) setAberta(false);
    return () => marcarGaveta(false);
  }, [naLeitura]);

  return (
    <PageBarSlot name="actions" className="ml-auto flex shrink-0 items-center gap-1.5 pr-2">
      <span className="flex items-center gap-1.5">
        {naLeitura ? (
          <button
            type="button"
            onClick={() => setAberta((a) => !a)}
            aria-expanded={aberta}
            className="et-botao-capitulos items-center gap-1.5 rounded-full border border-[#1e3a8a]/20 bg-white px-3 py-1 text-[13px] font-medium text-[#1e3a8a] dark:bg-transparent dark:text-[#93b4ff]"
          >
            <ListTree size={14} aria-hidden="true" />
            Capítulos
          </button>
        ) : null}
        <span ref={definirLugar} className="et-lugar-da-atividade inline-flex items-center" />
        {naLeitura && livro ? (
          <InfoDoLivro livro={livro} aviso={compartilhado ? avisoDoLivroCompartilhado(podeEditar) : undefined} />
        ) : null}
      </span>
      {aberta ? (
        <button
          type="button"
          aria-label="Fechar os capítulos"
          onClick={() => setAberta(false)}
          className="et-fundo-da-gaveta fixed inset-0 z-[55] cursor-default bg-[var(--overlay,rgba(15,23,42,0.35))]"
        />
      ) : null}
    </PageBarSlot>
  );
}

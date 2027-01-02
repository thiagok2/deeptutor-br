/**
 * Fork (EduTrilha): ficha do livro — autor, revisor, tipo, componente e ano (specs/20261228-1540-vitrine-dos-livros).
 * Mora em `book.metadata.edutrilha_ficha` (D1). Os livros de questões montados por script sem ficha têm tipo,
 * componente e ano deduzidos da marca `edutrilha_livro_montado` (D3); a ficha preenchida sempre vence.
 */

import { apiFetch, apiUrl } from "@/lib/api";

export type TipoDoLivro = "serie" | "questoes" | "livreto" | "gestor";
export type ComponenteDoLivro = "LP" | "MT";

export interface FichaDoLivro {
  autor?: string;
  revisor?: string;
  tipo?: TipoDoLivro;
  componente?: ComponenteDoLivro;
  ano?: string;
}

export const ROTULO_DO_TIPO: Record<TipoDoLivro, string> = {
  serie: "Série",
  questoes: "Questões e resoluções",
  livreto: "Livreto",
  gestor: "Gestor",
};

const TIPOS = new Set<string>(["serie", "questoes", "livreto", "gestor"]);
const COMPONENTES = new Set<string>(["LP", "MT"]);
const MARCA_MONTADO = /^questoes-(lp|mt)-(\d+)ano$/;

function texto(valor: unknown): string | undefined {
  return typeof valor === "string" && valor.trim() ? valor.trim() : undefined;
}

/** A ficha gravada, limpa: só campos conhecidos e válidos. */
export function fichaGravada(metadata: Record<string, unknown> | null | undefined): FichaDoLivro {
  const bruto = metadata?.edutrilha_ficha;
  if (!bruto || typeof bruto !== "object") return {};
  const f = bruto as Record<string, unknown>;
  const ficha: FichaDoLivro = {};
  const autor = texto(f.autor);
  const revisor = texto(f.revisor);
  const ano = texto(f.ano);
  if (autor) ficha.autor = autor;
  if (revisor) ficha.revisor = revisor;
  if (typeof f.tipo === "string" && TIPOS.has(f.tipo)) ficha.tipo = f.tipo as TipoDoLivro;
  if (typeof f.componente === "string" && COMPONENTES.has(f.componente)) ficha.componente = f.componente as ComponenteDoLivro;
  if (ano) ficha.ano = ano;
  return ficha;
}

/** A ficha que a tela mostra: a gravada, completada pela marca dos livros montados (D3). */
export function fichaDoLivro(metadata: Record<string, unknown> | null | undefined): FichaDoLivro {
  const ficha = fichaGravada(metadata);
  const marca = metadata?.edutrilha_livro_montado;
  const achado = typeof marca === "string" ? MARCA_MONTADO.exec(marca) : null;
  if (!achado) return ficha;
  return {
    tipo: "questoes",
    componente: achado[1].toUpperCase() as ComponenteDoLivro,
    ano: `${achado[2]}º`,
    ...ficha,
  };
}

/** "MT · 9º" (ou só um dos dois; vazio sem nenhum). */
export function etiquetaDaFicha(ficha: FichaDoLivro): string {
  return [ficha.componente, ficha.ano].filter(Boolean).join(" · ");
}

/** "Autor: … · Revisão: …" (só o que existir; vazio sem nenhum). */
export function linhaDaFicha(ficha: FichaDoLivro): string {
  return [ficha.autor && `Autor: ${ficha.autor}`, ficha.revisor && `Revisão: ${ficha.revisor}`].filter(Boolean).join(" · ");
}

export interface NumerosDeLivros {
  disponiveis: number;
  emLeitura: number;
  concluidos: number;
}

/** Disponíveis, em leitura (progresso entre 0 e 100) e concluídos (100). */
export function contarLivros(livros: { reading?: { percent?: number } }[]): NumerosDeLivros {
  let emLeitura = 0;
  let concluidos = 0;
  for (const livro of livros) {
    const pct = livro.reading?.percent ?? 0;
    if (pct >= 100) concluidos += 1;
    else if (pct > 0) emLeitura += 1;
  }
  return { disponiveis: livros.length, emLeitura, concluidos };
}

/** Grava a ficha (só admin; a rota recusa os outros). Devolve a ficha como ficou gravada. */
export async function salvarFicha(bookId: string, ficha: FichaDoLivro): Promise<FichaDoLivro> {
  const corpo = {
    autor: ficha.autor ?? "",
    revisor: ficha.revisor ?? "",
    tipo: ficha.tipo ?? "",
    componente: ficha.componente ?? "",
    ano: ficha.ano ?? "",
  };
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/ficha`), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
    skipAuthRedirect: true,
  });
  if (!r.ok) {
    let detalhe = "";
    try {
      const j = (await r.json()) as { detail?: unknown };
      detalhe = typeof j.detail === "string" ? j.detail : "";
    } catch {
      /* sem corpo */
    }
    throw new Error(detalhe || "Não consegui salvar a ficha agora.");
  }
  const j = (await r.json()) as { ficha?: Record<string, unknown> };
  return fichaGravada({ edutrilha_ficha: j.ficha ?? {} });
}


/** Avisa a barra lateral que o título do livro mudou. */
export const EVENTO_TITULO = "edutrilha:titulo";

/** Muda o título do livro (só admin). Devolve o título gravado, já limpo. */
export async function salvarTitulo(bookId: string, titulo: string): Promise<string> {
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/titulo`), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ titulo }),
    skipAuthRedirect: true,
  });
  if (!r.ok) {
    let detalhe = "";
    try {
      const j = (await r.json()) as { detail?: unknown };
      detalhe = typeof j.detail === "string" ? j.detail : "";
    } catch {
      /* sem corpo */
    }
    throw new Error(detalhe || "Não consegui mudar o título agora.");
  }
  const { titulo: gravado } = (await r.json()) as { titulo: string };
  window.dispatchEvent(new CustomEvent(EVENTO_TITULO, { detail: { bookId, titulo: gravado } }));
  return gravado;
}

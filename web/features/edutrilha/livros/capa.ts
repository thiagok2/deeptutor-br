/**
 * Fork (EduTrilha): a capa por IA do livro (specs/20261228-1625-capa-por-ia, D1–D2). Mora em
 * `book.metadata.edutrilha_capa`; a imagem sai de `/api/edutrilha/livros/{id}/capa?v={versao}`.
 */

import { apiFetch, apiUrl } from "@/lib/api";

export interface CapaGerada {
  arquivo?: string;
  versao?: number;
  gerada_em?: number;
  modelo?: string;
  estilo?: string;
}

/** A capa gravada no livro, ou null quando não há. */
export function capaGerada(metadata: Record<string, unknown> | null | undefined): CapaGerada | null {
  const bruto = metadata?.edutrilha_capa;
  if (!bruto || typeof bruto !== "object") return null;
  const capa = bruto as CapaGerada;
  return capa.arquivo ? capa : null;
}

/** O endereço da imagem; a versão na URL troca o cache quando a capa é gerada de novo. */
export function enderecoDaCapa(bookId: string, capa: CapaGerada | null): string | null {
  if (!capa?.arquivo) return null;
  return apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/capa?v=${capa.versao ?? 1}`);
}

async function detalheDoErro(r: Response, padrao: string): Promise<string> {
  try {
    const j = (await r.json()) as { detail?: unknown };
    if (typeof j.detail === "string" && j.detail) return j.detail;
  } catch {
    /* sem corpo */
  }
  return padrao;
}

/** Gera (ou gera de novo) a capa. Só admin; leva uns 30 s. */
export async function gerarCapa(bookId: string): Promise<CapaGerada> {
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/capa`), {
    method: "POST",
    skipAuthRedirect: true,
  });
  if (!r.ok) throw new Error(await detalheDoErro(r, "Não consegui gerar a capa agora."));
  const j = (await r.json()) as { capa?: CapaGerada };
  return j.capa ?? {};
}

/** Apaga a capa; o livro volta à capa desenhada. */
export async function apagarCapa(bookId: string): Promise<void> {
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/capa`), {
    method: "DELETE",
    skipAuthRedirect: true,
  });
  if (!r.ok) throw new Error(await detalheDoErro(r, "Não consegui apagar a capa agora."));
}

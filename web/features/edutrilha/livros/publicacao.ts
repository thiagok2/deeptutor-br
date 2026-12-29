/**
 * Fork (EduTrilha): publicar o livro para professores e gestores (specs/20261228-0008-livros-publicados, D3).
 * Só o administrador chama; a rota recusa os outros.
 */

import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { useVeTudo } from "../SoAdmin";

export async function lerPublicados(): Promise<Set<string>> {
  const r = await apiFetch(apiUrl("/api/edutrilha/livros/publicados"), { skipAuthRedirect: true });
  if (!r.ok) throw new Error("Não consegui ler os livros publicados.");
  const j = (await r.json()) as { livros?: string[] };
  return new Set(j.livros ?? []);
}

/** Avisa as outras telas abertas (botão da barra lateral e ficha) que a publicação mudou. */
export const EVENTO_PUBLICACAO = "edutrilha:publicacao";

export async function mudarPublicacao(bookId: string, publicado: boolean): Promise<void> {
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/publicacao`), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ publicado }),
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
    throw new Error(detalhe || "Não consegui mudar a publicação agora.");
  }
  window.dispatchEvent(new CustomEvent(EVENTO_PUBLICACAO, { detail: { bookId, publicado } }));
}

/** O estado de publicação de um livro (``null`` enquanto lê), acompanhando mudanças feitas em outra parte da tela. */
export function usePublicacao(bookId: string): { publicado: boolean | null; falhou: boolean } {
  const [publicado, setPublicado] = useState<boolean | null>(null);
  const [falhou, setFalhou] = useState(false);
  useEffect(() => {
    let vivo = true;
    setPublicado(null);
    setFalhou(false);
    lerPublicados()
      .then((ids) => {
        if (vivo) setPublicado(ids.has(bookId));
      })
      .catch(() => {
        if (vivo) setFalhou(true);
      });
    const ouvir = (e: Event) => {
      const d = (e as CustomEvent<{ bookId: string; publicado: boolean }>).detail;
      if (d?.bookId === bookId) setPublicado(d.publicado);
    };
    window.addEventListener(EVENTO_PUBLICACAO, ouvir);
    return () => {
      vivo = false;
      window.removeEventListener(EVENTO_PUBLICACAO, ouvir);
    };
  }, [bookId]);
  return { publicado, falhou };
}

/** Os publicados, só para quem vê tudo; para os outros, sempre vazio (e nenhuma chamada). */
export function usePublicados(): Set<string> {
  const admin = useVeTudo();
  const [ids, setIds] = useState<Set<string>>(new Set());
  useEffect(() => {
    if (!admin) return;
    let vivo = true;
    lerPublicados()
      .then((lidos) => {
        if (vivo) setIds(lidos);
      })
      .catch(() => {
        /* sem selo: não atrapalha a estante */
      });
    return () => {
      vivo = false;
    };
  }, [admin]);
  return ids;
}

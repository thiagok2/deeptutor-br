"use client";

/**
 * fork (EduTrilha): quais ferramentas a conta da tela tem (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor,
 * D9). Lido do servidor (`/api/edutrilha/ferramentas`, pela política atual), um lugar só para o painel do gestor, os
 * cartões e o companheiro do Co-Writer. O servidor recusa de todo jeito o que a conta não tem.
 */

import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { modoNoServidor, useModoDoGestor } from "../gestor/meuParceiro";

export interface Ferramentas {
  /** Leitura imersiva (ler um PDF, EPUB ou link com a IA ao lado). */
  leitura: boolean;
  /** Escrita com IA (o Co-Writer com a IA: ações e companheiro). */
  escrita_ia: boolean;
}

export const NENHUMA: Ferramentas = { leitura: false, escrita_ia: false };

export async function buscarFerramentas(): Promise<Ferramentas> {
  try {
    await modoNoServidor(); // o modo recém-escolhido precisa chegar antes da pergunta
    const r = await apiFetch(apiUrl("/api/edutrilha/ferramentas"), { skipAuthRedirect: true });
    if (!r.ok) return NENHUMA;
    const corpo = (await r.json()) as Partial<Ferramentas>;
    return { leitura: Boolean(corpo.leitura), escrita_ia: Boolean(corpo.escrita_ia) };
  } catch {
    return NENHUMA; // na dúvida, a tela não oferece
  }
}

/** `null` enquanto carrega; pergunta de novo quando o gestor troca de modo. */
export function useFerramentas(): Ferramentas | null {
  const modo = useModoDoGestor();
  const [ferramentas, setFerramentas] = useState<Ferramentas | null>(null);
  useEffect(() => {
    let vivo = true;
    void buscarFerramentas().then((f) => {
      if (vivo) setFerramentas(f);
    });
    return () => {
      vivo = false;
    };
  }, [modo]);
  return ferramentas;
}

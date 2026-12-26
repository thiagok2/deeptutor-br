"use client";

import { useCallback, useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

export interface CotaDaConta {
  ativa: boolean;
  livre: boolean;
  bloqueado: boolean;
  motivo?: "janela" | "semana" | "";
  renova_em?: number | null;
  janela_pct?: number;
  semana_pct?: number;
  janela_aberta?: boolean;
  janela_renova_em?: number | null;
  semana_renova_em?: number | null;
  perguntas_janela?: number | null;
  perguntas_semana?: number | null;
  aviso?: boolean;
  ultima_resposta_pct?: number | null;
  mensagem?: string;
  erro?: boolean;
  /** Spec 20261224-1643: a partir daqui a tela sugere conversa nova (sem o campo: 20 mil). */
  conversa_longa_tokens?: number;
}

const A_CADA_MS = 60_000;

/**
 * Cota da conta. Qualquer falha (rede, servidor, resposta estranha) vira ``null``:
 * o medidor some e o uso segue. Nada aqui chama o modelo.
 * `terminou` muda ao fim de cada resposta para atualizar na hora.
 */
export function useCota(ligado: boolean, terminou: unknown): CotaDaConta | null {
  const [cota, setCota] = useState<CotaDaConta | null>(null);

  const buscar = useCallback(async () => {
    try {
      const resposta = await apiFetch(apiUrl("/api/edutrilha/cota"), { skipAuthRedirect: true });
      if (!resposta.ok) return setCota(null);
      const dados = (await resposta.json()) as CotaDaConta;
      setCota(dados && typeof dados === "object" ? dados : null);
    } catch {
      setCota(null);
    }
  }, []);

  useEffect(() => {
    if (!ligado) return;
    void buscar();
    const id = window.setInterval(() => {
      if (document.visibilityState === "visible") void buscar();
    }, A_CADA_MS);
    return () => window.clearInterval(id);
  }, [ligado, buscar, terminou]);

  return ligado ? cota : null;
}

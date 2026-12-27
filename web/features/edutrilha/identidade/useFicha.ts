"use client";

import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

export interface FichaFaixa {
  componente: string;
  faixa: string;
  nome: string;
  nivel: number | null;
  quantidade: number;
}
export type TipoDoAno = "prova" | "leve" | "conteudo";

export interface FichaTurma {
  id: string;
  nome: string;
  etapa: string;
  ano: string;
  /** O ano tem prática (spec 20261227-1608, D1): decidido no servidor. */
  pratica?: boolean;
  /** Tipo do ano (spec 20261227-1700, D1): prova (5º/9º), leve (3º,4º,6º–8º), conteudo (1º/2º). Decidido no servidor. */
  tipo?: TipoDoAno | null;
  escola_id: string;
  vinculo: string;
  faixas: FichaFaixa[];
}
export interface FichaEscola {
  id: string;
  nome: string;
  funcao: string;
  rede: string;
}
export interface FichaDados {
  nome: string;
  cargo: string;
  especialidade: string;
  demonstracao: boolean;
  atual: boolean;
  escolas: FichaEscola[];
  turmas: FichaTurma[];
}
export interface RespostaFicha {
  conta: { id: string; nome: string; perfil: string | null };
  integracao: boolean;
  ficha: FichaDados | null;
}

export const ROTULO_PERFIL: Record<string, string> = {
  DOCENTE: "Docente",
  GESTOR_ESCOLAR: "Gestor escolar",
  GESTOR_REDE: "Gestor de rede",
};

/**
 * Ficha de uma conta (a própria quando `userId` falta). Qualquer falha vira `null`:
 * a tela mostra só o que já sabe (nome e perfil) e nada quebra. `undefined` = carregando.
 */
export function useFicha(userId?: string, ligado = true): RespostaFicha | null | undefined {
  const [dados, setDados] = useState<RespostaFicha | null | undefined>(undefined);
  useEffect(() => {
    if (!ligado) return;
    let vivo = true;
    const caminho = userId ? `/api/edutrilha/ficha/${encodeURIComponent(userId)}` : "/api/edutrilha/ficha";
    (async () => {
      try {
        const r = await apiFetch(apiUrl(caminho), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as RespostaFicha) : null;
        if (vivo) setDados(corpo && typeof corpo === "object" ? corpo : null);
      } catch {
        if (vivo) setDados(null);
      }
    })();
    return () => {
      vivo = false;
    };
  }, [userId, ligado]);
  return dados;
}

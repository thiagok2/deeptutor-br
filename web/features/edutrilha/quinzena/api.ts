// Sugestão da quinzena (spec 20261227-1700, D6): anos leves e de conteúdo. Sem IA.
import { apiFetch, apiUrl } from "@/lib/api";

export interface AtividadeDaQuinzena {
  nivel: "apoio" | "caminho" | "avancando" | "turma";
  nome: string;
  texto: string;
}

export interface Quinzena {
  disponivel: boolean;
  tipo?: "prova" | "leve" | "conteudo" | null;
  componente?: string;
  numero?: number;
  da_vez?: number;
  total?: number;
  titulo?: string;
  habilidade?: string;
  atividades?: AtividadeDaQuinzena[];
  questoes?: string[];
  descritores?: string[];
  tem_pratica?: boolean;
}

export interface CadernoDaQuinzena {
  caderno_id: string;
  titulo: string;
  ids: string[];
  aluno: string;
  professor: string;
}

const BASE = "/api/edutrilha/quinzena";

async function pedir<T>(caminho: string, init?: RequestInit): Promise<T> {
  const r = await apiFetch(apiUrl(caminho), {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    skipAuthRedirect: true,
  });
  if (!r.ok) {
    let detalhe = "Algo deu errado. Tente de novo.";
    try {
      const d = (await r.json()) as { detail?: unknown };
      if (typeof d.detail === "string") detalhe = d.detail;
    } catch {
      /* sem corpo */
    }
    throw new Error(detalhe);
  }
  return (await r.json()) as T;
}

export const quinzena = {
  ler: (turmaId: string, componente: string) =>
    pedir<Quinzena>(`${BASE}?turma_id=${encodeURIComponent(turmaId)}&componente=${encodeURIComponent(componente)}`),
  abriuConteudo: (turmaId: string, componente: string) =>
    pedir<{ ok: boolean }>(`${BASE}/conteudo`, {
      method: "POST",
      body: JSON.stringify({ turma_id: turmaId, componente }),
    }),
  caderno: (turmaId: string, componente: string) =>
    pedir<CadernoDaQuinzena>(`${BASE}/caderno`, {
      method: "POST",
      body: JSON.stringify({ turma_id: turmaId, componente }),
    }),
};

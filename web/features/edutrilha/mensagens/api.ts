/** fork (EduTrilha): chamadas do Fale com a equipe (specs/20270102-1410-fale-com-a-equipe). */

import { apiFetch, apiUrl } from "@/lib/api";

export const TIPOS = { ERRO: "Erro", SUGESTAO: "Sugestão", ELOGIO: "Elogio", OUTRO: "Outro" } as const;
export type Tipo = keyof typeof TIPOS;
export const SITUACOES = { NOVA: "Nova", RESPONDIDA: "Respondida", ARQUIVADA: "Arquivada" } as const;
export type Situacao = keyof typeof SITUACOES;
export const TAMANHO_MAXIMO = 2000;

export interface MinhaMensagem {
  id: number;
  tipo: Tipo;
  texto: string;
  criada_em: string;
  resposta: string | null;
  respondida_em: string | null;
  nao_lida: boolean;
}

export interface MensagemRecebida {
  id: number;
  nome: string;
  perfil: string;
  rede_nome: string;
  escola_nome: string;
  tipo: Tipo;
  texto: string;
  tela: string;
  versao: string;
  criada_em: string;
  resposta: string | null;
  respondida_em: string | null;
  situacao: Situacao;
}

const SEM_SERVIDOR = "Não foi possível agora. Tente de novo daqui a pouco.";

/** O corpo da resposta; em falha, um erro com a frase do servidor (ou uma frase padrão). */
async function pedir<T>(caminho: string, metodo = "GET", corpo?: unknown): Promise<T> {
  let r: Response;
  try {
    r = await apiFetch(apiUrl(`/api/edutrilha/mensagens${caminho}`), {
      method: metodo,
      skipAuthRedirect: true,
      ...(corpo === undefined ? {} : { headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo) }),
    });
  } catch {
    throw new Error(SEM_SERVIDOR);
  }
  if (!r.ok) {
    const detalhe = ((await r.json().catch(() => null)) as { detail?: unknown } | null)?.detail;
    throw new Error(typeof detalhe === "string" && r.status !== 404 ? detalhe : SEM_SERVIDOR);
  }
  return (r.status === 204 ? undefined : await r.json()) as T;
}

export const mensagens = {
  enviar: (m: { tipo: Tipo; texto: string; tela: string; versao: string }) => pedir<{ id: number }>("", "POST", m),
  minhas: () => pedir<{ mensagens: MinhaMensagem[]; lido_em: string; pode_enviar: boolean }>("/minhas"),
  marcarLidas: (ate: string) => pedir<void>("/minhas/lidas", "POST", { ate }),
  aviso: () => pedir<{ numero: number }>("/aviso"),
  listar: (situacao: Situacao | "", tipo: Tipo | "", antesDe?: number) => {
    const q = new URLSearchParams();
    if (situacao) q.set("situacao", situacao);
    if (tipo) q.set("tipo", tipo);
    if (antesDe) q.set("antes_de", String(antesDe));
    return pedir<{ mensagens: MensagemRecebida[]; ha_mais: boolean }>(q.size ? `?${q}` : "");
  },
  responder: (id: number, texto: string) => pedir<MensagemRecebida>(`/${id}/resposta`, "PUT", { texto }),
  arquivar: (id: number, arquivada: boolean) => pedir<MensagemRecebida>(`/${id}/arquivo`, "PUT", { arquivada }),
};

/** "02/01/2027 às 14:30" */
export function quando(iso: string | null): string {
  if (!iso) return "";
  return new Intl.DateTimeFormat("pt-BR", {
    timeZone: "America/Maceio",
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  })
    .format(new Date(iso))
    .replace(",", " às");
}

/** Avisa o botão flutuante que o número pode ter mudado. */
const EVENTO = "edutrilha:mensagens";
export const avisarMudanca = () => window.dispatchEvent(new Event(EVENTO));
export function aoMudar(f: () => void): () => void {
  window.addEventListener(EVENTO, f);
  return () => window.removeEventListener(EVENTO, f);
}

"use client";

/**
 * fork (EduTrilha): o administrador vê o Tutor como uma pessoa (specs/20261223-1021-ver-como-pessoa).
 *
 * A escolha mora no servidor; aqui só se pede e se carrega a página inteira de novo. É de propósito: perfil, Ficha,
 * turmas e parceiro vêm todos do servidor, e assim nenhuma tela fica com dado da pessoa anterior.
 * Ao começar a ver alguém, vai para a tela inicial (é onde a tela da pessoa aparece); ao voltar, fica onde está.
 * Quem está sendo visto vem no status de login (`ver_como`). Desde a spec 20261226-1810 (D9), o administrador também
 * pode usar o papel de gestor de uma rede, sem pessoa: `ver_como.rede` no status.
 */

import { apiFetch, apiUrl } from "@/lib/api";

import { TELA_DO_PAINEL_DO_GESTOR } from "./painel/inicio";

export type GrupoParaSortear = "professor" | "gestor";

/** Os sorteios do "ver como", no menu do usuário e no Painel. */
export const SORTEIOS: { grupo: GrupoParaSortear; rotulo: string }[] = [
  { grupo: "professor", rotulo: "Ver como professor sorteado" },
  { grupo: "gestor", rotulo: "Ver como gestor sorteado" },
];

/** Uma rede com turma, para o administrador usar como gestor dela. */
export interface RedeComTurma {
  rede_id: string;
  nome: string;
  uf: string;
  municipio: string;
  esfera: string;
  escolas: number;
  turmas: number;
}

/** O que o status traz em `ver_como`: a pessoa vista, ou a rede (com `conta_id` nulo). */
export type VistoNaTela = { conta_id: string | null; nome: string; perfil: string; rede?: RedeComTurma | null };

/** A tela separada onde o administrador escolhe a rede. */
export const TELA_DA_REDE = "/como-gestor";

async function pedir(
  metodo: "POST" | "DELETE",
  caminho: string,
  corpo?: unknown,
  destino?: string,
): Promise<string | null> {
  try {
    const resposta = await apiFetch(apiUrl(`/api/edutrilha/ver-como${caminho}`), {
      method: metodo,
      headers: corpo ? { "Content-Type": "application/json" } : undefined,
      body: corpo ? JSON.stringify(corpo) : undefined,
    });
    if (resposta.ok) {
      if (destino) window.location.assign(destino);
      else window.location.reload();
      return null;
    }
    const { detail } = (await resposta.json().catch(() => ({}))) as { detail?: string };
    return detail || "Não deu para trocar a tela agora.";
  } catch {
    return "Não deu para trocar a tela agora.";
  }
}

const TELA_INICIAL = "/";

/** Ver como a conta escolhida na lista. Devolve a mensagem de erro, ou `null` (vai para a tela inicial). */
export const verComo = (contaId: string) => pedir("POST", "", { conta_id: contaId }, TELA_INICIAL);
/** Sorteia um professor com turmas ou um gestor. */
export const sortearVerComo = (grupo: GrupoParaSortear) => pedir("POST", "/sortear", { grupo }, TELA_INICIAL);
/** Volta à tela do administrador: o Painel (specs/20261226-2200-painel-do-administrador). */
export const encerrarVerComo = () => pedir("DELETE", "", undefined, "/painel");
/** Usa o papel de gestor da rede escolhida (encerra o "ver como pessoa", se houver). */
// Spec 20261226-2350 (R2.2): o administrador "como gestor da rede" começa no Painel do gestor daquela rede.
export const usarComoGestorDaRede = (redeId: string) =>
  pedir("POST", "/rede", { rede_id: redeId }, TELA_DO_PAINEL_DO_GESTOR);

/** As redes com turma; `null` se o servidor não respondeu. */
export async function lerRedes(): Promise<{ redes: RedeComTurma[]; disponivel: boolean } | null> {
  try {
    const resposta = await apiFetch(apiUrl("/api/edutrilha/ver-como/redes"));
    return resposta.ok ? ((await resposta.json()) as { redes: RedeComTurma[]; disponivel: boolean }) : null;
  } catch {
    return null;
  }
}

"use client";

/**
 * fork (EduTrilha): o administrador vê o Tutor como uma pessoa (specs/20261223-1021-ver-como-pessoa).
 *
 * A escolha mora no servidor; aqui só se pede e se carrega a página inteira de novo. É de propósito: perfil, Ficha,
 * turmas e parceiro vêm todos do servidor, e assim nenhuma tela fica com dado da pessoa anterior.
 * Ao começar a ver alguém, vai para a tela inicial (é onde a tela da pessoa aparece); ao voltar, fica onde está.
 * Quem está sendo visto vem no status de login (`ver_como`).
 */

import { apiFetch, apiUrl } from "@/lib/api";

export type GrupoParaSortear = "professor" | "gestor";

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
/** Volta à tela do administrador. */
export const encerrarVerComo = () => pedir("DELETE", "");

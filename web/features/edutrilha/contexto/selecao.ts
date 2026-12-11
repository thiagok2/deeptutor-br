"use client";

import { useSyncExternalStore } from "react";

/**
 * A seleção do professor: no máximo uma turma e, dentro dela, uma estação (spec contexto da conversa,
 * R4). Fica em memória e em `sessionStorage` (sobrevive a recarregar a página). Só identificadores.
 */
export interface SelecaoDeContexto {
  turmaId?: string;
  componente?: string;
  faixa?: string;
}

const CHAVE = "edutrilha:contexto-selecao";
const VAZIA: SelecaoDeContexto = Object.freeze({});

function ler(): SelecaoDeContexto {
  try {
    const bruto = JSON.parse(window.sessionStorage.getItem(CHAVE) ?? "null");
    if (bruto && typeof bruto.turmaId === "string") {
      const base: SelecaoDeContexto = { turmaId: bruto.turmaId };
      if (typeof bruto.componente === "string" && typeof bruto.faixa === "string") {
        base.componente = bruto.componente;
        base.faixa = bruto.faixa;
      }
      return base;
    }
  } catch {
    /* sem armazenamento ou dado ruim: começa sem seleção */
  }
  return VAZIA;
}

let atual: SelecaoDeContexto | null = null;
const ouvintes = new Set<() => void>();

export function lerSelecao(): SelecaoDeContexto {
  if (atual === null) atual = typeof window === "undefined" ? VAZIA : ler();
  return atual;
}

function definir(proxima: SelecaoDeContexto): void {
  atual = Object.keys(proxima).length ? proxima : VAZIA;
  try {
    if (atual === VAZIA) window.sessionStorage.removeItem(CHAVE);
    else window.sessionStorage.setItem(CHAVE, JSON.stringify(atual));
  } catch {
    /* sem armazenamento: vale só nesta tela */
  }
  ouvintes.forEach((f) => f());
}

/** Escolher a turma (de novo a mesma desmarca). Trocar de turma remove a estação (R4.3). */
export function alternarTurma(turmaId: string): void {
  definir(lerSelecao().turmaId === turmaId ? {} : { turmaId });
}

/** Escolher a estação da turma já selecionada (de novo a mesma desmarca só a estação). */
export function alternarEstacao(componente: string, faixa: string): void {
  const s = lerSelecao();
  if (!s.turmaId) return;
  const igual = s.componente === componente && s.faixa === faixa;
  definir(igual ? { turmaId: s.turmaId } : { turmaId: s.turmaId, componente, faixa });
}

export function limparSelecao(): void {
  definir({});
}

function assinar(f: () => void): () => void {
  ouvintes.add(f);
  return () => ouvintes.delete(f);
}

export function useSelecao(): SelecaoDeContexto {
  return useSyncExternalStore(assinar, lerSelecao, () => VAZIA);
}

/** O que vai em `config.edutrilha_contexto` no turno; `undefined` sem seleção. Só ids (design §4). */
export function contextoParaEnvio():
  | { turma_id: string; componente?: string; faixa?: string }
  | undefined {
  const s = lerSelecao();
  if (!s.turmaId) return undefined;
  return s.componente && s.faixa
    ? { turma_id: s.turmaId, componente: s.componente, faixa: s.faixa }
    : { turma_id: s.turmaId };
}

/** Só para testes. */
export function __reiniciarSelecao(): void {
  atual = null;
  ouvintes.clear();
  try {
    window.sessionStorage.removeItem(CHAVE);
  } catch {
    /* nada */
  }
}

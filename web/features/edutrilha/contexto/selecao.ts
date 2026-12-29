"use client";

import { useSyncExternalStore } from "react";

/**
 * A seleção do professor: no máximo uma turma e, dentro dela, uma estação (spec contexto da conversa,
 * R4). Fica em memória e em `sessionStorage` (sobrevive a recarregar a página). Só identificadores.
 */
export interface SelecaoDeContexto {
  /** Só para o gestor com turmas de mais de uma escola (spec 20261226-1810): o primeiro passo. Não vai ao turno. */
  escolaId?: string;
  turmaId?: string;
  componente?: string;
  faixa?: string;
}

const CHAVE = "edutrilha:contexto-selecao";
const VAZIA: SelecaoDeContexto = Object.freeze({});

function ler(): SelecaoDeContexto {
  try {
    const bruto = JSON.parse(window.sessionStorage.getItem(CHAVE) ?? "null");
    const escola: SelecaoDeContexto = bruto && typeof bruto.escolaId === "string" ? { escolaId: bruto.escolaId } : {};
    if (bruto && typeof bruto.turmaId !== "string" && escola.escolaId) return escola;
    if (bruto && typeof bruto.turmaId === "string") {
      const base: SelecaoDeContexto = { ...escola, turmaId: bruto.turmaId };
      if (typeof bruto.componente === "string" && typeof bruto.faixa === "string") {
        base.componente = bruto.componente;
        base.faixa = bruto.faixa;
      } else if (typeof bruto.componente === "string") {
        base.componente = bruto.componente; // turma sem estação (spec 20261227-1700, D3)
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

function comEscola(s: SelecaoDeContexto): SelecaoDeContexto {
  return s.escolaId ? { escolaId: s.escolaId } : {};
}

/** Escolher a escola (de novo a mesma desmarca). Trocar de escola limpa turma e estação. */
export function alternarEscola(escolaId: string): void {
  definir(lerSelecao().escolaId === escolaId ? {} : { escolaId });
}

/** Escolher a turma (de novo a mesma desmarca). Trocar de turma remove a estação (R4.3). A escola fica. */
export function alternarTurma(turmaId: string): void {
  const s = lerSelecao();
  definir(s.turmaId === turmaId ? comEscola(s) : { ...comEscola(s), turmaId });
}

/** Escolher a estação da turma já selecionada (de novo a mesma desmarca só a estação). */
export function alternarEstacao(componente: string, faixa: string): void {
  const s = lerSelecao();
  if (!s.turmaId) return;
  const igual = s.componente === componente && s.faixa === faixa;
  const base = { ...comEscola(s), turmaId: s.turmaId };
  definir(igual ? base : { ...base, componente, faixa });
}

/** Turma sem estação: escolher só o componente (de novo o mesmo desmarca). Spec 20261227-1700, D3. */
export function alternarComponente(componente: string): void {
  const s = lerSelecao();
  if (!s.turmaId) return;
  const base = { ...comEscola(s), turmaId: s.turmaId };
  definir(s.componente === componente && !s.faixa ? base : { ...base, componente });
}

export function limparSelecao(): void {
  definir({});
}

/**
 * Grava de uma vez a turma e o componente (o especialista do ano), sem alternar: o atalho do Painel do professor
 * (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D5). A escola só vai para o gestor (o passo dele).
 */
export function escolherTurmaEComponente(turmaId: string, componente: string, escolaId?: string): void {
  definir({ ...(escolaId ? { escolaId } : {}), turmaId, componente });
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
  if (s.componente && s.faixa) return { turma_id: s.turmaId, componente: s.componente, faixa: s.faixa };
  return s.componente ? { turma_id: s.turmaId, componente: s.componente } : { turma_id: s.turmaId };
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

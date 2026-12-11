"use client";

import { useEffect, useSyncExternalStore } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

/**
 * O modelo só vê o identificador do aluno (`ALUNO_7F3A9C21B4`, o mesmo em qualquer turma ou estação).
 * Aqui, só na tela, o nome aparece junto do código (spec contexto da conversa, R8.10). O servidor só devolve o
 * nome de aluno das turmas do próprio professor; o que ele não conhecer continua como código.
 */
const PADRAO = /ALUNO_[0-9A-F]{10}/g;
const POR_PEDIDO = 40;

const nomes = new Map<string, string | null>(); // null = o servidor não conhece (fica o código)
const emAndamento = new Set<string>();
const ouvintes = new Set<() => void>();
let versao = 0;

function avisar() {
  versao += 1;
  ouvintes.forEach((f) => f());
}

const assinar = (f: () => void) => {
  ouvintes.add(f);
  return () => ouvintes.delete(f);
};

export function acharCodigos(texto: string): string[] {
  return texto.includes("ALUNO_") ? [...new Set(texto.match(PADRAO) ?? [])] : [];
}

/**
 * Mostra o nome com o código ao lado ("Beatriz Lima (ALUNO_7F3A9C21B4)"): a professora pode usar o código
 * ao perguntar e o modelo sabe de quem se fala. Código desconhecido fica como está.
 */
export function trocarCodigos(texto: string): string {
  if (!texto.includes("ALUNO_")) return texto;
  return texto.replace(PADRAO, (c) => {
    const nome = nomes.get(c);
    return nome ? `${nome} (${c})` : c;
  });
}

async function buscar(codigos: string[]): Promise<void> {
  codigos.forEach((c) => emAndamento.add(c));
  try {
    const r = await apiFetch(apiUrl(`/api/edutrilha/contexto/nomes?codigos=${codigos.join(",")}`), { skipAuthRedirect: true });
    const corpo = r.ok ? ((await r.json()) as { nomes?: Record<string, string> }) : null;
    for (const c of codigos) nomes.set(c, corpo?.nomes?.[c] ?? null);
  } catch {
    for (const c of codigos) nomes.set(c, null);
  } finally {
    codigos.forEach((c) => emAndamento.delete(c));
    avisar();
  }
}

/** O texto com os códigos de aluno trocados pelos nomes; texto sem código passa direto, sem rede. */
export function useNomesDosAlunos(texto: string): string {
  useSyncExternalStore(assinar, () => versao, () => 0);
  const codigos = acharCodigos(texto);
  const chave = codigos.join(",");
  useEffect(() => {
    const faltam = chave ? chave.split(",").filter((c) => !nomes.has(c) && !emAndamento.has(c)) : [];
    for (let i = 0; i < faltam.length; i += POR_PEDIDO) void buscar(faltam.slice(i, i + POR_PEDIDO));
  }, [chave]);
  return codigos.length ? trocarCodigos(texto) : texto;
}

/** Só para testes. */
export function __reiniciarNomes(): void {
  nomes.clear();
  emAndamento.clear();
}

"use client";

/**
 * fork (EduTrilha): a home de acordo com o perfil (specs/20261223-0859-acesso-por-perfil).
 *
 * - `useMeuParceiro`: quem é o parceiro do gestor (nome, rede, página no Observatório), lido uma vez por sessão.
 * - `useModoDoGestor`: o gestor que também dá aula escolhe "Como gestor" ou "Como professor". O servidor confere
 *   se ele dá aula de fato; daqui só sai o pedido (`edutrilha_modo` no turno).
 */

import { useEffect, useState, useSyncExternalStore } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

export const PERFIS_GESTOR = new Set(["GESTOR_ESCOLAR", "GESTOR_REDE"]);

export interface ParceiroDoGestor {
  id: string;
  nome: string;
  rede: string;
  observatorio_url: string;
}

export interface MeuParceiro {
  perfil: string | null;
  parceiro: ParceiroDoGestor | null;
  /** A rede do gestor não tem parceiro próprio: quem atende é o padrão (Alagoas). */
  padrao: boolean;
  /** Gestor com turmas: pode usar o modo professor. */
  da_aula: boolean;
}

let pedido: Promise<MeuParceiro | null> | null = null;

function buscar(): Promise<MeuParceiro | null> {
  pedido ??= apiFetch(apiUrl("/api/edutrilha/meu-parceiro"))
    .then((r) => (r.ok ? (r.json() as Promise<MeuParceiro>) : null))
    .catch(() => null)
    .then((dados) => {
      if (dados === null) pedido = null; // falhou: tenta de novo na próxima abertura
      return dados;
    });
  return pedido;
}

/** `undefined` enquanto carrega; `null` sem resposta (a home fica como a do professor). */
export function useMeuParceiro(): MeuParceiro | null | undefined {
  const [dados, setDados] = useState<MeuParceiro | null | undefined>(undefined);
  useEffect(() => {
    let vivo = true;
    void buscar().then((d) => {
      if (vivo) setDados(d);
    });
    return () => {
      vivo = false;
    };
  }, []);
  return dados;
}

export function eGestor(dados: MeuParceiro | null | undefined): boolean {
  return Boolean(dados?.perfil && PERFIS_GESTOR.has(dados.perfil));
}

// --- modo do gestor que dá aula -------------------------------------------------

export type ModoDoGestor = "gestor" | "professor";
const CHAVE = "edutrilha:modo-do-gestor";
const ouvintes = new Set<() => void>();

function lerModo(): ModoDoGestor {
  try {
    return window.localStorage.getItem(CHAVE) === "professor" ? "professor" : "gestor";
  } catch {
    return "gestor";
  }
}

export function definirModoDoGestor(modo: ModoDoGestor): void {
  try {
    if (modo === "professor") window.localStorage.setItem(CHAVE, "professor");
    else window.localStorage.removeItem(CHAVE);
  } catch {
    /* sem armazenamento: vale só nesta tela */
  }
  ouvintes.forEach((f) => f());
}

function assinar(f: () => void): () => void {
  ouvintes.add(f);
  return () => ouvintes.delete(f);
}

export function useModoDoGestor(): ModoDoGestor {
  return useSyncExternalStore(assinar, lerModo, () => "gestor");
}

/** O que vai em `config.edutrilha_modo` no turno: só o pedido do modo professor; o servidor decide. */
export function modoParaEnvio(): "professor" | undefined {
  return lerModo() === "professor" ? "professor" : undefined;
}

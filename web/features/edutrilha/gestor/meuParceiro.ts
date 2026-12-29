"use client";

/**
 * fork (EduTrilha): a home de acordo com o perfil (specs/20261223-0859-acesso-por-perfil).
 *
 * - `useMeuParceiro`: quem é o parceiro do gestor (nome, rede, página no Observatório), lido uma vez por sessão.
 * - `useModoDoGestor`: o gestor que também dá aula escolhe "Como gestor" ou "Como professor". O servidor confere
 *   se ele dá aula de fato; daqui só sai o pedido (`edutrilha_modo` no turno).
 * - Desde a spec 20261229-0144 (D1), o modo do gestor também é gravado no servidor (`POST /api/edutrilha/modo`), que
 *   limita o gestor no modo professor nas rotas que não são turno (Leitura imersiva, Escrita com IA). A tela envia o modo
 *   a cada troca e uma vez ao abrir (alinha quem já tinha modo guardado no navegador).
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

/** O papel da tela, como o servidor o decide (`edutrilha/papel.py`, spec 20261226-1810 D8). */
export interface PapelDaTela {
  tipo: "docente" | "gestor_escolar" | "gestor_rede";
  /** O administrador usando o papel de gestor de uma rede (sem pessoa). */
  como_rede: boolean;
  rede_id: string | null;
  pode_modo_professor: boolean;
  /** A rede tem parceiro de normas (o link "Normas e regras da rede"). */
  normas: boolean;
}

export interface MeuParceiro {
  perfil: string | null;
  parceiro: ParceiroDoGestor | null;
  /** A rede do gestor não tem parceiro próprio: quem atende é o padrão (Alagoas). */
  padrao: boolean;
  /** Gestor com turmas: pode usar o modo professor. */
  da_aula: boolean;
  /** Gestor que alcança turmas da escola ou da rede (spec 20261226-1810); mesmo valor de `da_aula`. */
  alcanca_turmas?: boolean;
  /** A conta da tela (ou "rede:<id>" no "como gestor da rede"): o modo é guardado por ela. */
  conta?: string | null;
  /** `null` para administrador e conta sem vínculo. Servidor antigo: ausente (a tela usa o perfil do status). */
  papel?: PapelDaTela | null;
}

let pedido: Promise<MeuParceiro | null> | null = null;
/** A conta da tela é de gestor (ou o admin como gestor): só ela grava o modo no servidor (o docente receberia 403). */
let servidorGuardaModo = false;
let envio: Promise<void> = Promise.resolve();

function buscar(): Promise<MeuParceiro | null> {
  pedido ??= apiFetch(apiUrl("/api/edutrilha/meu-parceiro"))
    .then((r) => (r.ok ? (r.json() as Promise<MeuParceiro>) : null))
    .catch(() => null)
    .then((dados) => {
      if (dados === null) pedido = null; // falhou: tenta de novo na próxima abertura
      else {
        definirContaDoModo(dados.conta ?? null);
        if (eGestor(dados) || dados.papel?.como_rede) {
          servidorGuardaModo = true;
          void enviarModo(lerModo()); // uma vez ao abrir
        }
      }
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

/**
 * O modo pedido na tela inicial: "gestor" é o início (nada pedido; para o docente, a tela de sempre); "professor" é o
 * gestor com turmas; "normas" é a conversa com o parceiro de normas da rede (spec 20261226-1810, R12). O servidor confere.
 */
export type ModoDoGestor = "gestor" | "professor" | "normas";
const MODOS_GUARDADOS = new Set<ModoDoGestor>(["professor", "normas"]);
const CHAVE = "edutrilha:modo-do-gestor";
const ouvintes = new Set<() => void>();
/** A conta da tela (de `/meu-parceiro`). Sem ela o modo é "gestor": o pedido nunca passa de uma conta para outra. */
let contaDoModo: string | null = null;

function chave(): string | null {
  return contaDoModo ? `${CHAVE}:${contaDoModo}` : null;
}

export function definirContaDoModo(conta: string | null): void {
  if (conta === contaDoModo) return;
  contaDoModo = conta;
  try {
    window.localStorage.removeItem(CHAVE); // chave antiga, sem conta (spec 20261226-1810, R10)
  } catch {
    /* nada */
  }
  ouvintes.forEach((f) => f());
}

function lerModo(): ModoDoGestor {
  const k = chave();
  if (!k) return "gestor";
  try {
    const guardado = window.localStorage.getItem(k) as ModoDoGestor | null;
    return guardado && MODOS_GUARDADOS.has(guardado) ? guardado : "gestor";
  } catch {
    return "gestor";
  }
}

export function definirModoDoGestor(modo: ModoDoGestor): void {
  const k = chave();
  try {
    if (k && MODOS_GUARDADOS.has(modo)) window.localStorage.setItem(k, modo);
    else if (k) window.localStorage.removeItem(k);
  } catch {
    /* sem armazenamento: vale só nesta tela */
  }
  void enviarModo(modo);
  ouvintes.forEach((f) => f());
}

/** Grava o modo no servidor (só conta de gestor); os envios vão em fila, na ordem em que o gestor trocou. */
function enviarModo(modo: ModoDoGestor): Promise<void> {
  if (!servidorGuardaModo) return envio;
  envio = envio
    .then(() =>
      apiFetch(apiUrl("/api/edutrilha/modo"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ modo }),
      }),
    )
    .then(() => undefined)
    .catch(() => undefined); // sem servidor, a tela segue; o servidor continua decidindo pelo que tem
  return envio;
}

/** Resolve quando o último modo escolhido já chegou ao servidor (antes de perguntar as ferramentas). */
export function modoNoServidor(): Promise<void> {
  return envio;
}

function assinar(f: () => void): () => void {
  ouvintes.add(f);
  return () => ouvintes.delete(f);
}

export function useModoDoGestor(): ModoDoGestor {
  return useSyncExternalStore(assinar, lerModo, () => "gestor");
}

/** O que vai em `config.edutrilha_modo` no turno: só o pedido ("professor" ou "normas"); o servidor decide. */
export function modoParaEnvio(): "professor" | "normas" | undefined {
  const modo = lerModo();
  return modo === "gestor" ? undefined : modo;
}

/** Só para testes. */
export function __reiniciarMeuParceiro(): void {
  pedido = null;
  contaDoModo = null;
  servidorGuardaModo = false;
  envio = Promise.resolve();
  ouvintes.clear();
}

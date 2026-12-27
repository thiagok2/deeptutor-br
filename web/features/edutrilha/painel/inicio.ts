"use client";

/**
 * fork (EduTrilha): onde começa cada conta (specs/20261226-2200-painel-do-administrador, D1).
 *
 * O administrador começa no Painel: depois do login e ao clicar em "Início". O gestor (da rede ou da escola) e o
 * administrador "como gestor da rede" começam no Painel do gestor (specs/20261226-2350-painel-do-gestor, D2).
 * Os outros, e o administrador vendo uma pessoa, começam no chat, como no upstream. "Nova conversa" não passa por aqui.
 */

import { useEffect, useState } from "react";

import { fetchAuthStatus, type AuthStatus } from "@/lib/auth";

export const TELA_DO_PAINEL = "/painel";
export const TELA_DO_CHAT = "/chat";
export const TELA_DO_PAINEL_DO_GESTOR = "/painel-do-gestor";

const PERFIS_DE_GESTOR = new Set(["GESTOR_ESCOLAR", "GESTOR_REDE"]);

/** Gestor na tela: a conta é de gestor, ou o administrador está "como gestor da rede" (sem pessoa). */
export function eGestorNoStatus(status: AuthStatus | null | undefined): boolean {
  if (!status) return false;
  if (status.is_admin) return Boolean(status.ver_como && !status.ver_como.conta_id && status.ver_como.perfil === "GESTOR_REDE");
  return PERFIS_DE_GESTOR.has(String(status.perfil ?? ""));
}

/** O início da conta: o Painel do administrador na própria tela, o do gestor para o gestor; o chat para os outros. */
export function inicioDaConta(status: AuthStatus | null | undefined): string {
  if (status?.is_admin && !status.ver_como) return TELA_DO_PAINEL;
  if (eGestorNoStatus(status)) return TELA_DO_PAINEL_DO_GESTOR;
  return TELA_DO_CHAT;
}

/**
 * O destino depois do login: o `next` pedido vale; o padrão (`/`) vira o início da conta.
 * Usado pela página de login (linha do fork listada em specs/docs/como-estender-o-fork.md).
 */
export function destinoDoLogin(pedido: string, status: AuthStatus | null | undefined): string {
  return pedido === "/" ? inicioDaConta(status) : pedido;
}

/** O início da conta na tela; o chat enquanto o status não chega (o comportamento do upstream). */
export function useInicio(): string {
  const [inicio, setInicio] = useState(TELA_DO_CHAT);
  useEffect(() => {
    let vivo = true;
    fetchAuthStatus()
      .then((status) => {
        if (vivo) setInicio(inicioDaConta(status));
      })
      .catch(() => undefined);
    return () => {
      vivo = false;
    };
  }, []);
  return inicio;
}

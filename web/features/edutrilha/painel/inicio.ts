"use client";

/**
 * fork (EduTrilha): onde começa cada conta (specs/20261226-2200-painel-do-administrador, D1).
 *
 * O administrador começa no Painel: depois do login e ao clicar em "Início". Os outros, e o administrador
 * "vendo como" (uma pessoa ou uma rede), começam no chat, como no upstream. "Nova conversa" não passa por aqui.
 */

import { useEffect, useState } from "react";

import { fetchAuthStatus, type AuthStatus } from "@/lib/auth";

export const TELA_DO_PAINEL = "/painel";
export const TELA_DO_CHAT = "/chat";

/** O início da conta: o Painel para o administrador na própria tela; o chat para os outros. */
export function inicioDaConta(status: AuthStatus | null | undefined): string {
  return status?.is_admin && !status.ver_como ? TELA_DO_PAINEL : TELA_DO_CHAT;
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

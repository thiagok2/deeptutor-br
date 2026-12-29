"use client";

/**
 * fork (EduTrilha): onde começa cada conta (specs/20261226-2200-painel-do-administrador, D1).
 *
 * O administrador começa no Painel: depois do login e ao clicar em "Início". O gestor (da rede ou da escola) e o
 * administrador "como gestor da rede" começam no Painel do gestor (specs/20261226-2350-painel-do-gestor, D2).
 * Os outros, e o administrador vendo uma pessoa, começam no chat, como no upstream. "Nova conversa" não passa por aqui.
 *
 * Desde a spec 20261229-0144 (D6), o painel é o início de todo perfil: o docente (e o administrador vendo um docente) e
 * o gestor no modo professor começam no Painel do professor. O aluno e a conta sem perfil seguem no chat.
 */

import { useEffect, useState } from "react";

import { fetchAuthStatus, type AuthStatus } from "@/lib/auth";

import { useMeuParceiro, useModoDoGestor, type ModoDoGestor } from "../gestor/meuParceiro";

export const TELA_DO_PAINEL = "/painel";
export const TELA_DO_CHAT = "/chat";
export const TELA_DO_PAINEL_DO_GESTOR = "/painel-do-gestor";
export const TELA_DO_PAINEL_DO_PROFESSOR = "/painel-do-professor";

const PERFIS_DE_GESTOR = new Set(["GESTOR_ESCOLAR", "GESTOR_REDE"]);

/** Gestor na tela: a conta é de gestor, ou o administrador está "como gestor da rede" (sem pessoa). */
export function eGestorNoStatus(status: AuthStatus | null | undefined): boolean {
  if (!status) return false;
  if (status.is_admin) return Boolean(status.ver_como && !status.ver_como.conta_id && status.ver_como.perfil === "GESTOR_REDE");
  return PERFIS_DE_GESTOR.has(String(status.perfil ?? ""));
}

/** Docente na tela: a conta é de docente, ou o administrador está vendo um docente. */
export function eDocenteNoStatus(status: AuthStatus | null | undefined): boolean {
  if (!status) return false;
  if (status.is_admin) return Boolean(status.ver_como?.conta_id && status.ver_como.perfil === "DOCENTE");
  return status.perfil === "DOCENTE";
}

/**
 * O início da conta (D6): o Painel do administrador na própria tela; o do gestor para o gestor no modo gestor; o do
 * professor para o docente e para o gestor no modo professor; o chat para os outros (aluno, conta sem perfil).
 */
export function inicioDaConta(status: AuthStatus | null | undefined, modo: ModoDoGestor = "gestor"): string {
  if (status?.is_admin && !status.ver_como) return TELA_DO_PAINEL;
  if (eGestorNoStatus(status)) return modo === "professor" ? TELA_DO_PAINEL_DO_PROFESSOR : TELA_DO_PAINEL_DO_GESTOR;
  if (eDocenteNoStatus(status)) return TELA_DO_PAINEL_DO_PROFESSOR;
  return TELA_DO_CHAT;
}

/**
 * O destino depois do login: o `next` pedido vale; o padrão (`/`) vira o início da conta.
 * Usado pela página de login (linha do fork listada em specs/docs/como-estender-o-fork.md).
 */
export function destinoDoLogin(pedido: string, status: AuthStatus | null | undefined): string {
  return pedido === "/" ? inicioDaConta(status) : pedido;
}

/**
 * O início da conta na tela; o chat enquanto o status não chega (o comportamento do upstream). Segue o modo do gestor:
 * trocar de modo muda o início. `useMeuParceiro` (um pedido por sessão) é o que diz de qual conta é o modo guardado.
 */
export function useInicio(): string {
  return useInicioDecidido() ?? TELA_DO_CHAT;
}

/** O início da conta, ou `null` enquanto o status não chega (para quem precisa saber se já é o de verdade). */
export function useInicioDecidido(): string | null {
  const [status, setStatus] = useState<AuthStatus | null>(null);
  useMeuParceiro();
  const modo = useModoDoGestor();
  useEffect(() => {
    let vivo = true;
    fetchAuthStatus()
      .then((s) => {
        if (vivo) setStatus(s);
      })
      .catch(() => undefined);
    return () => {
      vivo = false;
    };
  }, []);
  return status ? inicioDaConta(status, modo) : null;
}

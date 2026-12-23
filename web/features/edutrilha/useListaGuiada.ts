"use client";

import { useEffect, useState } from "react";

import { fetchAuthStatus } from "@/lib/auth";

import { listaDoAcesso, type ListaDeLiberacao } from "./home-guiada";

/**
 * A lista de liberação desta pessoa, ``null`` quando ela vê tudo, e
 * ``undefined`` enquanto o status não chegou.
 * Na espera a tela aparece completa (o servidor já recusa o que gasta, e o
 * status costuma estar em cache desde o login), mas o que CUSTA, como pedir
 * ideias ao modelo, deve esperar o ``undefined`` passar.
 *
 * O administrador que vê como alguém (``ver_como`` no status) recebe a lista do perfil dessa pessoa; o perfil já
 * vem do servidor como o dela (specs/20261223-1021-ver-como-pessoa).
 */
export function useListaGuiada(): ListaDeLiberacao | null | undefined {
  const [acesso, setAcesso] = useState<{ isAdmin: boolean; perfil?: string | null; previa: boolean } | null>(null);

  useEffect(() => {
    let vivo = true;
    void fetchAuthStatus().then((status) => {
      if (vivo && status) {
        setAcesso({ isAdmin: Boolean(status.is_admin), perfil: status.perfil, previa: Boolean(status.ver_como) });
      }
    });
    return () => {
      vivo = false;
    };
  }, []);

  return acesso ? listaDoAcesso(acesso) : undefined;
}

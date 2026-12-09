"use client";

import { useEffect, useState } from "react";

import { fetchAuthStatus } from "@/lib/auth";

import { listaDoAcesso, type ListaDeLiberacao } from "./home-guiada";

/** Prévia do Administrador: ver a Home como o professor vê. Desligada por padrão. */
export const PREVIA_KEY = "edutrilha:previa-professor";
export const PREVIA_EVENTO = "edutrilha:previa";

export function lerPrevia(): boolean {
  try {
    return window.localStorage.getItem(PREVIA_KEY) === "1";
  } catch {
    return false;
  }
}

export function definirPrevia(ligada: boolean): void {
  try {
    if (ligada) window.localStorage.setItem(PREVIA_KEY, "1");
    else window.localStorage.removeItem(PREVIA_KEY);
  } catch {
    /* sem armazenamento: a prévia só vale nesta tela */
  }
  window.dispatchEvent(new Event(PREVIA_EVENTO));
}

/**
 * A lista de liberação desta pessoa, ``null`` quando ela vê tudo, e
 * ``undefined`` enquanto o status não chegou.
 * Na espera a tela aparece completa (o servidor já recusa o que gasta, e o
 * status costuma estar em cache desde o login), mas o que CUSTA, como pedir
 * ideias ao modelo, deve esperar o ``undefined`` passar.
 */
export function useListaGuiada(): ListaDeLiberacao | null | undefined {
  const [acesso, setAcesso] = useState<{ isAdmin: boolean; perfil?: string | null } | null>(null);
  const [previa, setPrevia] = useState(false);

  useEffect(() => {
    let vivo = true;
    void fetchAuthStatus().then((status) => {
      if (vivo && status) setAcesso({ isAdmin: Boolean(status.is_admin), perfil: status.perfil });
    });
    const sincronizar = () => setPrevia(lerPrevia());
    sincronizar();
    window.addEventListener(PREVIA_EVENTO, sincronizar);
    window.addEventListener("storage", sincronizar);
    return () => {
      vivo = false;
      window.removeEventListener(PREVIA_EVENTO, sincronizar);
      window.removeEventListener("storage", sincronizar);
    };
  }, []);

  return acesso ? listaDoAcesso({ ...acesso, previa }) : undefined;
}

"use client";

import { useRouter } from "next/navigation";
import { useEffect, type ReactNode } from "react";

import { useListaGuiada } from "./useListaGuiada";

/**
 * Fork (EduTrilha): mostra os filhos só a quem vê tudo (administrador, sem prévia).
 * Enquanto o status não chega, esconde: é melhor o botão aparecer um instante
 * depois para o administrador do que piscar para o professor.
 */
export function SoAdmin({ children }: { children: ReactNode }) {
  return useListaGuiada() === null ? <>{children}</> : null;
}

/** Fork (EduTrilha): quem não vê tudo cai na Home se abrir a rota pelo endereço. */
export function ProtegeRotaDeAdmin({ children }: { children: ReactNode }) {
  const lista = useListaGuiada();
  const router = useRouter();
  useEffect(() => {
    if (lista) router.replace("/chat");
  }, [lista, router]);
  return lista ? null : <>{children}</>;
}

/** Para menus montados em código: verdadeiro quando a pessoa vê tudo. */
export function useVeTudo(): boolean {
  return useListaGuiada() === null;
}

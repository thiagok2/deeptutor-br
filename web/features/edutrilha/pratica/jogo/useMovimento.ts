"use client";

/** fork (EduTrilha): `prefers-reduced-motion` (spec 20261227-1343, R8.1). Com ele, nada de confete nem deslize. */

import { useSyncExternalStore } from "react";

const CONSULTA = "(prefers-reduced-motion: reduce)";

function assinar(avisar: () => void) {
  if (typeof window === "undefined" || !window.matchMedia) return () => {};
  const m = window.matchMedia(CONSULTA);
  m.addEventListener?.("change", avisar);
  return () => m.removeEventListener?.("change", avisar);
}

function ler(): boolean {
  return typeof window !== "undefined" && Boolean(window.matchMedia?.(CONSULTA).matches);
}

export function useMovimentoReduzido(): boolean {
  return useSyncExternalStore(assinar, ler, () => false);
}

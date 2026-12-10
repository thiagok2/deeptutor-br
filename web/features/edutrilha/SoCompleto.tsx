"use client";

import type { ReactNode } from "react";
import { useListaGuiada } from "./useListaGuiada";

/** Fork (EduTrilha): mostra os filhos só na tela completa (admin); o professor não os vê. */
export function SoCompleto({ children }: { children: ReactNode }) {
  return useListaGuiada() ? null : <>{children}</>;
}

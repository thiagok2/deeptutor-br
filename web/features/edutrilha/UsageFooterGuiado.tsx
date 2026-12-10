"use client";

import type { ComponentProps } from "react";
import { UsageFooter as UsageFooterCompleto } from "@/features/chat/messages/UsageFooter";
import { useListaGuiada } from "./useListaGuiada";

/** Fork (EduTrilha): tokens e taxa de cache são linguagem de painel técnico; o professor não os vê. */
export function UsageFooter(props: ComponentProps<typeof UsageFooterCompleto>) {
  const guiada = useListaGuiada();
  if (guiada) return null;
  return <UsageFooterCompleto {...props} />;
}

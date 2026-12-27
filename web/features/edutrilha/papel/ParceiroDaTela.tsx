"use client";

/**
 * fork (EduTrilha): quem vai responder, abaixo da caixa de texto (pedido de 26/12, spec 20261226-1810). O nome vem do
 * servidor (`/contexto/parceiro`), pela mesma decisão do turno: o que aparece é o que responde.
 */

import { Users } from "lucide-react";
import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { useSelecao } from "../contexto/selecao";
import { usePapel } from "./usePapel";

export interface ParceiroDaTela {
  id: string;
  nome: string;
}

/** O parceiro do próximo turno; `null` sem parceiro (ou para quem não é docente nem gestor). */
export function useParceiroDaTela(): ParceiroDaTela | null {
  const papel = usePapel();
  const selecao = useSelecao();
  const ligado = !papel.carregando && (papel.docente || papel.gestor);
  const modo = papel.modo === "gestor" ? "" : papel.modo;
  const q = new URLSearchParams({
    turma_id: selecao.turmaId ?? "",
    componente: selecao.componente ?? "",
    faixa: selecao.faixa ?? "",
    modo,
  }).toString();
  const [lido, setLido] = useState<{ q: string; parceiro: ParceiroDaTela | null } | null>(null);
  useEffect(() => {
    if (!ligado) return;
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl(`/api/edutrilha/contexto/parceiro?${q}`), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as { parceiro: ParceiroDaTela | null }) : { parceiro: null };
        if (vivo) setLido({ q, parceiro: corpo.parceiro });
      } catch {
        if (vivo) setLido({ q, parceiro: null });
      }
    })();
    return () => {
      vivo = false;
    };
  }, [ligado, q]);
  return ligado && lido?.q === q ? lido.parceiro : null;
}

export function LinhaDoParceiro() {
  const parceiro = useParceiroDaTela();
  if (!parceiro) return null;
  return (
    <p className="mt-1 flex items-center justify-center gap-1.5 px-4 text-[12px] text-[var(--muted-foreground)]">
      <Users size={12} aria-hidden="true" />
      Quem responde: <span className="font-medium text-[var(--foreground)]">{parceiro.nome}</span>
    </p>
  );
}

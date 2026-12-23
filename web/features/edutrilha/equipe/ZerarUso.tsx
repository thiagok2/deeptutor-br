"use client";

/**
 * fork (EduTrilha): zerar o uso de um professor, com confirmação. Usado na tela de professores
 * (specs/20261223-1130-tela-de-professores). O servidor decide a permissão e grava na auditoria.
 */

import { useState } from "react";

import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { apiFetch, apiUrl } from "@/lib/api";

type Alvo = "janela" | "semana" | "ambas";
const ROTULO: Record<Alvo, string> = { janela: "a janela de horas", semana: "a semana", ambas: "a janela e a semana" };

export function ZerarUso({ contaId, nome, aoZerar }: { contaId: string; nome: string; aoZerar: (erro?: string) => void }) {
  const [alvo, setAlvo] = useState<Alvo | null>(null);
  const [ocupado, setOcupado] = useState(false);

  const confirmar = async () => {
    if (!alvo) return;
    setOcupado(true);
    let erro: string | undefined;
    try {
      const r = await apiFetch(apiUrl(`/api/edutrilha/cota/${contaId}/zerar`), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ alvo }),
      });
      if (!r.ok) erro = "Não consegui zerar. Tente de novo.";
    } catch {
      erro = "Não consegui zerar. Tente de novo.";
    } finally {
      setOcupado(false);
      setAlvo(null);
    }
    aoZerar(erro);
  };

  return (
    <>
      <select
        aria-label={`Zerar ${nome}`}
        defaultValue=""
        onChange={(e) => {
          if (e.target.value) setAlvo(e.target.value as Alvo);
          e.target.value = "";
        }}
        className="rounded-md border border-[var(--border)] bg-transparent px-2 py-1 text-[12px]"
      >
        <option value="">Zerar…</option>
        <option value="janela">A janela de horas</option>
        <option value="semana">A semana</option>
        <option value="ambas">As duas</option>
      </select>
      <ConfirmDialog
        open={!!alvo}
        title="Zerar o uso?"
        confirmLabel="Zerar"
        cancelLabel="Cancelar"
        busy={ocupado}
        busyLabel="Zerando…"
        onConfirm={confirmar}
        onCancel={() => setAlvo(null)}
      >
        {alvo ? `Isto libera ${nome} zerando ${ROTULO[alvo]}. O histórico de uso continua guardado.` : null}
      </ConfirmDialog>
    </>
  );
}

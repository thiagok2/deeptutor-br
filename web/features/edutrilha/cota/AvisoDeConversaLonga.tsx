"use client";

import { useState } from "react";
import { useTranslation } from "react-i18next";

import { useListaGuiada } from "../useListaGuiada";
import { useCota } from "./useCota";

/** Spec 20261224-1643-custo-por-pergunta: cada pergunta reenvia o histórico; conversa longa custa mais. */
export const CONVERSA_LONGA_PADRAO = 20_000;
const CARACTERES_POR_TOKEN = 4;
const CHAVE = (sessionId: string) => `edutrilha:conversa-longa:${sessionId}`;

export function tokensDaConversa(mensagens: ReadonlyArray<{ content?: string | null }>): number {
  let caracteres = 0;
  for (const m of mensagens) caracteres += typeof m.content === "string" ? m.content.length : 0;
  return caracteres / CARACTERES_POR_TOKEN;
}

function jaAvisado(sessionId: string): boolean {
  try {
    return window.localStorage.getItem(CHAVE(sessionId)) === "1";
  } catch {
    return false;
  }
}

/**
 * Faixa que sugere conversa nova quando o histórico passa do limite. Só sugere: não bloqueia nem resume.
 * Aparece uma vez por conversa e só para quem tem cota (professor e gestor; o administrador não vê).
 */
export function AvisoDeConversaLonga({
  mensagens,
  sessionId,
  terminou,
  onNova,
}: {
  mensagens: ReadonlyArray<{ content?: string | null }>;
  sessionId: string | null;
  terminou: unknown;
  onNova: () => void;
}) {
  const { t } = useTranslation();
  const guiada = useListaGuiada();
  const cota = useCota(!!guiada, terminou);
  // dispensado nesta tela (por conversa) ou em visita anterior (localStorage)
  const [dispensadoEm, setDispensadoEm] = useState<string | null>(null);
  const dispensado = !!sessionId && (dispensadoEm === sessionId || jaAvisado(sessionId));

  if (!guiada || !cota || !cota.ativa || cota.livre || !sessionId || dispensado) return null;
  const limite =
    typeof cota.conversa_longa_tokens === "number" && cota.conversa_longa_tokens > 0
      ? cota.conversa_longa_tokens
      : CONVERSA_LONGA_PADRAO;
  if (tokensDaConversa(mensagens) < limite) return null;

  const lembrar = () => {
    try {
      window.localStorage.setItem(CHAVE(sessionId), "1");
    } catch {
      /* sem localStorage: some só nesta tela */
    }
    setDispensadoEm(sessionId);
  };

  return (
    <div
      role="status"
      className="mb-2 flex flex-wrap items-center gap-2 rounded-lg border border-[var(--border)] bg-[var(--muted)]/40 px-3 py-2 text-[12.5px] text-[var(--foreground)]"
    >
      <span className="min-w-0 flex-1">
        {t("Esta conversa já está longa. Para respostas mais rápidas e econômicas, comece uma conversa nova.")}
      </span>
      <button
        type="button"
        onClick={() => {
          lembrar();
          onNova();
        }}
        className="shrink-0 rounded-md bg-[var(--primary)] px-2.5 py-1 text-[12px] font-medium text-[var(--primary-foreground)] hover:opacity-90"
      >
        {t("Começar conversa nova")}
      </button>
      <button
        type="button"
        onClick={lembrar}
        className="shrink-0 rounded-md px-2 py-1 text-[12px] font-medium text-[var(--muted-foreground)] hover:bg-[var(--muted)]"
      >
        {t("Continuar aqui")}
      </button>
    </div>
  );
}

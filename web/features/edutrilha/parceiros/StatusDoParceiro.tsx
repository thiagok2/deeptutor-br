"use client";

/**
 * Status e botão de ligar do parceiro (spec 20261226-1738, D5).
 *
 * "Ativo": carregado no servidor agora. "Disponível": não carregado, mas o
 * chat o liga sozinho. A chave "Stopped" da tradução comum não é usada aqui,
 * porque o chat a usa para resposta cancelada.
 */
import { useState, type MouseEvent } from "react";
import { Loader2, Power } from "lucide-react";
import { useTranslation } from "react-i18next";

import { startPartner, stopPartner } from "@/lib/partners-api";

/** Igual ao padrão do servidor (`EDUTRILHA_PARCEIRO_OCIOSO_MIN`). */
export const MINUTOS_OCIOSO = 30;

export function StatusDoParceiro({ running }: { running: boolean }) {
  const { t } = useTranslation();
  const dica = running
    ? t("Loaded now; turns itself off after {{minutes}} minutes without a conversation", {
        minutes: MINUTOS_OCIOSO,
      })
    : t("Answers normally: it turns on when a conversation opens");
  return (
    <span
      title={dica}
      className="inline-flex shrink-0 items-center gap-1 text-[10px] text-[var(--muted-foreground)]"
    >
      <span
        aria-hidden
        className={`h-1.5 w-1.5 rounded-full ${running ? "bg-emerald-500" : "bg-[var(--border)]"}`}
      />
      {running ? t("Partner active") : t("Partner available")}
    </span>
  );
}

/** Liga ou desliga sem abrir o parceiro (o botão fica dentro do card, que é um link). */
export function BotaoLigar({
  partnerId,
  running,
  canManage,
  onChange,
}: {
  partnerId: string;
  running: boolean;
  canManage?: boolean;
  onChange: (running: boolean) => void;
}) {
  const { t } = useTranslation();
  const [ocupado, setOcupado] = useState(false);
  const [falhou, setFalhou] = useState(false);
  if (canManage === false) return null;

  const rotulo = falhou
    ? t("Could not change the partner")
    : running
      ? t("Turn off partner")
      : t("Turn on partner");

  const alternar = async (event: MouseEvent<HTMLButtonElement>) => {
    event.preventDefault();
    event.stopPropagation();
    if (ocupado) return;
    setOcupado(true);
    setFalhou(false);
    try {
      if (running) {
        await stopPartner(partnerId);
        onChange(false);
      } else {
        const info = await startPartner(partnerId);
        onChange(info?.running ?? true);
      }
    } catch {
      setFalhou(true);
    } finally {
      setOcupado(false);
    }
  };

  return (
    <button
      type="button"
      onClick={alternar}
      disabled={ocupado}
      title={rotulo}
      aria-label={rotulo}
      aria-pressed={running}
      className={`inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-md transition-colors hover:bg-[var(--muted)] disabled:opacity-60 ${
        falhou
          ? "text-amber-600"
          : running
            ? "text-emerald-600"
            : "text-[var(--muted-foreground)]"
      }`}
    >
      {ocupado ? (
        <Loader2 className="h-3.5 w-3.5 animate-spin" />
      ) : (
        <Power className="h-3.5 w-3.5" strokeWidth={1.8} />
      )}
    </button>
  );
}

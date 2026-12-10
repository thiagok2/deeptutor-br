"use client";

import { X } from "lucide-react";
import { useEffect } from "react";
import { useTranslation } from "react-i18next";

const DICAS = [
  "Comece uma conversa nova a cada assunto. Conversas longas pesam mais em cada resposta.",
  "Anexe só o trecho que importa, não o livro inteiro. Um PDF grande custa mais do que a pergunta.",
  "Seja específico: série, estação e o que você quer (plano de 50 min, 5 exercícios).",
  "Peça tudo de uma vez em vez de várias mensagens curtas (“dê explicação e 3 exercícios”).",
  "Use os atalhos Explicar, Planejar e Praticar: já trazem o pedido bem montado.",
  "Reaproveite: copie a resposta pronta em vez de pedir de novo.",
];

export function ComoUsarMelhor({ aberto, onFechar }: { aberto: boolean; onFechar: () => void }) {
  const { t } = useTranslation();
  useEffect(() => {
    if (!aberto) return;
    const tecla = (e: KeyboardEvent) => e.key === "Escape" && onFechar();
    document.addEventListener("keydown", tecla);
    return () => document.removeEventListener("keydown", tecla);
  }, [aberto, onFechar]);
  if (!aberto) return null;
  return (
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-black/40 p-4"
      onMouseDown={(e) => e.target === e.currentTarget && onFechar()}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-label={t("Como fazer o seu uso render mais")}
        className="w-full max-w-md rounded-2xl border border-[var(--border)] bg-[var(--popover)] p-5 shadow-xl"
      >
        <div className="flex items-start justify-between gap-3">
          <h2 className="text-[15px] font-semibold text-[var(--foreground)]">
            {t("Como fazer o seu uso render mais")}
          </h2>
          <button type="button" onClick={onFechar} aria-label={t("Fechar")} className="rounded-md p-1 hover:bg-[var(--muted)]">
            <X size={16} />
          </button>
        </div>
        <ol className="mt-3 list-decimal space-y-2 pl-5 text-[13px] leading-[1.5] text-[var(--foreground)]">
          {DICAS.map((dica) => (
            <li key={dica}>{t(dica)}</li>
          ))}
        </ol>
        <button
          type="button"
          onClick={onFechar}
          className="mt-4 w-full rounded-lg bg-[var(--primary)] px-3 py-2 text-[13px] font-medium text-[var(--primary-foreground)]"
        >
          {t("Entendi")}
        </button>
      </div>
    </div>
  );
}

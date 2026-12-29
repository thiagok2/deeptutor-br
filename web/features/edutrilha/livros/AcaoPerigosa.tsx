"use client";

/**
 * Fork (EduTrilha): ações que apagam conteúdo e gastam IA ficam escondidas e pedem confirmação forte
 * (spec 20261228-0008, a pedido em 28/12). "Reconstruir livro" sai do topo da barra lateral e vai para
 * "Opções avançadas", no fim dela; "Forçar nova geração" da página passa a pedir confirmação.
 */

import { AlertTriangle, Loader2, RefreshCcw, RotateCcw, X } from "lucide-react";
import { useState } from "react";
import { createPortal } from "react-dom";

export const PALAVRA_DO_LIVRO = "RECONSTRUIR";

export const AVISO_DO_LIVRO = [
  "Apaga TODAS as páginas do livro e gera tudo de novo com IA.",
  "Custa como um livro novo: dezenas de dólares e cerca de meia hora.",
  "Zera o progresso, os marcadores, as notas e as edições de todo mundo que já leu.",
  "O texto revisado se perde. Não dá para desfazer.",
];

export const AVISO_DA_PAGINA = [
  "Apaga esta página e gera de novo com IA.",
  "Custa IA (cerca de 1 dólar por página no modelo bom).",
  "O texto revisado e as edições desta página se perdem. Não dá para desfazer.",
];

export function ConfirmacaoSevera({
  titulo,
  avisos,
  palavra,
  rotulo,
  onConfirmar,
  fechar,
}: {
  titulo: string;
  avisos: string[];
  /** Com `palavra`, só confirma depois de digitá-la. */
  palavra?: string;
  rotulo: string;
  onConfirmar: () => void;
  fechar: () => void;
}) {
  const [digitado, setDigitado] = useState("");
  const liberado = !palavra || digitado.trim().toUpperCase() === palavra;
  // Portal: dentro de barras com transform, o "fixed" ficaria preso ao bloco.
  return createPortal(
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[var(--overlay)] px-4"
      role="alertdialog"
      aria-modal="true"
      aria-label={titulo}
      onClick={fechar}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-md rounded-2xl border-2 border-rose-500 bg-[var(--card)] p-5 text-left shadow-xl"
      >
        <div className="mb-3 flex items-start justify-between gap-3">
          <h2 className="flex items-center gap-2 text-base font-bold text-rose-700 dark:text-rose-300">
            <AlertTriangle className="h-5 w-5 shrink-0" aria-hidden="true" />
            {titulo}
          </h2>
          <button type="button" onClick={fechar} aria-label="Fechar" className="rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--background)]">
            <X size={16} />
          </button>
        </div>
        <ul className="mb-4 list-disc space-y-1.5 rounded-lg bg-rose-500/10 py-3 pl-8 pr-3 text-[13px] leading-snug text-rose-800 dark:text-rose-200">
          {avisos.map((aviso) => (
            <li key={aviso}>{aviso}</li>
          ))}
        </ul>
        {palavra ? (
          <label className="grid gap-1 text-[12.5px] font-medium text-[var(--foreground)]">
            Para continuar, digite {palavra}
            <input
              value={digitado}
              onChange={(e) => setDigitado(e.target.value)}
              autoComplete="off"
              className="h-9 w-full rounded-lg border border-rose-300 bg-[var(--background)] px-3 text-[13.5px] focus:border-rose-500 focus:outline-none"
            />
          </label>
        ) : null}
        <div className="mt-5 flex justify-end gap-2">
          <button type="button" onClick={fechar} className="rounded-lg bg-[#2563eb] px-3 py-1.5 text-[13px] font-semibold text-white hover:bg-[#1d4ed8]">
            Cancelar
          </button>
          <button
            type="button"
            disabled={!liberado}
            onClick={() => {
              fechar();
              onConfirmar();
            }}
            className="rounded-lg border border-rose-500 px-3 py-1.5 text-[13px] font-semibold text-rose-700 hover:bg-rose-500/10 disabled:cursor-not-allowed disabled:opacity-40 dark:text-rose-300"
          >
            {rotulo}
          </button>
        </div>
      </div>
    </div>,
    document.body,
  );
}

export const AVISO_DO_BLOCO = [
  "Apaga este bloco e escreve de novo com IA.",
  "Custa IA (centavos por bloco).",
  "O texto revisado deste bloco se perde. Não dá para desfazer.",
];

/** "Opções avançadas" no fim da barra lateral, fechada por padrão, com o reconstruir lá dentro. */
export function ReconstruirEscondido({ onRebuild, rebuilding }: { onRebuild: () => void; rebuilding?: boolean }) {
  const [confirmando, setConfirmando] = useState(false);
  return (
    <details data-testid="opcoes-avancadas" className="mt-2 border-t border-[var(--border)] pt-2 text-[11px] text-[var(--muted-foreground)]">
      <summary className="cursor-pointer select-none px-1 py-1 hover:text-[var(--foreground)]">Opções avançadas</summary>
      <div className="mt-1 space-y-1 px-1">
        <button
          type="button"
          onClick={() => setConfirmando(true)}
          disabled={rebuilding}
          className="inline-flex items-center gap-1.5 text-[11.5px] font-medium text-rose-600 hover:underline disabled:opacity-60 dark:text-rose-300"
        >
          {rebuilding ? <Loader2 className="h-3 w-3 animate-spin" /> : <RotateCcw className="h-3 w-3" />}
          {rebuilding ? "Reconstruindo…" : "Reconstruir o livro inteiro…"}
        </button>
        <p className="leading-snug">Apaga tudo e gera de novo com IA.</p>
      </div>
      {confirmando ? (
        <ConfirmacaoSevera
          titulo="Reconstruir o livro inteiro?"
          avisos={AVISO_DO_LIVRO}
          palavra={PALAVRA_DO_LIVRO}
          rotulo="Apagar e gerar de novo"
          onConfirmar={onRebuild}
          fechar={() => setConfirmando(false)}
        />
      ) : null}
    </details>
  );
}

/** O "Forçar nova geração" da página, agora com confirmação. */
export function BotaoDeNovaGeracao({ onRecompile, loading }: { onRecompile: () => void; loading?: boolean }) {
  const [confirmando, setConfirmando] = useState(false);
  return (
    <>
      <button
        type="button"
        onClick={() => setConfirmando(true)}
        disabled={loading}
        className="dt-quiet-button h-7 text-xs font-medium disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <RefreshCcw className="h-3.5 w-3.5" />}
        {loading ? "Gerando de novo…" : "Gerar página de novo…"}
      </button>
      {confirmando ? (
        <ConfirmacaoSevera
          titulo="Gerar esta página de novo?"
          avisos={AVISO_DA_PAGINA}
          rotulo="Apagar e gerar de novo"
          onConfirmar={onRecompile}
          fechar={() => setConfirmando(false)}
        />
      ) : null}
    </>
  );
}

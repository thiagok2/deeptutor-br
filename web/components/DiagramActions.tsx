"use client";

import { Download, Maximize2, Printer } from "lucide-react";
import { useTranslation } from "react-i18next";
import { downloadPng, downloadSvg, printSvg } from "@/lib/diagram-export";
import { notify } from "@/lib/notifications";

const BTN =
  "inline-flex items-center gap-1 rounded-md border border-[var(--border)] bg-[var(--background)]/90 px-2 py-1 text-[11px] font-medium text-[var(--muted-foreground)] backdrop-blur transition-colors hover:text-[var(--foreground)]";

/** Ações de um diagrama já desenhado: expandir, baixar (SVG/PNG) e imprimir. */
export default function DiagramActions({
  getSvg,
  onExpand,
  name = "diagrama",
  className = "",
}: {
  getSvg: () => SVGSVGElement | null;
  onExpand?: () => void;
  name?: string;
  className?: string;
}) {
  const { t } = useTranslation();
  const withSvg = (fn: (svg: SVGSVGElement) => void | Promise<void>) => async () => {
    const svg = getSvg();
    if (!svg) return;
    try {
      await fn(svg);
    } catch {
      notify(t("Não foi possível gerar o arquivo. Tente baixar em SVG."), { tone: "error" });
    }
  };
  return (
    <div className={`flex flex-wrap items-center gap-1 ${className}`}>
      {onExpand && (
        <button type="button" className={BTN} onClick={onExpand}>
          <Maximize2 size={11} strokeWidth={1.8} />
          {t("Expandir")}
        </button>
      )}
      <button type="button" className={BTN} onClick={withSvg((s) => downloadPng(s, name))}>
        <Download size={11} strokeWidth={1.8} />
        {t("Baixar imagem")}
      </button>
      <button type="button" className={BTN} onClick={withSvg((s) => downloadSvg(s, name))}>
        <Download size={11} strokeWidth={1.8} />
        {t("SVG")}
      </button>
      <button type="button" className={BTN} onClick={withSvg((s) => printSvg(s, name))}>
        <Printer size={11} strokeWidth={1.8} />
        {t("Imprimir")}
      </button>
    </div>
  );
}

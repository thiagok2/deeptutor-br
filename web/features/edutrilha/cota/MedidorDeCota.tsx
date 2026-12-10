"use client";

import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";

import { useListaGuiada } from "../useListaGuiada";
import { ComoUsarMelhor } from "./ComoUsarMelhor";
import { useCota, type CotaDaConta } from "./useCota";

function hora(instante?: number | null): string {
  if (!instante) return "";
  const d = new Date(instante * 1000);
  const hoje = new Date();
  const mesmoDia = d.toDateString() === hoje.toDateString();
  const h = d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });
  return mesmoDia ? h : `${d.toLocaleDateString("pt-BR", { weekday: "long" })}, ${h}`;
}

function Barra({ pct, alerta }: { pct: number; alerta: boolean }) {
  return (
    <div className="mt-1 flex h-1.5 w-full overflow-hidden rounded-full bg-[var(--muted)]">
      <div className={alerta ? "bg-amber-500" : "bg-[#6366f1]"} style={{ width: `${Math.min(100, Math.max(0, pct))}%` }} />
    </div>
  );
}

export function Painel({ cota, onDicas }: { cota: CotaDaConta; onDicas: () => void }) {
  const { t } = useTranslation();
  const j = cota.janela_pct ?? 0;
  const s = cota.semana_pct ?? 0;
  return (
    <div className="px-3 py-2.5 text-[12px] text-[var(--foreground)]">
      <span className="text-[12.5px] font-semibold">{t("Seu uso do Edu")}</span>
      {cota.bloqueado && cota.mensagem ? (
        <p className="mt-2 rounded-md bg-amber-500/10 p-2 text-[11.5px] leading-[1.5]">{cota.mensagem}</p>
      ) : null}
      <div className="mt-2">
        <div className="flex justify-between">
          <span>{t("Janela de algumas horas")}</span>
          <span className="tabular-nums">{j}%</span>
        </div>
        <Barra pct={j} alerta={j >= 80} />
        <p className="mt-1 text-[11px] text-[var(--muted-foreground)]">
          {cota.janela_aberta && cota.janela_renova_em
            ? t("renova às {{hora}}", { hora: hora(cota.janela_renova_em) })
            : t("começa na sua próxima mensagem")}
          {typeof cota.perguntas_janela === "number" ? ` · ${t("umas {{n}} perguntas", { n: cota.perguntas_janela })}` : ""}
        </p>
      </div>
      <div className="mt-2.5">
        <div className="flex justify-between">
          <span>{t("Semana")}</span>
          <span className="tabular-nums">{s}%</span>
        </div>
        <Barra pct={s} alerta={s >= 80} />
        <p className="mt-1 text-[11px] text-[var(--muted-foreground)]">
          {t("renova {{quando}}", { quando: hora(cota.semana_renova_em) })}
          {typeof cota.perguntas_semana === "number" ? ` · ${t("umas {{n}} perguntas", { n: cota.perguntas_semana })}` : ""}
        </p>
      </div>
      {typeof cota.ultima_resposta_pct === "number" ? (
        <p className="mt-2.5 text-[11.5px] text-[var(--muted-foreground)]">
          {t("A última resposta usou {{p}}% da janela.", { p: Math.min(100, Math.round(cota.ultima_resposta_pct)) })}
        </p>
      ) : null}
      <p className="mt-1 text-[11.5px] leading-[1.5] text-[var(--muted-foreground)]">
        {t("O que pesa mais: anexos grandes e conversas muito longas. Conversa nova gasta menos.")}
      </p>
      <button type="button" onClick={onDicas} className="mt-2 text-[12px] font-medium text-[var(--primary)] hover:underline">
        {t("Como usar melhor")}
      </button>
    </div>
  );
}

/** Medidor de cota do professor. Some para o administrador, sem cota ligada ou sem resposta do servidor. */
export function MedidorDeCota({ terminou }: { terminou: unknown }) {
  const { t } = useTranslation();
  const guiada = useListaGuiada();
  const cota = useCota(!!guiada, terminou);
  const [aberto, setAberto] = useState(false);
  const [dicas, setDicas] = useState(false);
  const raiz = useRef<HTMLDivElement>(null);
  const avisou = useRef(false);

  useEffect(() => {
    if (!aberto) return;
    const fora = (e: MouseEvent) => raiz.current && !raiz.current.contains(e.target as Node) && setAberto(false);
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setAberto(false);
    document.addEventListener("mousedown", fora);
    document.addEventListener("keydown", esc);
    return () => {
      document.removeEventListener("mousedown", fora);
      document.removeEventListener("keydown", esc);
    };
  }, [aberto]);

  // Aviso de 80%: abre o painel uma vez por visita, sem bloquear nada.
  useEffect(() => {
    if (cota?.aviso && !cota.bloqueado && !avisou.current) {
      avisou.current = true;
      setAberto(true);
    }
  }, [cota]);

  if (!guiada || !cota || !cota.ativa || cota.livre) return null;
  const maior = Math.max(cota.janela_pct ?? 0, cota.semana_pct ?? 0);
  const cor = cota.bloqueado ? "text-red-500" : maior >= 80 ? "text-amber-500" : "text-[var(--muted-foreground)]";
  return (
    <div ref={raiz} className="relative">
      <button
        type="button"
        onClick={() => setAberto((v) => !v)}
        aria-expanded={aberto}
        aria-haspopup="dialog"
        aria-label={t("Seu uso do Edu: {{p}}%", { p: maior })}
        className={`inline-flex h-8 shrink-0 items-center gap-1.5 rounded-lg px-2 text-[14px] font-medium tabular-nums hover:bg-[var(--muted)]/55 ${cor}`}
      >
        <span>{cota.bloqueado ? t("Limite atingido") : `${maior}%`}</span>
      </button>
      {aberto ? (
        <div
          role="dialog"
          aria-label={t("Seu uso do Edu")}
          className="absolute bottom-full right-0 z-50 mb-1.5 w-[min(300px,calc(100vw-32px))] rounded-xl border border-[var(--border)] bg-[var(--popover)] shadow-lg"
        >
          <Painel cota={cota} onDicas={() => { setAberto(false); setDicas(true); }} />
        </div>
      ) : null}
      <ComoUsarMelhor aberto={dicas} onFechar={() => setDicas(false)} />
    </div>
  );
}

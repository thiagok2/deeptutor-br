/**
 * fork (EduTrilha): peças visuais do acompanhamento (specs/20261227-0954-acompanhamento-da-pratica, D5).
 * Mesmo visual da página da turma repaginada: painel sólido acima das ondas da marca, cartões brancos, títulos com
 * linha de cor. Gráficos só em CSS/SVG, sempre com o número escrito (a cor só reforça).
 */

import Link from "next/link";
import type { ReactNode } from "react";

/** O painel da página: sólido, acima das ondas da marca (BrandBackdrop, z-[5]). */
export function PainelSolido({ children, largura = "max-w-[1280px]" }: { children: ReactNode; largura?: string }) {
  return (
    <div className="h-full overflow-y-auto px-3 py-4 sm:px-5 sm:py-6">
      <div
        className={`relative z-10 mx-auto w-full ${largura} rounded-2xl border border-slate-200 bg-[#f2f4f8] text-[13.5px] text-slate-800 shadow-[0_18px_50px_-20px_rgba(30,58,138,0.45)]`}
      >
        <div className="h-1.5 rounded-t-2xl bg-gradient-to-r from-[#1e3a8a] via-[#2563eb] to-[#60a5fa]" />
        <div className="space-y-5 p-4 sm:p-6">{children}</div>
      </div>
    </div>
  );
}

/** Caminho no alto: "← Voltar à conversa / Turma / …". */
export function Caminho({ passos }: { passos: { rotulo: string; href?: string }[] }) {
  return (
    <nav className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[13px]" aria-label="Caminho">
      {passos.map((p, i) => (
        <span key={`${p.rotulo}-${i}`} className="flex items-center gap-3">
          {i > 0 ? <span aria-hidden="true" className="text-slate-300">/</span> : null}
          {p.href ? (
            <Link href={p.href} className="text-slate-500 hover:text-[#1d4ed8]">
              {p.rotulo}
            </Link>
          ) : (
            <span className="font-medium text-slate-700">{p.rotulo}</span>
          )}
        </span>
      ))}
    </nav>
  );
}

export const CARTAO = "rounded-xl border border-slate-200/90 bg-white shadow-[0_1px_2px_rgba(15,23,42,0.05)]";

export function Cartao({
  titulo,
  extra,
  children,
  className = "",
  rotulo,
}: {
  titulo?: ReactNode;
  extra?: ReactNode;
  children: ReactNode;
  className?: string;
  rotulo?: string;
}) {
  return (
    <section aria-label={rotulo} className={`${CARTAO} ${className}`}>
      {titulo ? (
        <div className="flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#2563eb]/15 px-5 py-3">
          <h2 className="text-[15px] font-semibold tracking-tight text-slate-900">{titulo}</h2>
          {extra ? <div className="flex flex-wrap items-center gap-2 text-[12.5px] text-slate-500">{extra}</div> : null}
        </div>
      ) : null}
      {children}
    </section>
  );
}

/** Um número da faixa (como o "Tile" do EduTrilha web). */
export function Numero({ rotulo, valor, contexto }: { rotulo: string; valor: ReactNode; contexto?: ReactNode }) {
  return (
    <div className="min-w-0 px-4 py-3">
      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">{rotulo}</p>
      <p className="mt-1 truncate text-[22px] font-bold leading-tight tracking-tight text-slate-900">{valor}</p>
      {contexto ? <p className="mt-0.5 truncate text-[12px] text-slate-500">{contexto}</p> : null}
    </div>
  );
}

export function FaixaDeNumeros({ children }: { children: ReactNode }) {
  return (
    <div className={`${CARTAO} grid grid-cols-2 divide-x divide-y divide-slate-200/80 sm:divide-y-0 lg:grid-cols-4`}>{children}</div>
  );
}

/** Cor do acerto: abaixo de 50% vermelho, até 70% amarelo, acima verde. */
export function corDoAcerto(pct: number | null | undefined): { barra: string; texto: string; selo: string } {
  if (pct === null || pct === undefined) return { barra: "bg-slate-300", texto: "text-slate-500", selo: "border-slate-200 bg-slate-50 text-slate-600" };
  if (pct < 50) return { barra: "bg-rose-500", texto: "text-rose-700", selo: "border-rose-200 bg-rose-50 text-rose-800" };
  if (pct <= 70) return { barra: "bg-amber-400", texto: "text-amber-700", selo: "border-amber-200 bg-amber-50 text-amber-800" };
  return { barra: "bg-emerald-500", texto: "text-emerald-700", selo: "border-emerald-200 bg-emerald-50 text-emerald-800" };
}

export const pct = (v: number | null | undefined) => (v === null || v === undefined ? "—" : `${v}%`);

/** Selo com o percentual de acerto (cor + número). */
export function SeloDeAcerto({ acerto, className = "" }: { acerto: number | null | undefined; className?: string }) {
  return (
    <span className={`inline-flex rounded-full border px-2 py-0.5 text-[12px] font-semibold tabular-nums ${corDoAcerto(acerto).selo} ${className}`}>
      {pct(acerto)}
    </span>
  );
}

/** Uma barra horizontal de acerto, com o rótulo, o número e as contagens. */
export function BarraDeAcerto({
  rotulo,
  acerto,
  certas,
  feitas,
  dica,
}: {
  rotulo: ReactNode;
  acerto: number | null;
  certas: number;
  feitas: number;
  dica?: string;
}) {
  const cor = corDoAcerto(acerto);
  return (
    <li className="grid grid-cols-[minmax(0,9rem)_1fr_auto] items-center gap-3" title={dica}>
      <span className="truncate text-[12.5px] font-medium text-slate-700">{rotulo}</span>
      <span className="h-2.5 overflow-hidden rounded-full bg-slate-100" aria-hidden="true">
        <span className={`block h-full rounded-full ${cor.barra}`} style={{ width: `${Math.max(2, acerto ?? 0)}%` }} />
      </span>
      <span className={`w-[6.5rem] text-right text-[12.5px] tabular-nums ${cor.texto}`}>
        <span className="font-semibold">{pct(acerto)}</span>
        <span className="text-slate-400"> · {certas}/{feitas}</span>
      </span>
    </li>
  );
}

/** Evolução semanal: linha em SVG com o percentual escrito em cada ponto. */
export function LinhaDaEvolucao({ pontos }: { pontos: { rotulo: string; acerto: number | null }[] }) {
  const validos = pontos.filter((p) => p.acerto !== null) as { rotulo: string; acerto: number }[];
  if (validos.length === 0) return <p className="text-[12.5px] text-slate-500">Sem respostas no período.</p>;
  const L = 560;
  const A = 140;
  const passo = validos.length > 1 ? (L - 60) / (validos.length - 1) : 0;
  const xy = validos.map((p, i) => ({ ...p, x: 30 + i * passo, y: 20 + (A - 50) * (1 - p.acerto / 100) }));
  return (
    <svg viewBox={`0 0 ${L} ${A}`} className="h-auto w-full max-w-[640px]" role="img" aria-label="Evolução do acerto por semana">
      {[0, 50, 100].map((g) => {
        const y = 20 + (A - 50) * (1 - g / 100);
        return (
          <g key={g}>
            <line x1="24" x2={L - 10} y1={y} y2={y} stroke="#e2e8f0" strokeDasharray={g === 50 ? "4 4" : undefined} />
            <text x="2" y={y + 4} fontSize="10" fill="#94a3b8">
              {g}%
            </text>
          </g>
        );
      })}
      {xy.length > 1 ? (
        <polyline points={xy.map((p) => `${p.x},${p.y}`).join(" ")} fill="none" stroke="#2563eb" strokeWidth="2.5" />
      ) : null}
      {xy.map((p) => (
        <g key={p.rotulo}>
          <circle cx={p.x} cy={p.y} r="4.5" fill="#2563eb" />
          <text x={p.x} y={p.y - 9} fontSize="11" fontWeight="600" textAnchor="middle" fill="#1e3a8a">
            {p.acerto}%
          </text>
          <text x={p.x} y={A - 8} fontSize="10" textAnchor="middle" fill="#64748b">
            {p.rotulo}
          </text>
        </g>
      ))}
    </svg>
  );
}

/** Seletor do período (7/30/90/tudo). */
/** "30 dias", "Tudo"… para escrever o período no detalhe do descritor. */
export function rotuloDoPeriodo(valor: string): string {
  const p = PERIODOS.find((x) => x.valor === valor);
  return p ? (p.valor === "tudo" ? "todo o período" : `últimos ${p.rotulo}`) : valor;
}

export const PERIODOS = [
  { valor: "7", rotulo: "7 dias" },
  { valor: "30", rotulo: "30 dias" },
  { valor: "90", rotulo: "90 dias" },
  { valor: "tudo", rotulo: "Tudo" },
];

export function SeletorDePeriodo({ valor, onChange }: { valor: string; onChange: (v: string) => void }) {
  return (
    <div role="group" aria-label="Período" className="inline-flex overflow-hidden rounded-lg border border-slate-300 bg-white">
      {PERIODOS.map((p) => (
        <button
          key={p.valor}
          type="button"
          aria-pressed={valor === p.valor}
          onClick={() => onChange(p.valor)}
          className={`px-2.5 py-1 text-[12.5px] ${valor === p.valor ? "bg-[#2563eb] font-semibold text-white" : "text-slate-600 hover:bg-slate-50"}`}
        >
          {p.rotulo}
        </button>
      ))}
    </div>
  );
}

/** "2026-12-21" → "21/12". */
export const diaMes = (iso: string | null | undefined) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : "—");

export const COMPONENTE_NOME: Record<string, string> = { LP: "Língua Portuguesa", MT: "Matemática" };

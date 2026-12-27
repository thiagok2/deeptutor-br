"use client";

/**
 * fork (EduTrilha): o ranking que o aluno vê quando o quiz fecha e o professor liberou (spec 20261227-1532, D10).
 * Top 5 com o primeiro nome e a inicial do sobrenome; o próprio aluno destacado se estiver lá; e o lugar dele.
 */

import type { RankingParaOAluno } from "../api";

const MEDALHA: Record<number, string> = { 1: "🥇", 2: "🥈", 3: "🥉" };

export function RankingDaTurma({ ranking }: { ranking: RankingParaOAluno }) {
  const { primeiros, meu_lugar, jogaram } = ranking;
  if (!primeiros.length) return null;
  return (
    <section aria-label="Ranking da turma" className="mx-auto mt-5 max-w-sm rounded-xl border border-[#c7d2fe] bg-white p-4 text-left">
      <h3 className="text-center text-[15px] font-bold text-slate-900">🏆 Ranking da turma</h3>
      <ol className="mt-2 flex flex-col gap-1">
        {primeiros.map((a) => {
          const eu = a.lugar === meu_lugar;
          return (
            <li
              key={a.lugar}
              aria-current={eu ? "true" : undefined}
              className={`flex items-center gap-2 rounded-lg px-2 py-1.5 text-[14px] ${eu ? "bg-amber-100 font-bold" : ""}`}
            >
              <span className="w-8 text-center" aria-hidden={MEDALHA[a.lugar] ? "true" : undefined}>
                {MEDALHA[a.lugar] ?? `${a.lugar}º`}
              </span>
              <span className="sr-only">{a.lugar}º lugar</span>
              <span className="flex-1">
                {a.nome_curto}
                {eu ? " (você)" : ""}
              </span>
              <span className="tabular-nums text-slate-600">{a.pontos} pts</span>
            </li>
          );
        })}
      </ol>
      {meu_lugar ? (
        <p className="mt-2 text-center text-[14px] text-slate-700">
          Você ficou em <strong>{meu_lugar}º</strong> de {jogaram}.
        </p>
      ) : null}
    </section>
  );
}

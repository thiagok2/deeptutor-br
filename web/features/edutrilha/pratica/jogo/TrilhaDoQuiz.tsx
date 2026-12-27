"use client";

/**
 * fork (EduTrilha): o progresso do quiz como trilha com estações (uma por questão) e um trenzinho que anda a cada
 * resposta (spec 20261227-1343, D5). Verde no acerto, cinza no erro. A metáfora das estações do EduTrilha.
 */

export function TrilhaDoQuiz({ resultados, total }: { resultados: boolean[]; total: number }) {
  const feitas = resultados.length;
  const pos = (i: number) => (total <= 1 ? 50 : 4 + (92 * i) / (total - 1));
  const trem = pos(Math.min(feitas, total - 1));
  return (
    <div className="relative mt-3 h-12 et-anim" role="img" aria-label={`Trilha do quiz: ${feitas} de ${total} estações`}>
      <div className="absolute left-[4%] right-[4%] top-[30px] h-1.5 rounded-full bg-slate-200" />
      <div
        className="absolute left-[4%] top-[30px] h-1.5 rounded-full bg-[#1d4ed8] transition-all duration-700"
        style={{ width: `${Math.max(0, trem - 4)}%` }}
      />
      {Array.from({ length: total }, (_, i) => {
        const r = resultados[i];
        const cor = r === undefined ? "bg-white border-slate-300" : r ? "bg-emerald-500 border-emerald-600" : "bg-slate-300 border-slate-400";
        return (
          <span
            key={i}
            data-estacao={r === undefined ? "falta" : r ? "certa" : "errada"}
            className={`absolute top-[26px] h-3.5 w-3.5 -translate-x-1/2 rounded-full border-2 ${cor}`}
            style={{ left: `${pos(i)}%` }}
          />
        );
      })}
      <span
        aria-hidden="true"
        className="absolute top-0 -translate-x-1/2 text-[22px] leading-none transition-all duration-700 ease-out"
        style={{ left: `${trem}%` }}
      >
        🚂
      </span>
    </div>
  );
}

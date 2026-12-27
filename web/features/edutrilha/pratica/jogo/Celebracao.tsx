"use client";

/**
 * fork (EduTrilha): o fim do quiz com modo jogo (spec 20261227-1343, R6): troféu, pontos contando, acertos, maior
 * sequência, posição e as conquistas entrando uma a uma. Depois, "Rever as questões".
 */

import { useState } from "react";

import type { ResultadoDoQuiz } from "../api";
import { BarraDaTurma } from "./BarraDaTurma";
import { Confete } from "./Confete";
import { Ilustracao } from "./Ilustracoes";
import { CONQUISTAS, frase } from "./mensagens";
import { NumeroAnimado } from "./NumeroAnimado";
import { RankingDaTurma } from "./RankingDaTurma";

export function Celebracao({ r, children }: { r: ResultadoDoQuiz & { jogo: NonNullable<ResultadoDoQuiz["jogo"]> }; children: React.ReactNode }) {
  const [rever, setRever] = useState(false);
  const [titulo] = useState(() => frase("fim"));
  const terminou = r.respondidas >= r.total;
  return (
    <section aria-label="Celebração" className="mt-2">
      {terminou ? <Confete pecas={60} /> : null}
      <div className="rounded-2xl border border-amber-200 bg-gradient-to-b from-amber-50 via-white to-white p-5 text-center">
        <Ilustracao momento="fim" />
        <h2 className="text-[22px] font-extrabold text-slate-900 et-pulo">{terminou ? titulo : "Seu placar até aqui"}</h2>
        <div className="mt-2 text-[44px] font-extrabold leading-none text-[#1d4ed8]">
          <NumeroAnimado ate={r.jogo.pontos} duracao={1400} />
        </div>
        <div className="text-[13px] text-slate-500">pontos</div>
        <div className="mt-3 flex justify-center gap-6 text-[15px]">
          <span>
            <strong>
              {r.certas} de {r.total}
            </strong>{" "}
            acertos
          </span>
          <span>
            <strong>{r.jogo.maior_sequencia}</strong> maior sequência
          </span>
        </div>
        <div className="mx-auto mt-4 max-w-sm">
          <BarraDaTurma posicao={r.jogo.posicao} anterior={0} />
        </div>
        {r.ranking ? <RankingDaTurma ranking={r.ranking} /> : null}
        {r.jogo.conquistas.length ? (
          <ul className="mt-5 grid gap-2 sm:grid-cols-2" aria-label="Conquistas">
            {r.jogo.conquistas.map((c, i) => {
              const info = CONQUISTAS[c] ?? { nome: c, icone: "⭐", descricao: "" };
              return (
                <li
                  key={c}
                  className="flex items-center gap-3 rounded-xl border border-[#c7d2fe] bg-white px-3 py-2 text-left et-sobe"
                  style={{ animationDelay: `${0.6 + i * 0.35}s` }}
                >
                  <span className="text-[26px]" aria-hidden="true">
                    {info.icone}
                  </span>
                  <span>
                    <span className="block text-[14px] font-bold text-slate-900">{info.nome}</span>
                    <span className="block text-[12px] text-slate-500">{info.descricao}</span>
                  </span>
                </li>
              );
            })}
          </ul>
        ) : null}
      </div>
      <button
        type="button"
        onClick={() => setRever((v) => !v)}
        aria-expanded={rever}
        className="mt-4 w-full rounded-xl border border-[var(--border)] px-4 py-3 text-[15px] font-semibold"
      >
        {rever ? "Esconder as questões" : "Rever as questões"}
      </button>
      {rever ? children : null}
    </section>
  );
}

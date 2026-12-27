"use client";

/**
 * fork (EduTrilha): a pausa a cada 3 questões e na metade (spec 20261227-1343, R4): ilustração do momento, pontos
 * subindo, sequência e a posição diante da turma.
 */

import { useEffect, useState } from "react";

import { quizAluno, type PosicaoNoQuiz } from "../api";
import { BarraDaTurma } from "./BarraDaTurma";
import { Ilustracao, momentoDoIntervalo } from "./Ilustracoes";
import { frase } from "./mensagens";
import { NumeroAnimado } from "./NumeroAnimado";

export function Intervalo({
  quizId,
  acertos,
  ultimaDificil,
  pontosAntes,
  numero,
  total,
  continuar,
}: {
  quizId: string;
  acertos: boolean[];
  ultimaDificil: boolean;
  pontosAntes: number;
  numero: number;
  total: number;
  continuar: (pontos: number) => void;
}) {
  const [pos, setPos] = useState<PosicaoNoQuiz | "erro" | null>(null);
  useEffect(() => {
    let vivo = true;
    quizAluno
      .posicao(quizId)
      .then((p) => vivo && setPos(p))
      .catch(() => vivo && setPos("erro"));
    return () => {
      vivo = false;
    };
  }, [quizId]);
  const sequencia = pos && pos !== "erro" ? pos.sequencia : 0;
  const momento = momentoDoIntervalo(acertos, sequencia, ultimaDificil);
  const [texto] = useState(() => frase(momento === "recuperando" ? "intervalo_volta" : "intervalo_bem"));

  return (
    <section
      aria-label="Intervalo"
      className="mt-4 overflow-hidden rounded-2xl border border-[#c7d2fe] bg-gradient-to-b from-[#eef2ff] to-white p-5 text-center et-sobe"
    >
      <p className="text-[12px] font-semibold uppercase tracking-wider text-[#1d4ed8]">
        Estação {numero} de {total}
      </p>
      <Ilustracao momento={momento} className="mt-2" />
      <h2 className="mt-2 text-[20px] font-bold text-slate-900">{texto}</h2>
      {pos === null ? (
        <p className="mt-4 text-slate-500">Contando os pontos…</p>
      ) : pos === "erro" ? null : (
        <>
          <div className="mt-3 flex items-end justify-center gap-6">
            <div>
              <div className="text-[36px] font-extrabold leading-none text-[#1d4ed8]">
                <NumeroAnimado de={pontosAntes} ate={pos.pontos} />
              </div>
              <div className="text-[12px] text-slate-500">pontos</div>
            </div>
            {pos.sequencia >= 2 ? (
              <div>
                <div className="text-[28px] font-bold leading-none text-orange-600">
                  <span className="et-chama">🔥</span>
                  {pos.sequencia}
                </div>
                <div className="text-[12px] text-slate-500">seguidas</div>
              </div>
            ) : null}
          </div>
          <div className="mx-auto mt-4 max-w-sm">
            <BarraDaTurma posicao={pos} anterior={pontosAntes} />
          </div>
        </>
      )}
      <button
        type="button"
        onClick={() => continuar(pos && pos !== "erro" ? pos.pontos : pontosAntes)}
        className="mt-5 w-full rounded-xl bg-[#1d4ed8] px-4 py-3 text-[16px] font-semibold text-white"
      >
        Continuar a viagem →
      </button>
    </section>
  );
}

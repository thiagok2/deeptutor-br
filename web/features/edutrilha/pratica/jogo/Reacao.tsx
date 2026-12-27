"use client";

/**
 * fork (EduTrilha): a reação logo depois de confirmar (spec 20261227-1343, R2 e R3). Acerto: "+N", sequência e
 * confete; difícil: selo dourado com o percentual; erro: frase de ânimo. Some em ~1,8 s ou com um toque.
 */

import { useEffect, useState } from "react";

import type { LanceDoJogo } from "../api";
import { Confete } from "./Confete";
import { frase } from "./mensagens";
import { NumeroAnimado } from "./NumeroAnimado";

export function Reacao({ acertou, lance, fechar }: { acertou: boolean; lance: LanceDoJogo; fechar: () => void }) {
  const [texto] = useState(() => frase(lance.dificil && acertou ? "dificil" : acertou ? (lance.sequencia >= 3 ? "sequencia" : "acerto") : "erro"));
  useEffect(() => {
    const id = setTimeout(fechar, 1800);
    return () => clearTimeout(id);
  }, [fechar]);
  const dificilCerta = acertou && lance.dificil;
  const fonte = lance.dificil?.fonte === "turma" ? "da turma" : "de quem já respondeu";
  const emDez = lance.dificil ? Math.max(0, Math.round(lance.dificil.acerto / 10)) : 0;
  return (
    <>
      {acertou ? <Confete dourado={Boolean(dificilCerta)} /> : null}
      <button
        type="button"
        onClick={fechar}
        aria-live="assertive"
        className={`fixed inset-x-0 top-[18%] z-40 mx-auto w-[min(92%,26rem)] rounded-2xl border-2 p-5 text-center shadow-2xl et-pulo ${
          dificilCerta
            ? "border-amber-400 bg-gradient-to-b from-amber-50 to-white"
            : acertou
              ? "border-emerald-400 bg-gradient-to-b from-emerald-50 to-white"
              : "border-slate-300 bg-white"
        }`}
      >
        {dificilCerta ? (
          <div className="mx-auto mb-2 w-fit rounded-full bg-amber-400 px-3 py-1 text-[12px] font-bold uppercase tracking-wide text-amber-950">
            ⭐ Questão difícil
          </div>
        ) : null}
        <div className={`text-[22px] font-bold ${acertou ? (dificilCerta ? "text-amber-700" : "text-emerald-700") : "text-slate-700"}`}>{texto}</div>
        {acertou ? (
          <div className="mt-1 text-[34px] font-extrabold text-[#1d4ed8]">
            <NumeroAnimado ate={lance.ganhou} prefixo="+" duracao={700} />
          </div>
        ) : null}
        {dificilCerta ? (
          <p className="mt-1 text-[14px] text-amber-900">
            Só {emDez === 0 ? "menos de 1" : emDez} em cada 10 {fonte} acertaram esta!
          </p>
        ) : null}
        {acertou && lance.sequencia >= 2 ? (
          <p className="mt-1 text-[15px] font-semibold text-orange-600">
            <span className="et-chama">🔥</span> {lance.sequencia} seguidas!
          </p>
        ) : null}
        <p className="mt-2 text-[12px] text-slate-500">Total: {lance.total} pontos · toque para continuar</p>
      </button>
    </>
  );
}

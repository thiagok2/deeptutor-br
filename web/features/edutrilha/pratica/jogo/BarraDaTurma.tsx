"use client";

/**
 * fork (EduTrilha): como o aluno está diante da turma (spec 20261227-1343, R5): pontinhos anônimos com os pontos da
 * turma; o do aluno é maior e desliza do lugar anterior para o novo. Nenhum nome.
 */

import { useEffect, useState } from "react";

import type { PosicaoNoQuiz } from "../api";
import { fraseDaPosicao } from "./mensagens";
import { useMovimentoReduzido } from "./useMovimento";

export function BarraDaTurma({ posicao, anterior }: { posicao: PosicaoNoQuiz; anterior?: number }) {
  const reduzido = useMovimentoReduzido();
  const maximo = Math.max(100, ...posicao.turma, posicao.pontos);
  const x = (p: number) => 10 + (280 * p) / maximo;
  const [meuX, setMeuX] = useState(() => x(reduzido || anterior === undefined ? posicao.pontos : anterior));
  useEffect(() => {
    const id = requestAnimationFrame(() => setMeuX(x(posicao.pontos)));
    return () => cancelAnimationFrame(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- só quando os pontos mudam
  }, [posicao.pontos, maximo]);

  // Os outros: a lista da turma sem uma ocorrência dos meus pontos.
  const outros = [...posicao.turma];
  const meu = outros.indexOf(posicao.pontos);
  if (meu >= 0) outros.splice(meu, 1);

  return (
    <figure className="w-full">
      <svg viewBox="0 0 300 54" className="w-full et-anim" role="img" aria-label={fraseDaPosicao(posicao)}>
        <line x1="10" y1="30" x2="290" y2="30" stroke="#cbd5e1" strokeWidth="3" strokeLinecap="round" />
        <text x="10" y="50" fontSize="9" fill="#64748b">0</text>
        <text x="290" y="50" fontSize="9" fill="#64748b" textAnchor="end">{maximo} pts</text>
        {outros.map((p, i) => (
          <circle key={i} data-colega="" cx={x(p)} cy={30 + ((i % 3) - 1) * 5} r="4" fill="#94a3b8" opacity=".75" />
        ))}
        <g style={{ transform: `translateX(${meuX}px)`, transition: reduzido ? "none" : "transform 1s cubic-bezier(.3,1.4,.5,1)" }}>
          <circle data-eu="" cx="0" cy="30" r="9" fill="#1d4ed8" stroke="white" strokeWidth="3" />
          <text x="0" y="13" fontSize="10" fontWeight="700" textAnchor="middle" fill="#1d4ed8">você</text>
        </g>
      </svg>
      <figcaption className="mt-1 text-center text-[14px] font-medium text-slate-700">{fraseDaPosicao(posicao)}</figcaption>
    </figure>
  );
}

"use client";

/**
 * fork (EduTrilha): o cartão "Acompanhamento" da página da turma (spec 20261227-0954, D5): Visão geral, Quizzes e
 * Questões, com o período. Sem IA: tudo é contagem das respostas.
 */

import { useState } from "react";

import { Quizzes } from "./Quizzes";
import { VisaoDasQuestoes } from "./VisaoDasQuestoes";
import { type EstacaoDoAluno, VisaoGeral } from "./VisaoGeral";
import { Cartao, SeletorDePeriodo } from "./visual";

const ABAS = [
  { id: "geral", rotulo: "Visão geral" },
  { id: "quizzes", rotulo: "Quizzes" },
  { id: "questoes", rotulo: "Questões" },
] as const;

/** A sub-aba do acompanhamento (`?ver=` no endereço, spec 20261227-1608, D1). */
export type VerDoAcompanhamento = (typeof ABAS)[number]["id"];

/** Valor do endereço → sub-aba; o que não for conhecido vira a visão geral. */
export function verValido(valor: string | null | undefined): VerDoAcompanhamento {
  return ABAS.find((a) => a.id === valor)?.id ?? "geral";
}

export function Acompanhamento({
  turmaId,
  estacoes,
  ver: aba,
  aoTrocar: setAba,
  abrirNovoQuiz = false,
}: {
  turmaId: string;
  estacoes: EstacaoDoAluno[];
  ver: VerDoAcompanhamento;
  aoTrocar: (ver: VerDoAcompanhamento) => void;
  abrirNovoQuiz?: boolean;
}) {
  const [periodo, setPeriodo] = useState("30");
  return (
    <Cartao
      rotulo="Acompanhamento da prática"
      titulo="Acompanhamento da prática"
      extra={aba !== "quizzes" ? <SeletorDePeriodo valor={periodo} onChange={setPeriodo} /> : null}
    >
      <div role="tablist" aria-label="Visões" className="flex gap-1 border-b border-slate-200 px-4 pt-2">
        {ABAS.map((a) => (
          <button
            key={a.id}
            type="button"
            role="tab"
            aria-selected={aba === a.id}
            onClick={() => setAba(a.id)}
            className={`-mb-px rounded-t-lg border-b-2 px-3 py-1.5 text-[13px] ${
              aba === a.id ? "border-[#2563eb] font-semibold text-[#1d4ed8]" : "border-transparent text-slate-500 hover:text-slate-800"
            }`}
          >
            {a.rotulo}
          </button>
        ))}
      </div>
      {aba === "geral" ? <VisaoGeral turmaId={turmaId} periodo={periodo} estacoes={estacoes} /> : null}
      {aba === "quizzes" ? <Quizzes turmaId={turmaId} abrirNovo={abrirNovoQuiz} /> : null}
      {aba === "questoes" ? <VisaoDasQuestoes turmaId={turmaId} periodo={periodo} /> : null}
    </Cartao>
  );
}

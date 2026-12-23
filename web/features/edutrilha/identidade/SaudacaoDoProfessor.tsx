"use client";

import { useState } from "react";

import { obterEstacoes } from "../contexto-professor";
import { useFicha, type FichaTurma } from "./useFicha";

import { anoPorExtenso } from "../contexto/modelo";
import { useSelecao } from "../contexto/selecao";

/**
 * Fork (EduTrilha): chama o professor pelo primeiro nome e sugere uma atividade para uma das
 * turmas dele, com um conteúdo do ano. Sem chamada ao modelo: turma e conteúdo são sorteados aqui.
 * Sem ficha (ou sem turmas) não aparece nada.
 */
export function SaudacaoDoProfessor({ ativo = true }: { ativo?: boolean }) {
  const dados = useFicha(undefined, ativo);
  const [rodada, setRodada] = useState(0);
  const selecao = useSelecao();
  const turmas = dados?.ficha?.turmas ?? [];
  // Com uma turma escolhida a ideia sai de cena: o professor já decidiu.
  if (selecao.turmaId) return null;
  if (!dados?.ficha || turmas.length === 0) return null;

  const primeiroNome = (dados.ficha.nome || dados.conta.nome).trim().split(/\s+/)[0];
  const turma: FichaTurma = turmas[Math.floor(pseudo(rodada, turmas.length))];
  const doAno = obterEstacoes().filter((e) => e.ano === anoPorExtenso(turma.ano));
  const conteudo = doAno.length ? doAno[Math.floor(pseudo(rodada + 7, doAno.length))] : null;

  return (
    <p className="mt-2 text-center text-[12.5px] text-[var(--muted-foreground)] max-md:hidden">
      {primeiroNome ? `${primeiroNome}, ` : ""}que tal uma atividade para o {turma.nome}
      {conteudo ? ` sobre ${conteudo.titulo.toLowerCase()}` : ""}?{" "}
      <button type="button" onClick={() => setRodada((r) => r + 1)} className="underline underline-offset-2">
        Outra ideia
      </button>
    </p>
  );
}

/** Sorteio estável por rodada (sem `Math.random` no render, que quebraria a hidratação). */
function pseudo(rodada: number, limite: number): number {
  const x = Math.sin((rodada + 1) * 9301 + 49297) * 233280;
  return (x - Math.floor(x)) * limite;
}

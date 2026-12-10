"use client";

import { useState } from "react";

import { obterEstacoes } from "../contexto-professor";
import { useFicha, type FichaTurma } from "./useFicha";

/** "5" → "5º ano" (como `contexto-professor` escreve o ano). */
const anoPorExtenso = (ano: string) => (ano ? `${ano}º ano` : "");

/**
 * Fork (EduTrilha): chama o professor pelo primeiro nome e sugere uma atividade para uma das
 * turmas dele, com um conteúdo do ano. Sem chamada ao modelo: turma e conteúdo são sorteados aqui.
 * Sem ficha (ou sem turmas) não aparece nada.
 */
export function SaudacaoDoProfessor({ ativo = true }: { ativo?: boolean }) {
  const dados = useFicha(undefined, ativo);
  const [rodada, setRodada] = useState(0);
  const turmas = dados?.ficha?.turmas ?? [];
  if (!dados?.ficha || turmas.length === 0) return null;

  const primeiroNome = (dados.ficha.nome || dados.conta.nome).trim().split(/\s+/)[0];
  const turma: FichaTurma = turmas[Math.floor(pseudo(rodada, turmas.length))];
  const doAno = obterEstacoes().filter((e) => e.ano === anoPorExtenso(turma.ano));
  const conteudo = doAno.length ? doAno[Math.floor(pseudo(rodada + 7, doAno.length))] : null;

  return (
    <p className="mt-3 text-center text-[15px] text-[var(--muted-foreground)]">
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

"use client";

/**
 * fork (EduTrilha): o parceiro de normas da rede (spec 20261226-1810, R12, D10). Um especialista em educação e nas
 * normas do Conselho da rede, para o professor e o gestor dela. O link só pede: o turno vai com
 * `edutrilha_modo = "normas"` e o servidor escolhe o parceiro da rede da pessoa (nunca o navegador).
 */

import { Scale } from "lucide-react";

import { limparSelecao } from "../contexto/selecao";
import { definirModoDoGestor } from "../gestor/meuParceiro";
import { usePapel } from "./usePapel";
import { BotaoVoltarAoInicio } from "./VoltarAoInicio";

export const ROTULO_DAS_NORMAS = "Normas e regras da rede";

/** Abre a conversa com o parceiro de normas: sem turma, sem estação. */
export function abrirNormas(): void {
  limparSelecao();
  definirModoDoGestor("normas");
}

/** O link, na home do professor e na do gestor, só quando a rede tem parceiro de normas. */
export function LinkDasNormas() {
  const papel = usePapel();
  if (!papel.normas || papel.emNormas) return null;
  return (
    <button
      type="button"
      onClick={abrirNormas}
      className="mx-auto mt-3 inline-flex items-center gap-2 rounded-full border border-[#1e3a8a]/25 bg-white px-4 py-1.5 text-[13px] font-medium text-[#1e3a8a] transition hover:bg-[#1e3a8a]/[0.06] dark:bg-transparent dark:text-[#93b4ff]"
    >
      <Scale size={14} strokeWidth={2} aria-hidden="true" />
      {ROTULO_DAS_NORMAS}
    </button>
  );
}

/**
 * O acesso às normas na home do professor (e do gestor no modo professor), spec 20261226-2350, D1. Discreto desde
 * 27/12 (pedido do Thiago): não é de uso diário, então é um link pequeno, sem cartão, e só no primeiro nível da home
 * (antes de escolher a turma). Mesma regra do link: só quando a rede tem parceiro de normas.
 */
export function CartaoDasNormas({ className = "" }: { className?: string }) {
  const papel = usePapel();
  if (!papel.normas || papel.emNormas) return null;
  return (
    <button
      type="button"
      aria-label={ROTULO_DAS_NORMAS}
      onClick={abrirNormas}
      title="Faltas, conselho de classe, disciplina, ECA, casos de bullying e violência."
      className={`inline-flex w-fit items-center gap-1.5 self-start rounded-md px-1 py-0.5 text-[13px] text-[var(--muted-foreground)] transition hover:text-[#1e3a8a] hover:underline dark:hover:text-[#93b4ff] ${className}`}
    >
      <Scale size={14} strokeWidth={1.9} aria-hidden="true" />
      {ROTULO_DAS_NORMAS}
    </button>
  );
}

/** Na home, com a conversa de normas escolhida: com quem se fala e como voltar. */
export function NormasNaHome() {
  const papel = usePapel();
  if (!papel.emNormas) return null;
  return (
    <section
      aria-label={ROTULO_DAS_NORMAS}
      className="mx-auto mt-4 flex w-full max-w-[640px] flex-col items-center gap-1.5 rounded-2xl border border-[var(--border)] bg-[var(--card)] px-5 py-4 text-center"
    >
      <p className="text-xs font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]">Você conversa sobre</p>
      <h2 className="text-lg font-semibold text-[var(--foreground)]">{ROTULO_DAS_NORMAS}</h2>
      <p className="text-[13.5px] text-[var(--muted-foreground)]">
        Resoluções do Conselho, regras da rede e da educação básica, com a fonte de cada resposta.
      </p>
      <BotaoVoltarAoInicio />
    </section>
  );
}

/** O selo na conversa em andamento. */
export function SeloDasNormas() {
  const papel = usePapel();
  if (!papel.emNormas) return null;
  return (
    <div className="mb-3 mt-2 flex items-center justify-center gap-1 px-4">
      <span className="inline-flex items-center gap-1.5 rounded-full border border-[var(--border)] bg-[var(--muted)] px-3 py-1 text-[12px] text-[var(--foreground)]">
        <Scale size={12} aria-hidden="true" />
        Conversando sobre: {ROTULO_DAS_NORMAS}
      </span>
      <BotaoVoltarAoInicio />
    </div>
  );
}

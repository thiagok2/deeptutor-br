"use client";

import { RotateCcw } from "lucide-react";

import { limparSelecao } from "../contexto/selecao";
import { definirModoDoGestor } from "../gestor/meuParceiro";

/**
 * "Voltar ao início" (spec 20261226-1810, R4): limpa escola, turma e estação e tira o pedido de modo (professor ou
 * normas). O gestor volta ao modo gestor; o docente, à tela de sempre.
 */
export function voltarAoInicio(): void {
  limparSelecao();
  definirModoDoGestor("gestor");
}

export function BotaoVoltarAoInicio() {
  return (
    <button
      type="button"
      onClick={voltarAoInicio}
      className="inline-flex items-center gap-1.5 self-center rounded-full px-3 py-1 text-[12.5px] font-medium text-[#1e3a8a] underline-offset-2 transition hover:bg-[#1e3a8a]/[0.07] hover:underline dark:text-[#93b4ff]"
    >
      <RotateCcw size={13} strokeWidth={2} aria-hidden="true" />
      Voltar ao início
    </button>
  );
}

"use client";

/**
 * fork (EduTrilha): a espera do parceiro do gestor
 * (specs/20261222-2346-ajustes-tela-do-chat, requisito 2).
 *
 * O parceiro do gestor responde com um modelo maior e confere cada número na
 * base antes de a resposta sair, então leva de 10 a 40 s. Enquanto nenhum texto
 * da resposta chegou, a tela mostra o livro folheando e uma frase que troca a
 * cada poucos segundos, para o gestor saber que não travou. Quem pediu menos
 * movimento vê o livro parado (regra do `livro.css`) e as frases.
 */

import { useEffect, useState } from "react";

import type { StreamEvent } from "@/features/chat/model/protocol";

import { LivroCarregando } from "./brand/LivroCarregando";

export const FRASES_DO_GESTOR = [
  "O parceiro do gestor pensa com calma: está lendo a base da sua rede…",
  "Separando os números que respondem à sua pergunta…",
  "Conferindo cada número na base antes de te mostrar…",
  "Montando a resposta com o link do Observatório…",
];

const TROCA_MS = 4500;
const PREFIXO = "parceiro-do-gestor-";

/** A mensagem consulta (ou foi entregue a) um parceiro do gestor? */
export function respondidaPeloGestor(events: readonly StreamEvent[] | undefined): boolean {
  for (const event of events ?? []) {
    const meta = (event.metadata ?? {}) as Record<string, unknown>;
    for (const chave of ["partner_id", "delegate_id"]) {
      const valor = meta[chave];
      if (typeof valor === "string" && valor.startsWith(PREFIXO)) return true;
    }
    const nome = meta.subagent_name ?? meta.delegate_name;
    if (typeof nome === "string" && nome.startsWith("Parceiro do Gestor")) return true;
  }
  return false;
}

export function EsperaDoGestor() {
  const [i, setI] = useState(0);
  useEffect(() => {
    const id = window.setInterval(() => setI((n) => (n + 1) % FRASES_DO_GESTOR.length), TROCA_MS);
    return () => window.clearInterval(id);
  }, []);
  return (
    <div className="my-4 flex items-center gap-4" data-testid="espera-do-gestor">
      <LivroCarregando className="w-28 shrink-0" />
      <p role="status" aria-live="polite" className="text-sm text-[var(--muted-foreground)]">
        {FRASES_DO_GESTOR[i]}
      </p>
    </div>
  );
}

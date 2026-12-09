"use client";

/**
 * A tela entre o login e o Tutor: o livro folheando enquanto o ambiente do
 * professor é aberto — turmas, estudantes, o contexto todo.
 *
 * ATENÇÃO: por enquanto o tempo é de apresentação. Os dados de turmas e
 * estudantes ainda não chegam ao Tutor (vêm com a integração, spec própria);
 * a tela segura `DURACAO_MS` para dar a ideia do que vem, e o `onPronto`
 * navega. O texto não afirma números, só o que está sendo aberto.
 */

import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import { LivroCarregando } from "./brand/LivroCarregando";

/** Um passo por compasso do livro (1,5 s), depois da abertura da capa. */
export const PASSO_MS = 1500;
export const DURACAO_MS = 4800;
/** Quem pediu menos movimento não espera o livro: só o tempo de ler. */
export const DURACAO_REDUZIDA_MS = 1800;

const PASSOS = [
  "Opening your workspace",
  "Gathering your classes",
  "Preparing your students",
  "Almost ready",
];

function prefereMenosMovimento(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof window.matchMedia === "function" &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
}

export function EntrandoNoAmbiente({
  nome,
  onPronto,
}: {
  nome?: string;
  onPronto: () => void;
}) {
  const { t } = useTranslation();
  const [passo, setPasso] = useState(0);

  useEffect(() => {
    const total = prefereMenosMovimento() ? DURACAO_REDUZIDA_MS : DURACAO_MS;
    const passos = prefereMenosMovimento()
      ? []
      : PASSOS.slice(1).map((_, i) =>
          setTimeout(() => setPasso(i + 1), (i + 1) * PASSO_MS + 300),
        );
    const fim = setTimeout(onPronto, total);
    return () => {
      passos.forEach(clearTimeout);
      clearTimeout(fim);
    };
  }, [onPronto]);

  return (
    <div className="flex w-full flex-col items-center gap-10 px-6 text-center">
      <LivroCarregando />
      <div role="status" aria-live="polite" className="space-y-1">
        {nome ? (
          <p className="text-sm text-white/70">
            {t("Welcome, {{name}}", { name: nome })}
          </p>
        ) : null}
        <p className="text-lg font-semibold text-white">{t(PASSOS[passo])}…</p>
      </div>
    </div>
  );
}

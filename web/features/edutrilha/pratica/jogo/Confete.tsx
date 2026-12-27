"use client";

/** fork (EduTrilha): confete em CSS puro (~40 peças), cores da marca. Não aparece com movimento reduzido (R8.1). */

import { useMovimentoReduzido } from "./useMovimento";

const CORES = ["#1d4ed8", "#10b981", "#f59e0b", "#3b82f6", "#34d399", "#fbbf24"];

export function Confete({ pecas = 40, dourado = false }: { pecas?: number; dourado?: boolean }) {
  const reduzido = useMovimentoReduzido();
  if (reduzido) return null;
  return (
    <div aria-hidden="true" data-testid="confete" className="pointer-events-none fixed inset-0 z-50 overflow-hidden">
      {Array.from({ length: pecas }, (_, i) => {
        // Posições determinísticas pelo índice (sem Math.random na renderização).
        const x = (i * 37) % 100;
        const atraso = ((i * 53) % 40) / 100;
        const duracao = 1.4 + ((i * 29) % 60) / 100;
        const cor = dourado && i % 2 === 0 ? "#f59e0b" : CORES[i % CORES.length];
        const largura = 6 + (i % 3) * 2;
        return (
          <span
            key={i}
            style={
              {
                position: "absolute",
                top: 0,
                left: `${x}%`,
                width: largura,
                height: largura * (i % 2 ? 1.6 : 1),
                background: cor,
                borderRadius: i % 4 === 0 ? "50%" : 2,
                animation: `et-confete ${duracao}s ${atraso}s cubic-bezier(.25,.6,.4,1) forwards`,
                "--dx": `${((i * 17) % 120) - 60}px`,
                "--giro": `${360 + ((i * 47) % 540)}deg`,
              } as React.CSSProperties
            }
          />
        );
      })}
    </div>
  );
}

"use client";

/** fork (EduTrilha): número que conta de `de` até `ate` (pontos subindo). Com movimento reduzido, mostra o final. */

import { useEffect, useState } from "react";

import { useMovimentoReduzido } from "./useMovimento";

export function NumeroAnimado({ de = 0, ate, duracao = 900, prefixo = "" }: { de?: number; ate: number; duracao?: number; prefixo?: string }) {
  const reduzido = useMovimentoReduzido();
  const [valor, setValor] = useState(reduzido ? ate : de);
  useEffect(() => {
    if (reduzido) {
      const id = requestAnimationFrame(() => setValor(ate));
      return () => cancelAnimationFrame(id);
    }
    let quadro = 0;
    const comeco = performance.now();
    const passo = (agora: number) => {
      const t = Math.min(1, (agora - comeco) / duracao);
      const suave = 1 - Math.pow(1 - t, 3);
      setValor(Math.round(de + (ate - de) * suave));
      if (t < 1) quadro = requestAnimationFrame(passo);
    };
    quadro = requestAnimationFrame(passo);
    return () => cancelAnimationFrame(quadro);
  }, [de, ate, duracao, reduzido]);
  return (
    <span className="tabular-nums" aria-label={`${prefixo}${ate}`}>
      {prefixo}
      {valor}
    </span>
  );
}

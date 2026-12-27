"use client";

/**
 * fork (EduTrilha): efeitos curtos gerados com Web Audio, sem arquivo (spec 20261227-1343, R8.2). Começa desligado; a
 * escolha fica no aparelho (`localStorage`).
 */

import { useCallback, useSyncExternalStore } from "react";

export const CHAVE_DO_SOM = "et_quiz_som";
export type Efeito = "acerto" | "dificil" | "erro" | "fim";

const NOTAS: Record<Efeito, number[]> = {
  acerto: [660, 880],
  dificil: [660, 880, 1175],
  erro: [330, 262],
  fim: [523, 659, 784, 1047],
};

let contexto: AudioContext | null = null;
const ouvintes = new Set<() => void>();

function ligado(): boolean {
  try {
    return typeof localStorage !== "undefined" && localStorage.getItem(CHAVE_DO_SOM) === "1";
  } catch {
    return false;
  }
}

export function tocar(efeito: Efeito): void {
  if (!ligado() || typeof window === "undefined") return;
  const Ctx = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
  if (!Ctx) return;
  try {
    contexto ??= new Ctx();
    const inicio = contexto.currentTime;
    NOTAS[efeito].forEach((freq, i) => {
      const osc = contexto!.createOscillator();
      const volume = contexto!.createGain();
      osc.type = efeito === "erro" ? "triangle" : "sine";
      osc.frequency.value = freq;
      const t = inicio + i * 0.11;
      volume.gain.setValueAtTime(0.0001, t);
      volume.gain.exponentialRampToValueAtTime(0.18, t + 0.02);
      volume.gain.exponentialRampToValueAtTime(0.0001, t + 0.18);
      osc.connect(volume).connect(contexto!.destination);
      osc.start(t);
      osc.stop(t + 0.2);
    });
  } catch {
    /* sem som neste aparelho */
  }
}

function assinar(avisar: () => void) {
  ouvintes.add(avisar);
  return () => ouvintes.delete(avisar);
}

export function useSom(): [boolean, () => void] {
  const atual = useSyncExternalStore(assinar, ligado, () => false);
  const alternar = useCallback(() => {
    try {
      localStorage.setItem(CHAVE_DO_SOM, ligado() ? "0" : "1");
    } catch {
      /* sem armazenamento */
    }
    ouvintes.forEach((f) => f());
  }, []);
  return [atual, alternar];
}

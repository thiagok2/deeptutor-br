/**
 * Fork (EduTrilha): uma cor por ano, para a estante (specs/20270102-1141-livros-do-5ano-e-livretos, 16a).
 * São as mesmas de `CORES_DO_ANO` em `deeptutor/edutrilha/livros/capa.py`, que colore a capa gerada.
 */
export const COR_DO_ANO: Record<string, string> = {
  "1": "#a16207",
  "2": "#c2410c",
  "3": "#be185d",
  "4": "#7e22ce",
  "5": "#15803d",
  "6": "#0f766e",
  "7": "#b91c1c",
  "8": "#4d7c0f",
  "9": "#1d4ed8",
};

/** A cor do ano ("3º", "3" ou "3º EF"); undefined quando não há ano do fundamental. */
export function corDoAno(ano?: string | null): string | undefined {
  const numero = /\d+/.exec(ano ?? "")?.[0];
  return numero ? COR_DO_ANO[numero] : undefined;
}

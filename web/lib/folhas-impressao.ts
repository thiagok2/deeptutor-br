// EduTrilha: separa, na resposta do especialista, a "Folha do aluno" e a
// "Folha do professor" (títulos padronizados pela alma) para imprimir cada uma.

export type TipoFolha = "aluno" | "professor";

export interface Folha {
  tipo: TipoFolha;
  titulo: string;
  conteudo: string;
}

export const CHAVE_IMPRESSAO = "edutrilha:imprimir";

const TITULO = /^(#{1,4})\s*(?:\*\*)?\s*folha\s+(?:do|da)\s+(aluno|professor|professora)\b.*$/i;

/** Devolve as folhas encontradas (0, 1 ou 2). Cada folha vai do seu título até o próximo título do mesmo nível ou superior. */
export function extrairFolhas(markdown: string): Folha[] {
  const linhas = markdown.split("\n");
  const folhas: Folha[] = [];
  for (let i = 0; i < linhas.length; i += 1) {
    const m = TITULO.exec(linhas[i].trim());
    if (!m) continue;
    const nivel = m[1].length;
    let fim = linhas.length;
    for (let j = i + 1; j < linhas.length; j += 1) {
      const h = /^(#{1,6})\s/.exec(linhas[j]);
      if (h && h[1].length <= nivel) {
        fim = j;
        break;
      }
    }
    const tipo: TipoFolha = m[2].toLowerCase() === "aluno" ? "aluno" : "professor";
    if (folhas.some((f) => f.tipo === tipo)) continue;
    folhas.push({
      tipo,
      titulo: linhas[i].replace(/^#+\s*/, "").replace(/\*\*/g, "").trim(),
      conteudo: linhas.slice(i + 1, fim).join("\n").trim(),
    });
  }
  return folhas;
}

export function abrirImpressao(folha: Folha): void {
  try {
    localStorage.setItem(CHAVE_IMPRESSAO, JSON.stringify(folha));
  } catch {
    return;
  }
  window.open("/imprimir", "_blank");
}

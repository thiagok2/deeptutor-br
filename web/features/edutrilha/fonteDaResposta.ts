/**
 * Fork (EduTrilha): a linha final "Fonte: arquivo.md, ..." das respostas (os parceiros terminam assim) sai do corpo
 * do texto e aparece em letra menor e sem serifa, com menos destaque (pedido de 24/12).
 */

const FONTE_NO_FIM = /(?:^|\n)[ \t]*(?:[>*_-]+[ \t]*)*Fontes?[ \t]*(?:\*\*|__|\*|_)?[ \t]*:[\s\S]*$/i;

export function separarFonte(texto: string): { corpo: string; fonte: string | null } {
  const achado = FONTE_NO_FIM.exec(texto);
  if (!achado) return { corpo: texto, fonte: null };
  const bloco = achado[0];
  // Só a linha final curta: um "Fonte:" no meio de um texto longo continua no texto.
  if (bloco.length > 600 || /\n[ \t]*\n[ \t]*\S/.test(bloco.trim())) return { corpo: texto, fonte: null };
  const fonte = bloco
    .replace(/[*_`>]/g, "")
    .replace(/\s+/g, " ")
    .trim();
  return { corpo: texto.slice(0, achado.index).trimEnd(), fonte };
}

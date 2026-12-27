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

export type PedacoDaFonte = { texto: string } | { arquivo: string; href: string };

/**
 * A linha da fonte em pedaços: nome de arquivo com página vira link para `/fontes/<nome>`; o resto fica texto
 * (spec 20261224-0154-fontes-rastreaveis, R3). Desde a spec 20261226-2359, `temPagina` aceita todo `.md` (a página
 * revisada ou a lida na hora pelo servidor).
 */
export function pedacosDaFonte(fonte: string, temPagina: (arquivo: string) => boolean): PedacoDaFonte[] {
  const pedacos: PedacoDaFonte[] = [];
  let resto = "";
  let ultimo = 0;
  for (const m of fonte.matchAll(/[\w.-]+\.md\b/g)) {
    const arquivo = m[0];
    if (!temPagina(arquivo)) continue;
    resto += fonte.slice(ultimo, m.index);
    if (resto) pedacos.push({ texto: resto });
    resto = "";
    pedacos.push({ arquivo, href: `/fontes/${arquivo.replace(/\.md$/, "")}` });
    ultimo = m.index + arquivo.length;
  }
  resto += fonte.slice(ultimo);
  if (resto) pedacos.push({ texto: resto });
  return pedacos;
}

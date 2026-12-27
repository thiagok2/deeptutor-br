/**
 * Fork (EduTrilha): as páginas das fontes do parceiro do gestor (spec 20261224-0154-fontes-rastreaveis).
 * Os dados são gerados por `specs/20261224-0154-fontes-rastreaveis/gerar_fontes.py` em `./geradas/`; aqui só se lê.
 */
import indice from "./geradas/indice.json";

export interface PaginaDaFonte {
  arquivo: string;
  titulo: string;
  titulo_original: string;
  apresentacao: string;
  origem: string;
  corpo: string;
  observatorio: string | null;
  atualizado_em: string | null;
  situacao: "ok" | "sem anotação" | "anotação velha" | "sem revisão";
}

const INDICE = indice as Record<string, string>;

/** Nome do arquivo sem `.md`, como vai no endereço `/fontes/<nome>`. */
export const nomeDaPagina = (arquivo: string) => arquivo.replace(/\.md$/, "");

/** O arquivo tem página revisada (estática, do piloto de Maceió)? */
export const temPaginaEstatica = (arquivo: string) => Object.prototype.hasOwnProperty.call(INDICE, arquivo);

/**
 * O arquivo citado tem página? Desde a spec 20261226-2359, todo `.md` da base tem: a revisada (estática) ou a lida na
 * hora pelo servidor (`/api/edutrilha/fontes/<arquivo>`). Só nome de arquivo simples, sem caminho.
 */
export const temPagina = (arquivo: string) => /^[\w.-]+\.md$/.test(arquivo);

export const arquivosComPagina = () => Object.keys(INDICE);

export const tituloDaFonte = (arquivo: string): string | undefined => INDICE[arquivo];

/** "2026-12-20" → "20/12/2026". */
export function dataLegivel(iso: string | null): string {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso) : null;
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "";
}

export interface ItemDoIndice {
  titulo: string;
  id: string;
  filhos: { titulo: string; id: string }[];
}

/** Mesmo `id` que o MarkdownRenderer põe nos títulos (`markdownHeadingId`), para o índice achar a seção. */
export const idDoTitulo = (titulo: string) =>
  titulo
    .toLowerCase()
    .replace(/[^\w\s-]/g, "")
    .replace(/\s+/g, "-");

const semMarcacao = (t: string) =>
  t
    .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/[*_`]/g, "")
    .trim();

/**
 * Índice da página: as seções `##` com as `###` de dentro. Se todas as seções começam com o mesmo "Lugar: ", o
 * prefixo sai do rótulo (o título da página já diz o lugar).
 */
export function indiceDaPagina(corpo: string): ItemDoIndice[] {
  const itens: ItemDoIndice[] = [];
  let emCodigo = false;
  for (const linha of corpo.split("\n")) {
    if (/^\s*(```|~~~)/.test(linha)) emCodigo = !emCodigo;
    if (emCodigo) continue;
    const m = /^(#{2,3})\s+(.+?)\s*#*\s*$/.exec(linha);
    if (!m) continue;
    const titulo = semMarcacao(m[2]);
    const id = idDoTitulo(titulo);
    if (!id) continue;
    if (m[1] === "##") itens.push({ titulo, id, filhos: [] });
    else if (itens.length) itens[itens.length - 1].filhos.push({ titulo, id });
    else itens.push({ titulo, id, filhos: [] });
  }
  const prefixo = /^([^:]{2,40}): /.exec(itens[0]?.titulo ?? "")?.[0];
  if (prefixo && itens.length > 1 && itens.every((i) => i.titulo.startsWith(prefixo))) {
    for (const i of itens) i.titulo = i.titulo.slice(prefixo.length);
  }
  return itens;
}

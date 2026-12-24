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
  situacao: "ok" | "sem anotação" | "anotação velha";
}

const INDICE = indice as Record<string, string>;

/** Nome do arquivo sem `.md`, como vai no endereço `/fontes/<nome>`. */
export const nomeDaPagina = (arquivo: string) => arquivo.replace(/\.md$/, "");

/** O arquivo citado tem página? */
export const temPagina = (arquivo: string) => Object.prototype.hasOwnProperty.call(INDICE, arquivo);

export const arquivosComPagina = () => Object.keys(INDICE);

export const tituloDaFonte = (arquivo: string): string | undefined => INDICE[arquivo];

/** "2026-12-20" → "20/12/2026". */
export function dataLegivel(iso: string | null): string {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso) : null;
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "";
}

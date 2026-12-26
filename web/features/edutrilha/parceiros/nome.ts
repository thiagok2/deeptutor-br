/**
 * Nome curto, iniciais e grupo de um parceiro (spec 20261226-1738, D1).
 *
 * "Parceiro do Gestor · Traipu" aparece como "Traipu" nas telas compactas e
 * "Tr" na bolinha. O nome salvo não muda; só a exibição.
 */

const SEPARADOR = " · ";
const LIGACOES = new Set(["a", "as", "o", "os", "da", "das", "de", "do", "dos", "e"]);

export function nomeCurto(nome: string): string {
  const limpo = (nome || "").trim();
  const posicao = limpo.lastIndexOf(SEPARADOR);
  if (posicao < 0) return limpo;
  const resto = limpo.slice(posicao + SEPARADOR.length).trim();
  return resto || limpo;
}

export function iniciais(nome: string): string {
  const limpo = (nome || "").trim();
  if (!limpo) return "?";
  const palavras = limpo
    .split(/\s+/)
    .filter((palavra) => !LIGACOES.has(palavra.toLocaleLowerCase("pt-BR")));
  if (palavras.length >= 2) {
    return (palavras[0].charAt(0) + palavras[1].charAt(0)).toLocaleUpperCase("pt-BR");
  }
  const unica = palavras[0] ?? limpo;
  return unica.charAt(0).toLocaleUpperCase("pt-BR") + unica.slice(1, 2).toLocaleLowerCase("pt-BR");
}

export type GrupoDoParceiro = "gestor" | "professor";

export function grupoDoParceiro(parceiro: { name: string }): GrupoDoParceiro {
  return (parceiro.name || "").trim().toLocaleLowerCase("pt-BR").startsWith("parceiro do gestor")
    ? "gestor"
    : "professor";
}

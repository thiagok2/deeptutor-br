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

/**
 * Índice de cor estável a partir do nome curto: parece sorteado, mas cada parceiro mantém sempre a mesma cor
 * (pedido de 26/12). Só vale para parceiro sem cor escolhida.
 */
export function indiceDeCor(nome: string, total: number): number {
  const texto = nomeCurto(nome).toLocaleLowerCase("pt-BR");
  let h = 2166136261;
  for (let i = 0; i < texto.length; i++) {
    h ^= texto.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  // Mistura final: nomes parecidos ("São José…", "São Sebastião") caem em cores diferentes.
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return total > 0 ? (h >>> 0) % total : 0;
}

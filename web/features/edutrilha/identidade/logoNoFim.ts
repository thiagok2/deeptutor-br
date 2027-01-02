/**
 * fork (EduTrilha): o logo do topo fica no centro da linha e, quando o nome à esquerda (livro, conversa, documento) é
 * grande e chegaria nele, vai para o fim da linha, antes do nome da pessoa (pedido de 02/01). A linha recebe
 * `data-logo="fim"` e o `theme.css` (.et-topo-linha) faz o resto.
 */

const FOLGA = 16;

/** O nome, inteiro, chega no logo centralizado? Medidas em px, na mesma origem. */
export function nomeChegaNoLogo(fimDoNome: number, centroDaLinha: number, larguraDoLogo: number): boolean {
  return fimDoNome + FOLGA > centroDaLinha - larguraDoLogo / 2;
}

/** Onde o nome terminaria sem reticências: a borda de hoje mais o que foi cortado (menus abertos não contam). */
function fimDoNomeInteiro(linha: HTMLElement): number | null {
  const instancia = linha.querySelector<HTMLElement>(".dt-page-bar-instance");
  if (!instancia || !instancia.childElementCount) return null;
  let fim = instancia.getBoundingClientRect().right;
  let cortado = 0;
  for (const no of instancia.querySelectorAll<HTMLElement>("*")) {
    if (no.closest(".dt-popover")) continue;
    fim = Math.max(fim, no.getBoundingClientRect().right);
    if (getComputedStyle(no).textOverflow === "ellipsis") cortado = Math.max(cortado, no.scrollWidth - no.clientWidth);
  }
  const meta = linha.querySelector<HTMLElement>(".dt-page-bar-meta");
  return fim + cortado + (meta?.offsetWidth ?? 0);
}

/** Acompanha a linha do logo; devolve a limpeza. */
export function acompanharLogo(logo: HTMLElement): (() => void) | undefined {
  const linha = logo.closest<HTMLElement>(".et-topo-linha");
  if (!linha || typeof ResizeObserver === "undefined") return undefined;
  const medir = () => {
    const fim = fimDoNomeInteiro(linha);
    const caixa = linha.getBoundingClientRect();
    if (fim !== null && nomeChegaNoLogo(fim, caixa.left + caixa.width / 2, logo.offsetWidth)) linha.dataset.logo = "fim";
    else delete linha.dataset.logo;
  };
  medir();
  const tamanho = new ResizeObserver(medir);
  tamanho.observe(linha);
  // O nome chega depois da página e muda sem mudar o tamanho da linha.
  const conteudo = new MutationObserver(medir);
  conteudo.observe(linha, { childList: true, subtree: true, characterData: true });
  return () => {
    tamanho.disconnect();
    conteudo.disconnect();
    delete linha.dataset.logo;
  };
}

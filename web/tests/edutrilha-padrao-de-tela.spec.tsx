/** O padrão único de tela (specs/20261231-1253-ajustes-de-layout-e-ux, D3): folha, títulos, cabeçalho e dica. */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { CabecalhoDaPagina, Etiqueta } from "@/features/edutrilha/brand/CabecalhoDaPagina";
import { Dica } from "@/features/edutrilha/brand/Dica";
import { PAINEL_DA_PAGINA } from "@/features/edutrilha/brand/painel";
import {
  ETIQUETA,
  FOLHA_DA_PAGINA,
  TITULO_DA_PAGINA,
  TITULO_DA_SECAO,
  TITULO_DO_CARTAO,
} from "@/features/edutrilha/brand/tela";

afterEach(cleanup);

/** O maior tamanho de fonte (px) que a classe pede, em qualquer largura. */
const maiorFonte = (classes: string) => Math.max(...[...classes.matchAll(/text-\[(\d+(?:\.\d+)?)px\]/g)].map((m) => Number(m[1])));
const menorFonte = (classes: string) => Math.min(...[...classes.matchAll(/text-\[(\d+(?:\.\d+)?)px\]/g)].map((m) => Number(m[1])));

describe("padrão de tela", () => {
  it("a escala desce um degrau de cada vez: página > seção > cartão > etiqueta", () => {
    expect(maiorFonte(TITULO_DA_PAGINA)).toBe(30);
    expect(menorFonte(TITULO_DA_PAGINA)).toBe(22);
    expect(maiorFonte(TITULO_DA_PAGINA)).toBeGreaterThan(maiorFonte(TITULO_DA_SECAO));
    expect(maiorFonte(TITULO_DA_SECAO)).toBeGreaterThan(maiorFonte(TITULO_DO_CARTAO));
    expect(maiorFonte(TITULO_DO_CARTAO)).toBeGreaterThan(maiorFonte(ETIQUETA));
  });

  it("a folha antiga é a folha do padrão, com folga menor no celular", () => {
    expect(PAINEL_DA_PAGINA).toBe(FOLHA_DA_PAGINA);
    expect(FOLHA_DA_PAGINA).toContain("w-[calc(100%-1rem)]");
    expect(FOLHA_DA_PAGINA).toContain(" p-4 ");
    expect(FOLHA_DA_PAGINA).toContain("lg:p-8");
  });

  it("o cabeçalho tem um h1 com o título e as etiquetas ao lado", () => {
    render(
      <CabecalhoDaPagina
        titulo="Painel"
        etiquetas={
          <>
            <Etiqueta destaque>Rede Municipal de Maceió</Etiqueta>
            <Etiqueta>últimos 7 dias</Etiqueta>
          </>
        }
        acoes={<button type="button">Ação</button>}
      />,
    );
    const titulo = screen.getByRole("heading", { level: 1, name: "Painel" });
    expect(titulo.className).toBe(TITULO_DA_PAGINA);
    expect(screen.getByText("Rede Municipal de Maceió").className).toBe(ETIQUETA);
    expect(screen.getByText("últimos 7 dias").className).not.toBe(ETIQUETA);
    expect(screen.getByRole("button", { name: "Ação" })).toBeTruthy();
  });
});

describe("dica do i", () => {
  const montar = () =>
    render(
      <Dica rotulo="Mais sobre Leitura imersiva">
        <ul>
          <li>Ler uma resolução do PDDE</li>
        </ul>
      </Dica>,
    );

  it("fechada no começo; o toque ou clique abre e fixa, e outro toque fecha", () => {
    montar();
    const botao = screen.getByRole("button", { name: "Mais sobre Leitura imersiva" });
    expect(document.querySelector('[data-et="dica"]')).toBeNull();
    fireEvent.click(botao);
    const dica = (document.querySelector('[data-et="dica"]') as HTMLElement);
    expect(dica.textContent).toContain("Ler uma resolução do PDDE");
    expect(botao.getAttribute("aria-describedby")).toBe(dica.id);
    expect(botao.getAttribute("aria-expanded")).toBe("true");
    fireEvent.click(botao);
    expect(document.querySelector('[data-et="dica"]')).toBeNull();
  });

  it("o mouse por cima abre e, ao sair, fecha (se não foi fixada)", () => {
    montar();
    const botao = screen.getByRole("button", { name: "Mais sobre Leitura imersiva" });
    fireEvent.pointerEnter(botao, { pointerType: "mouse" });
    expect((document.querySelector('[data-et="dica"]') as HTMLElement)).toBeTruthy();
    fireEvent.pointerLeave(botao, { pointerType: "mouse" });
    expect(document.querySelector('[data-et="dica"]')).toBeNull();
  });

  it("o foco do teclado abre; Esc fecha", () => {
    montar();
    const botao = screen.getByRole("button", { name: "Mais sobre Leitura imersiva" });
    act(() => botao.focus());
    expect((document.querySelector('[data-et="dica"]') as HTMLElement)).toBeTruthy();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(document.querySelector('[data-et="dica"]')).toBeNull();
  });

  it("tocar fora fecha a dica fixada", () => {
    render(
      <>
        <Dica rotulo="Mais sobre Livros">Os livros da equipe.</Dica>
        <p>fora</p>
      </>,
    );
    fireEvent.click(screen.getByRole("button", { name: "Mais sobre Livros" }));
    expect((document.querySelector('[data-et="dica"]') as HTMLElement)).toBeTruthy();
    fireEvent.pointerDown(screen.getByText("fora"));
    expect(document.querySelector('[data-et="dica"]')).toBeNull();
  });
});

describe("posição do i", () => {
  it("com posição pedida, não mistura relative e absolute (o relative venceria e o i cairia para fora do canto)", () => {
    const { container } = render(<Dica rotulo="x" className="absolute right-2 top-2">y</Dica>);
    const raiz = container.firstElementChild as HTMLElement;
    expect(raiz.className).toContain("absolute");
    expect(raiz.className).not.toContain("relative");
    cleanup();
    const sem = render(<Dica rotulo="x">y</Dica>);
    expect((sem.container.firstElementChild as HTMLElement).className).toContain("relative");
  });
});

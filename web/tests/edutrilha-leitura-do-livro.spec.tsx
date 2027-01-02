/** Leitura do livro com mais texto e menos moldura (specs/20261231-1253-ajustes-de-layout-e-ux, D6, D6a e D7). */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { readFileSync } from "node:fs";
import path from "node:path";
import { afterEach, describe, expect, it } from "vitest";

import { AtividadeNaLinhaDoLivro, avisoDoLivroCompartilhado, BarraDoLivro, mostrarAtividadeDoLivro } from "@/features/edutrilha/livros/LeituraDoLivro";

afterEach(cleanup);

const ler = (arquivo: string) => readFileSync(path.resolve(__dirname, "..", arquivo), "utf8");

function Barra({ className }: { className?: string }) {
  return <div data-testid="barra" className={className ?? "faixa-do-upstream"} />;
}

describe("barra do gerador", () => {
  it("só para quem edita, e só com trabalho de fato (os livros do script não têm a proposta do gerador)", () => {
    const pronto = { book: { status: "ready" }, generation: { working: false }, pages: [{ status: "ready" }] };
    expect(mostrarAtividadeDoLivro(false, { book: { status: "compiling" } })).toBe(false);
    expect(mostrarAtividadeDoLivro(false, pronto)).toBe(false);
    expect(mostrarAtividadeDoLivro(true, pronto)).toBe(false);
    expect(mostrarAtividadeDoLivro(true, { book: { status: "compiling" } })).toBe(true);
    expect(mostrarAtividadeDoLivro(true, { book: { status: "paused" } })).toBe(true);
    expect(mostrarAtividadeDoLivro(true, null)).toBe(true);
    // Livro pronto com um capítulo sendo gerado de novo, ou com a geração rodando: quem edita vê.
    expect(mostrarAtividadeDoLivro(true, { ...pronto, pages: [{ status: "ready" }, { status: "generating" }] })).toBe(true);
    expect(mostrarAtividadeDoLivro(true, { ...pronto, generation: { working: true } })).toBe(true);
  });

  it("na leitura vai para o lugar da linha do livro, compacta; fora da leitura fica onde estava", () => {
    render(
      <div data-et-livro="">
        <div data-testid="linha">
          <BarraDoLivro naLeitura />
        </div>
        <div data-testid="corpo">
          <AtividadeNaLinhaDoLivro naLeitura>
            <Barra />
          </AtividadeNaLinhaDoLivro>
        </div>
      </div>,
    );
    const barra = screen.getByTestId("barra");
    expect(screen.getByTestId("linha").contains(barra)).toBe(true);
    expect(barra.className).toBe("et-atividade-na-linha");
    cleanup();
    render(
      <div>
        <BarraDoLivro naLeitura={false} />
        <div data-testid="corpo">
          <AtividadeNaLinhaDoLivro naLeitura={false}>
            <Barra />
          </AtividadeNaLinhaDoLivro>
        </div>
      </div>,
    );
    expect(screen.getByTestId("corpo").contains(screen.getByTestId("barra"))).toBe(true);
    expect(screen.getByTestId("barra").className).toBe("faixa-do-upstream");
  });
});

describe("barra escondida", () => {
  it("sem trabalho, fica montada e escondida, no lugar de sempre (o componente do upstream segue acompanhando)", () => {
    render(
      <div data-et-livro="">
        <div data-testid="linha">
          <BarraDoLivro naLeitura />
        </div>
        <AtividadeNaLinhaDoLivro naLeitura mostrar={false}>
          <Barra />
        </AtividadeNaLinhaDoLivro>
      </div>,
    );
    const barra = screen.getByTestId("barra");
    expect(barra.className).toBe("hidden");
    expect(screen.getByTestId("linha").contains(barra)).toBe(false);
  });
});

describe("Capítulos no celular", () => {
  const montar = () =>
    render(
      <div data-et-livro="" data-testid="raiz">
        <BarraDoLivro naLeitura />
        <aside data-et="livro-capitulos">
          <button type="button">D1: Localizar informações</button>
        </aside>
      </div>,
    );

  it("abre a lista do upstream como gaveta e fecha ao escolher um capítulo", () => {
    montar();
    const raiz = screen.getByTestId("raiz");
    fireEvent.click(screen.getByRole("button", { name: "Capítulos" }));
    expect(raiz.getAttribute("data-et-capitulos")).toBe("aberto");
    expect(screen.getByRole("button", { name: "Capítulos" }).getAttribute("aria-expanded")).toBe("true");
    act(() => screen.getByRole("button", { name: "D1: Localizar informações" }).click());
    expect(raiz.getAttribute("data-et-capitulos")).toBeNull();
  });

  it("fecha com Esc e tocando fora", () => {
    montar();
    const raiz = screen.getByTestId("raiz");
    fireEvent.click(screen.getByRole("button", { name: "Capítulos" }));
    fireEvent.keyDown(document, { key: "Escape" });
    expect(raiz.getAttribute("data-et-capitulos")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Capítulos" }));
    fireEvent.click(screen.getByRole("button", { name: "Fechar os capítulos" }));
    expect(raiz.getAttribute("data-et-capitulos")).toBeNull();
  });

  it("fora da leitura não há botão Capítulos", () => {
    render(<BarraDoLivro naLeitura={false} />);
    expect(screen.queryByRole("button", { name: "Capítulos" })).toBeNull();
  });
});

describe("aviso do livro compartilhado no i (11e)", () => {
  it("livro compartilhado: o i abre o aviso de quem só lê", () => {
    render(<BarraDoLivro naLeitura compartilhado livro={{ id: "bk_1", title: "Livreto" }} />);
    fireEvent.click(screen.getByRole("button", { name: "Sobre este livro" }));
    expect(screen.getByRole("dialog", { name: "Sobre este livro" }).textContent).toContain(avisoDoLivroCompartilhado(false));
    expect(avisoDoLivroCompartilhado(false)).toContain("somente leitura");
  });

  it("quem edita lê que a mudança vale para todos", () => {
    expect(avisoDoLivroCompartilhado(true)).toContain("valem para todos");
  });

  it("livro próprio: o i abre as informações, sem o aviso; Esc fecha", () => {
    const metadata = {
      edutrilha_ficha: { autor: "Ana", componente: "LP", ano: "3º", edicao: "1ª", lancamento: "2027-01-02", palavras_chave: "leitura, rima" },
    };
    render(<BarraDoLivro naLeitura livro={{ id: "bk_1", title: "Livreto", description: "Um livreto rápido.", metadata }} />);
    fireEvent.click(screen.getByRole("button", { name: "Sobre este livro" }));
    const texto = screen.getByRole("dialog").textContent ?? "";
    for (const parte of ["Livreto", "Ana", "1ª", "02/01/2027", "Língua Portuguesa", "leitura", "rima", "Um livreto rápido."]) {
      expect(texto).toContain(parte);
    }
    expect(texto).not.toContain("Revisão");
    expect(texto).not.toContain("compartilhado");
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("sem livro ou fora da leitura: sem i", () => {
    const { unmount } = render(<BarraDoLivro naLeitura />);
    expect(screen.queryByRole("button", { name: "Sobre este livro" })).toBeNull();
    unmount();
    render(<BarraDoLivro naLeitura={false} compartilhado livro={{ id: "bk_1" }} />);
    expect(screen.queryByRole("button", { name: "Sobre este livro" })).toBeNull();
  });
});

describe("ganchos no upstream (guarda do sync, D7)", () => {
  it("BooksRoute.tsx: escopo, barra do gerador, aviso e linha do livro", () => {
    const rota = ler("app/(workspace)/learning/books/BooksRoute.tsx");
    expect(rota).toContain('<div data-et-livro="" className="flex h-full w-full min-w-0 flex-col">');
    expect(rota).toContain(
      "<AtividadeNaLinhaDoLivro naLeitura={displayView === 'reader'} mostrar={mostrarAtividadeDoLivro(canEditBook, detail)}>",
    );
    expect(rota).toContain("</AtividadeNaLinhaDoLivro>");
    expect(rota).toContain('data-et="livro-aviso"');
    expect(rota).toContain(
      "<BarraDoLivro naLeitura={displayView === 'reader'} livro={detail?.book} compartilhado={detail?.book.source === 'shared'} podeEditar={canEditBook} />",
    );
    expect(rota).toContain('data-et="livro-chat"');
    // quem só lê não recebe mover/trocar tipo (senão a barrinha ↑↓ aparece)
    expect(rota).toContain("onMoveBlock={canEditBook ? (block, dir) => void handleMoveBlock(block, dir) : undefined}");
    expect(rota).toContain("onChangeBlockType={canEditBook ? (block, t) => void handleChangeBlockType(block, t) : undefined}");
  });

  it("theme.css: o aviso do alto some e o Chat do celular flutua sem faixa própria (11e)", () => {
    const css = ler("features/edutrilha/theme.css");
    expect(css).toMatch(/\[data-et-livro\] \[data-et="livro-aviso"\] \{\s*display: none;/);
    expect(css).toContain('[data-et-livro] [data-et="livro-chat"]');
    expect(css).not.toContain("padding: 0.125rem 0.75rem 3.75rem");
  });

  it("BlockRenderer.tsx e QuizBlock.tsx: barrinha e topo da questão marcados", () => {
    expect(ler("app/(workspace)/learning/books/components/blocks/BlockRenderer.tsx")).toContain('<div data-et="bloco-acoes"');
    expect(ler("app/(workspace)/learning/books/components/blocks/QuizBlock.tsx")).toContain('<div data-et="questao-topo"');
    const css = ler("features/edutrilha/theme.css");
    expect(css).toContain('[data-et-livro] [data-et="questao-topo"]');
    expect(css).toContain('[data-et-livro] [data-et="bloco-acoes"]');
  });

  it("BookSidebar.tsx: as duas listas marcadas", () => {
    expect(ler("app/(workspace)/learning/books/components/BookSidebar.tsx").match(/<aside data-et="livro-capitulos"/g)).toHaveLength(2);
  });

  it("PageReader.tsx: cabeçalho, corpo e rodapé marcados", () => {
    const leitor = ler("app/(workspace)/learning/books/components/PageReader.tsx");
    for (const gancho of ["livro-cabecalho", "livro-corpo", "livro-rodape"]) expect(leitor).toContain(`data-et="${gancho}"`);
    expect(leitor).toContain('className="et-folha-livro');
  });

  it("theme.css: o estilo fica preso à tela dos livros", () => {
    const css = ler("features/edutrilha/theme.css");
    expect(css).toContain('[data-et-livro] [data-et="livro-corpo"]');
    expect(css).toContain('[data-et-livro][data-et-capitulos="aberto"] [data-et="livro-capitulos"]');
    expect(css).toContain(".et-atividade-na-linha > div:first-child");
  });
});

/** Estante em prateleira e capa por IA na tela (specs/20261228-1625-capa-por-ia, tarefas 1, 2 e 9). */
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/api", () => ({ apiFetch: vi.fn(), apiUrl: (p: string) => `http://api${p}` }));

import { apiFetch } from "@/lib/api";
import type { Book } from "@/lib/book-types";
import { CapaDoLivro } from "@/features/edutrilha/livros/CapaDoLivro";
import { CapaNaAbertura } from "@/features/edutrilha/livros/CapaNaAbertura";
import { CapaNaFicha } from "@/features/edutrilha/livros/CapaNaFicha";
import { capaNaEstante } from "@/features/edutrilha/livros/CapaNaEstante";
import { Estante } from "@/features/edutrilha/livros/Estante";
import { linhaDaFicha } from "@/features/edutrilha/livros/LivroNaPrateleira";

afterEach(cleanup);

const TITULO_LONGO =
  "Matemática no 9º ano em Alagoas: do descritor à oficina com as quatro estações, descritor por descritor";

function livro(parcial: Partial<Book> & { id: string }): Book {
  return {
    revision: 1,
    title: "",
    description: "",
    status: "ready",
    proposal: null,
    knowledge_bases: [],
    language: "pt",
    page_count: 10,
    chapter_count: 9,
    created_at: 0,
    updated_at: 0,
    metadata: {},
    ...parcial,
  } as Book;
}

describe("capa desenhada", () => {
  it("deduz tipo, componente e ano do título", () => {
    expect(capaNaEstante("Questões e resoluções · Língua Portuguesa 9º ano")).toMatchObject({
      tipo: "questoes",
      componente: "LP",
      ano: "9",
    });
    expect(capaNaEstante(TITULO_LONGO)).toMatchObject({ tipo: "serie", componente: "MT", ano: "9" });
  });

  it("reconhece o livreto pelo título e pela ficha (spec 20270102-1141, D4)", () => {
    const pelaTela = capaNaEstante("Livreto de Língua Portuguesa · 3º ano");
    expect(pelaTela).toMatchObject({ tipo: "livreto", componente: "LP", ano: "3", rotulo: "Livreto" });
    expect(capaNaEstante("Outro nome", { tipo: "livreto", componente: "MT", ano: "4º" })).toMatchObject({
      tipo: "livreto",
      componente: "MT",
    });
  });

  it("a ficha vence o título", () => {
    expect(capaNaEstante("Livro qualquer", { tipo: "gestor", componente: "LP", ano: "5º" })).toMatchObject({
      tipo: "gestor",
      componente: "LP",
      ano: "5",
    });
  });
});

describe("estante", () => {
  it("mostra o título inteiro, sem corte", () => {
    render(<Estante livros={[livro({ id: "a", title: TITULO_LONGO })]} onSelectBook={vi.fn()} onDeleteBook={vi.fn()} />);
    const item = screen.getByTestId("livro-na-prateleira");
    const titulo = within(item).getByText(TITULO_LONGO);
    expect(titulo.className).not.toMatch(/truncate|line-clamp/);
  });

  it("usa a capa desenhada sem imagem e a imagem quando há capa gerada", () => {
    const { container } = render(
      <Estante
        livros={[
          livro({ id: "a", title: "Língua Portuguesa 9º ano" }),
          livro({ id: "b", title: TITULO_LONGO, metadata: { edutrilha_capa: { arquivo: "capa.webp", versao: 3 } } }),
        ]}
        onSelectBook={vi.fn()}
        onDeleteBook={vi.fn()}
      />,
    );
    const capas = container.querySelectorAll("[data-capa]");
    expect(capas[0].getAttribute("data-capa")).toBe("desenhada");
    expect(capas[1].getAttribute("data-capa")).toBe("imagem");
    expect(capas[1].querySelector("img")?.getAttribute("src")).toBe("http://api/api/edutrilha/livros/b/capa?v=3");
  });

  it("mostra autor e revisor da ficha, e nada quando não há ficha", () => {
    expect(linhaDaFicha({ autor: "Ana", revisor: "Igor" })).toBe("Autor: Ana · Revisão: Igor");
    expect(linhaDaFicha({ revisor: "Igor" })).toBe("Revisão: Igor");
    expect(linhaDaFicha(null)).toBe("");
    render(
      <Estante
        livros={[livro({ id: "a", title: "MT 9º ano", metadata: { edutrilha_ficha: { autor: "Ana", revisor: "Igor" } } })]}
        onSelectBook={vi.fn()}
        onDeleteBook={vi.fn()}
      />,
    );
    expect(screen.getByText("Autor: Ana · Revisão: Igor")).toBeTruthy();
  });

  it("abre pelo título e só apaga no segundo clique", () => {
    const abrir = vi.fn();
    const apagar = vi.fn();
    render(<Estante livros={[livro({ id: "x", title: "Livro X" })]} onSelectBook={abrir} onDeleteBook={apagar} />);
    fireEvent.click(screen.getByText("Livro X"));
    expect(abrir).toHaveBeenCalledWith("x");
    const lixeira = screen.getByRole("button", { name: /delete book|apagar livro|excluir livro/i });
    fireEvent.click(lixeira);
    expect(apagar).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: /confirm/i }));
    expect(apagar).toHaveBeenCalledWith("x");
  });
});

describe("capa na ficha", () => {
  it("sem capa: avisa o gasto e gera; com capa: gera de novo e apaga", async () => {
    vi.mocked(apiFetch).mockResolvedValueOnce(
      new Response(JSON.stringify({ capa: { arquivo: "capa.webp", versao: 1 } }), { status: 200 }),
    );
    const mudou = vi.fn();
    const { rerender } = render(<CapaNaFicha bookId="b" capa={null} onMudou={mudou} />);
    expect(screen.getByText(/gasta IA \(centavos\)/)).toBeTruthy();
    expect(screen.queryByText("Apagar capa")).toBeNull();
    fireEvent.click(screen.getByText("Gerar capa"));
    await waitFor(() => expect(mudou).toHaveBeenCalledWith({ arquivo: "capa.webp", versao: 1 }));
    expect(vi.mocked(apiFetch).mock.calls[0][1]).toMatchObject({ method: "POST" });

    rerender(<CapaNaFicha bookId="b" capa={{ arquivo: "capa.webp", versao: 2 }} onMudou={mudou} />);
    expect(screen.getByAltText("Capa do livro").getAttribute("src")).toBe("http://api/api/edutrilha/livros/b/capa?v=2");
    vi.mocked(apiFetch).mockResolvedValueOnce(new Response(JSON.stringify({ apagada: true }), { status: 200 }));
    fireEvent.click(screen.getByText("Apagar capa"));
    await waitFor(() => expect(mudou).toHaveBeenLastCalledWith(null));
  });

  it("mostra o erro da rota e não muda a capa", async () => {
    vi.mocked(apiFetch).mockResolvedValueOnce(new Response(JSON.stringify({ detail: "O livro está sendo gerado." }), { status: 409 }));
    const mudou = vi.fn();
    render(<CapaNaFicha bookId="b" capa={null} onMudou={mudou} />);
    fireEvent.click(screen.getByText("Gerar capa"));
    expect((await screen.findByRole("alert")).textContent).toContain("O livro está sendo gerado.");
    expect(mudou).not.toHaveBeenCalled();
  });
});

describe("capa nas outras telas", () => {
  it("a abertura mostra a capa gerada e nada sem ela", () => {
    const { rerender } = render(<CapaNaAbertura book={{ id: "b", title: "T", metadata: {} }} />);
    expect(screen.queryByTestId("capa-na-abertura")).toBeNull();
    rerender(<CapaNaAbertura book={{ id: "b", title: "T", metadata: { edutrilha_capa: { arquivo: "capa.webp", versao: 3 } } }} />);
    expect(screen.getByAltText("Capa: T").getAttribute("src")).toBe("http://api/api/edutrilha/livros/b/capa?v=3");
  });

  it("o cartão da aprendizagem usa a imagem quando há", () => {
    const { container, rerender } = render(<CapaDoLivro ficha={{ tipo: "serie" }} />);
    expect(container.querySelector("[data-capa]")?.getAttribute("data-capa")).toBe("serie");
    rerender(<CapaDoLivro ficha={{ tipo: "serie" }} imagem="http://x/capa" />);
    expect(container.querySelector("[data-capa]")?.getAttribute("data-capa")).toBe("imagem");
  });
});

describe("guarda de sync", () => {
  const livros = join(__dirname, "..", "app", "(workspace)", "learning", "books");
  it("a página Livros chama a estante do fork", () => {
    const fonte = readFileSync(join(livros, "components", "BookLibrary.tsx"), "utf8");
    expect(fonte).toContain("<Estante livros={filtered}");
  });
  it("o leitor põe a capa na abertura e recebe o livro", () => {
    expect(readFileSync(join(livros, "components", "PageReader.tsx"), "utf8")).toContain(
      'page.content_type === "overview" && <CapaNaAbertura book={livroDaAbertura} />',
    );
    expect(readFileSync(join(livros, "BooksRoute.tsx"), "utf8")).toContain("livroDaAbertura={detail?.book}");
  });
});

/**
 * Vitrine dos livros (specs/20261228-1540-vitrine-dos-livros, tarefas 4 a 6): ficha, capa, cartão, números,
 * ficha no topo do livro e guardas de sync nos arquivos do upstream.
 */
import { readFileSync } from "node:fs";
import path from "node:path";

import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const estado = vi.hoisted(() => ({ lista: null as null | string[], fetch: vi.fn() }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => estado.lista }));
vi.mock("@/lib/api", () => ({ apiFetch: estado.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), push: vi.fn() }) }));

import { CapaDoLivro } from "@/features/edutrilha/livros/CapaDoLivro";
import { CartaoDaAprendizagem, chaveDoLivro } from "@/features/edutrilha/livros/CartaoDaAprendizagem";
import { contarLivros, etiquetaDaFicha, fichaDoLivro, linhaDaFicha, resumoDaFicha } from "@/features/edutrilha/livros/ficha";
import { FichaNoLivro } from "@/features/edutrilha/livros/FichaNoLivro";
import { NumerosDosLivros } from "@/features/edutrilha/livros/NumerosDosLivros";

const RAIZ = path.resolve(__dirname, "..");

beforeEach(() => {
  estado.lista = null; // admin (vê tudo)
  estado.fetch.mockReset();
});

describe("ficha", () => {
  it("deduz tipo, componente e ano dos livros montados, e a ficha gravada vence", () => {
    expect(fichaDoLivro({ edutrilha_livro_montado: "questoes-mt-9ano" })).toEqual({ tipo: "questoes", componente: "MT", ano: "9º" });
    expect(
      fichaDoLivro({ edutrilha_livro_montado: "questoes-lp-5ano", edutrilha_ficha: { ano: "5º EF", autor: "Ana" } }),
    ).toEqual({ tipo: "questoes", componente: "LP", ano: "5º EF", autor: "Ana" });
    expect(fichaDoLivro({})).toEqual({});
    expect(fichaDoLivro({ edutrilha_ficha: { tipo: "romance", componente: "CI", autor: "  " } })).toEqual({});
  });

  it("monta a etiqueta e a linha só com o que existe", () => {
    expect(etiquetaDaFicha({ componente: "MT", ano: "9º" })).toBe("MT · 9º");
    expect(etiquetaDaFicha({})).toBe("");
    expect(linhaDaFicha({ autor: "Ana" })).toBe("Autor: Ana");
    expect(linhaDaFicha({ revisor: "Igor" })).toBe("Revisão: Igor");
    expect(linhaDaFicha({ autor: "Ana", revisor: "Igor, Bia" })).toBe("Autor: Ana · Revisão: Igor, Bia");
    expect(linhaDaFicha({})).toBe("");
    expect(resumoDaFicha({ autor: "Ana", edicao: "1ª", lancamento: "2027-01-02", palavras_chave: "rima, leitura" })).toBe(
      "Autor: Ana · 1ª edição · Lançamento: 02/01/2027 · Palavras-chave: rima, leitura",
    );
    expect(resumoDaFicha({})).toBe("");
  });

  it("conta disponíveis, em leitura e concluídos", () => {
    expect(contarLivros([{ reading: { percent: 0 } }, { reading: { percent: 40 } }, { reading: { percent: 100 } }, {}])).toEqual({
      disponiveis: 4,
      emLeitura: 1,
      concluidos: 1,
    });
  });
});

describe("capa", () => {
  it("usa ícone e cor pelo tipo e a capa padrão sem tipo", () => {
    const { container, rerender } = render(<CapaDoLivro ficha={{ tipo: "questoes", componente: "MT", ano: "9º" }} />);
    expect(container.querySelector("[data-capa='questoes']")).not.toBeNull();
    expect(screen.getByText("MT · 9º")).toBeTruthy();
    rerender(<CapaDoLivro ficha={{}} />);
    expect(container.querySelector("[data-capa='padrao']")).not.toBeNull();
  });
});

const LIVRO = {
  id: "bk_1",
  content_workspace_id: "",
  metadata: { edutrilha_livro_montado: "questoes-mt-9ano", edutrilha_ficha: { autor: "Ana Lima" } },
};

describe("cartão", () => {
  it("mostra capa e linha da ficha para o livro, achado pela chave", () => {
    const { container } = render(
      <CartaoDaAprendizagem href="/l" title="Questões MT" subtitle="Livros" icon={<i />} livros={[LIVRO]} chave={chaveDoLivro(LIVRO)} />,
    );
    expect(container.querySelector("[data-capa='questoes']")).not.toBeNull();
    expect(screen.getByText("Autor: Ana Lima")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Ficha do livro" })).toBeTruthy();
  });

  it("item que não é livro fica com o ícone e sem botão da ficha", () => {
    const { container } = render(<CartaoDaAprendizagem href="/t" title="Trilha" subtitle="Trilha de Domínio" icon={<i />} livros={[LIVRO]} chave="topic::x" />);
    expect(container.querySelector("[data-capa]")).toBeNull();
    expect(screen.getByText("Trilha de Domínio")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Ficha do livro" })).toBeNull();
  });

  it("professor não vê o botão da ficha", () => {
    estado.lista = ["chat"];
    render(<CartaoDaAprendizagem href="/l" title="Questões MT" icon={<i />} livro={LIVRO} />);
    expect(screen.getByText("Autor: Ana Lima")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Ficha do livro" })).toBeNull();
  });

  it("salvar a ficha chama a rota e atualiza o cartão sem recarregar", async () => {
    estado.fetch.mockResolvedValue({ ok: true, json: async () => ({ ficha: { autor: "Ana Lima", revisor: "Igor Souza" } }) });
    render(<CartaoDaAprendizagem href="/l" title="Questões MT" icon={<i />} livro={LIVRO} />);
    fireEvent.click(screen.getByRole("button", { name: "Ficha do livro" }));
    fireEvent.change(screen.getByPlaceholderText("Nomes separados por vírgula"), { target: { value: "Igor Souza" } });
    fireEvent.click(screen.getByRole("button", { name: "Salvar" }));
    await waitFor(() => expect(screen.getByText("Autor: Ana Lima · Revisão: Igor Souza")).toBeTruthy());
    // O modal também lê a publicação (spec 20261228-0008, D3): a chamada da ficha é a que termina em /ficha.
    const [url, init] = estado.fetch.mock.calls.find(([u]) => String(u).endsWith("/ficha"))!;
    expect(url).toBe("/api/edutrilha/livros/bk_1/ficha");
    expect(init.method).toBe("PUT");
    expect(JSON.parse(init.body)).toMatchObject({ autor: "Ana Lima", revisor: "Igor Souza", tipo: "questoes", componente: "MT", ano: "9º" });
  });

  it("mostra o motivo quando a rota recusa", async () => {
    estado.fetch.mockResolvedValue({ ok: false, json: async () => ({ detail: "Espere o livro terminar de gerar." }) });
    render(<CartaoDaAprendizagem href="/l" title="Questões MT" icon={<i />} livro={LIVRO} />);
    fireEvent.click(screen.getByRole("button", { name: "Ficha do livro" }));
    fireEvent.click(screen.getByRole("button", { name: "Salvar" }));
    await waitFor(() => expect(screen.getByRole("alert").textContent).toContain("Espere o livro terminar de gerar."));
  });
});

describe("números e topo do livro", () => {
  it("mostra os três números e some sem livros", () => {
    const { rerender, container } = render(<NumerosDosLivros livros={[{ reading: { percent: 100 } }, { reading: { percent: 10 } }]} />);
    expect(screen.getByText("Livros disponíveis")).toBeTruthy();
    expect(screen.getByText("Em leitura")).toBeTruthy();
    expect(screen.getByText("Concluídos")).toBeTruthy();
    rerender(<NumerosDosLivros livros={[]} />);
    expect(container.textContent).toBe("");
  });

  it("topo do livro mostra a ficha e o botão só para o admin", () => {
    const { rerender } = render(<FichaNoLivro book={{ id: "bk_1", metadata: { edutrilha_ficha: { autor: "Ana", revisor: "Igor" } } }} />);
    expect(screen.getByText("Autor: Ana · Revisão: Igor")).toBeTruthy();
    expect(screen.getByRole("button", { name: /Ficha do livro/ })).toBeTruthy();
    estado.lista = ["chat"];
    rerender(<FichaNoLivro book={{ id: "bk_1", metadata: { edutrilha_ficha: { autor: "Ana" } } }} />);
    expect(screen.queryByRole("button", { name: /Ficha do livro/ })).toBeNull();
  });
});

describe("guardas de sync (arquivos do upstream)", () => {
  it("o painel de aprendizagem monta as peças do fork", () => {
    const fonte = readFileSync(path.join(RAIZ, "components/learning/LearningDashboard.tsx"), "utf8");
    expect(fonte).toContain("<NumerosDosLivros livros={sources.books} />");
    expect(fonte).toContain("<CartaoDaAprendizagem");
    expect(fonte).toContain("chave={item.key}");
    expect(fonte).not.toMatch(/<LearningCard\b/);
  });

  it("o topo do livro monta a ficha", () => {
    const fonte = readFileSync(path.join(RAIZ, "app/(workspace)/learning/books/components/BookSidebar.tsx"), "utf8");
    expect(fonte).toContain("<FichaNoLivro book={book} />");
  });
});

/** Livros publicados: cartões, publicação na ficha e guardas de sync (specs/20261228-0008-livros-publicados, tarefa 7). */
import { readFileSync } from "node:fs";
import path from "node:path";

import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const estado = vi.hoisted(() => ({
  lista: null as null | Record<string, unknown>,
  papel: { docente: true, podeModoProfessor: false },
  ferramentas: null as null | { leitura: boolean; escrita_ia: boolean },
  fetch: vi.fn(),
}));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => estado.lista }));
vi.mock("@/features/edutrilha/papel/usePapel", () => ({ usePapel: () => estado.papel }));
vi.mock("@/features/edutrilha/ferramentas/ferramentas", () => ({ useFerramentas: () => estado.ferramentas }));
vi.mock("@/lib/api", () => ({ apiFetch: estado.fetch, apiUrl: (p: string) => p }));

import { aprendizagemEscondida, type ListaDeLiberacao } from "@/features/edutrilha/home-guiada";
import { CaminhosDoProfessor, FORMACAO, SEM_TURMA } from "@/features/edutrilha/livros/CaminhosDoProfessor";
import { BotaoDePublicar, PublicacaoNaFicha } from "@/features/edutrilha/livros/PublicacaoNaFicha";
import { BotaoDaFicha } from "@/features/edutrilha/livros/FichaDoLivro";
import { TituloDoLivro } from "@/features/edutrilha/livros/FichaNoLivro";

const RAIZ = path.resolve(__dirname, "..");
const PROFESSOR = { contexto: true } as unknown as ListaDeLiberacao;

beforeEach(() => {
  estado.lista = null;
  estado.papel = { docente: true, podeModoProfessor: false };
  estado.ferramentas = null;
  estado.fetch.mockReset();
});
afterEach(cleanup);

const resposta = (ok: boolean, corpo: unknown) => ({ ok, json: async () => corpo });

describe("quatro cartões", () => {
  it("professor com turma: Livros e Prática abrem, Trilha e Leitura ficam para a formação", () => {
    estado.lista = { contexto: true };
    render(<CaminhosDoProfessor />);
    expect(screen.getByText("Livros").closest("a")?.getAttribute("href")).toBe("/learning/books");
    expect(screen.getByText("Prática").closest("a")?.getAttribute("href")).toBe("/banco-de-questoes");
    for (const titulo of ["Trilha de Domínio", "Leitura imersiva"]) {
      const cartao = screen.getByText(titulo).closest("[data-caminho]");
      expect(cartao?.tagName).toBe("DIV");
      expect(cartao?.getAttribute("aria-disabled")).toBe("true");
      expect(cartao?.textContent).toContain(FORMACAO);
    }
  });

  it("gestor sem turma: Prática desabilitada com o motivo", () => {
    estado.lista = { contexto: false };
    estado.papel = { docente: false, podeModoProfessor: false };
    render(<CaminhosDoProfessor />);
    const pratica = screen.getByText("Prática").closest("[data-caminho]");
    expect(pratica?.getAttribute("aria-disabled")).toBe("true");
    expect(pratica?.textContent).toContain(SEM_TURMA);
  });

  it("quem tem a leitura (gestor no modo gestor): Leitura imersiva abre; Trilha continua fechada (spec 20261229-0144, R6.6)", () => {
    estado.lista = { contexto: true };
    estado.papel = { docente: false, podeModoProfessor: false };
    estado.ferramentas = { leitura: true, escrita_ia: true };
    render(<CaminhosDoProfessor />);
    expect(screen.getByText("Leitura imersiva").closest("a")?.getAttribute("href")).toBe("/learning/reading");
    const trilha = screen.getByText("Trilha de Domínio").closest("[data-caminho]");
    expect(trilha?.getAttribute("aria-disabled")).toBe("true");
  });

  it("sem a leitura (professor), ou enquanto a resposta não chega: Leitura imersiva fechada", () => {
    estado.lista = { contexto: true };
    estado.ferramentas = { leitura: false, escrita_ia: false };
    render(<CaminhosDoProfessor />);
    expect(screen.getByText("Leitura imersiva").closest("[data-caminho]")?.getAttribute("aria-disabled")).toBe("true");
    cleanup();
    estado.ferramentas = null;
    render(<CaminhosDoProfessor />);
    expect(screen.getByText("Leitura imersiva").closest("[data-caminho]")?.getAttribute("aria-disabled")).toBe("true");
  });

  it("admin não vê os cartões do fork (segue com os do upstream)", () => {
    const { container } = render(<CaminhosDoProfessor />);
    expect(container.textContent).toBe("");
  });
});

describe("menu Aprendizagem", () => {
  it("admin sempre vê; home guiada só com a superfície books", () => {
    expect(aprendizagemEscondida(null, null)).toBe(false);
    expect(aprendizagemEscondida(PROFESSOR, ["chat"])).toBe(true);
    expect(aprendizagemEscondida(PROFESSOR, ["chat", "books"])).toBe(false);
  });
});

describe("publicação na ficha", () => {
  it("lê o estado, publica e despublica", async () => {
    estado.fetch.mockResolvedValueOnce(resposta(true, { livros: [] }));
    render(<PublicacaoNaFicha bookId="bk_1" />);
    const chave = await screen.findByRole("switch");
    await waitFor(() => expect((chave as HTMLInputElement).disabled).toBe(false));
    expect(screen.getByText("Só a equipe vê este livro.")).toBeTruthy();
    estado.fetch.mockResolvedValueOnce(resposta(true, { book_id: "bk_1", publicado: true }));
    fireEvent.click(chave);
    await waitFor(() => expect(screen.getByText("Eles leem este livro, sem poder mudar.")).toBeTruthy());
    const [url, init] = estado.fetch.mock.calls[1];
    expect(url).toBe("/api/edutrilha/livros/bk_1/publicacao");
    expect(init.method).toBe("PUT");
    expect(JSON.parse(init.body)).toEqual({ publicado: true });
  });

  it("mostra o motivo quando o livro não está pronto", async () => {
    estado.fetch.mockResolvedValueOnce(resposta(true, { livros: [] }));
    render(<PublicacaoNaFicha bookId="bk_2" />);
    const chave = await screen.findByRole("switch");
    await waitFor(() => expect((chave as HTMLInputElement).disabled).toBe(false));
    estado.fetch.mockResolvedValueOnce(resposta(false, { detail: "Ainda não dá para publicar: 2 páginas por gerar." }));
    fireEvent.click(chave);
    expect((await screen.findByRole("alert")).textContent).toContain("2 páginas por gerar");
    expect((chave as HTMLInputElement).checked).toBe(false);
  });
});

describe("botão de publicar na barra do livro", () => {
  it("admin publica num clique e a ficha aberta acompanha", async () => {
    estado.fetch.mockResolvedValue(resposta(true, { livros: [] }));
    render(
      <>
        <BotaoDePublicar bookId="bk_1" />
        <PublicacaoNaFicha bookId="bk_1" />
      </>,
    );
    const botao = await screen.findByTestId("botao-de-publicar");
    await waitFor(() => expect((botao as HTMLButtonElement).disabled).toBe(false));
    expect(botao.textContent).toContain("Publicar para professores");
    estado.fetch.mockResolvedValueOnce(resposta(true, { book_id: "bk_1", publicado: true }));
    fireEvent.click(botao);
    await waitFor(() => expect(botao.textContent).toContain("Publicado · despublicar"));
    expect((screen.getByRole("switch") as HTMLInputElement).checked).toBe(true);
  });

  it("mostra o motivo quando não dá para publicar", async () => {
    estado.fetch.mockResolvedValueOnce(resposta(true, { livros: [] }));
    render(<BotaoDePublicar bookId="bk_2" />);
    const botao = await screen.findByTestId("botao-de-publicar");
    await waitFor(() => expect((botao as HTMLButtonElement).disabled).toBe(false));
    estado.fetch.mockResolvedValueOnce(resposta(false, { detail: "Ainda não dá para publicar: 1 página com bloco com erro" }));
    fireEvent.click(botao);
    expect((await screen.findByRole("alert")).textContent).toContain("bloco com erro");
    expect(botao.textContent).toContain("Publicar para professores");
  });

  it("quem não é admin não vê o botão nem lê a publicação", () => {
    estado.lista = { contexto: true };
    const { container } = render(<BotaoDePublicar bookId="bk_1" />);
    expect(container.textContent).toBe("");
    expect(estado.fetch).not.toHaveBeenCalled();
  });
});

describe("título do livro", () => {
  const LONGO = "Matemática no 9º ano: do descritor à oficina, com estações e exemplos";

  it("a barra mostra o título inteiro e troca ao salvar a ficha", async () => {
    render(
      <>
        <TituloDoLivro book={{ id: "bk_1", title: LONGO }} semTitulo="Sem título" />
        <BotaoDaFicha bookId="bk_1" ficha={{}} onSalvo={() => {}} variante="texto" titulo={LONGO} />
      </>,
    );
    const titulo = screen.getByTestId("titulo-do-livro");
    expect(titulo.textContent).toBe(LONGO);
    expect(titulo.className).not.toContain("line-clamp");
    fireEvent.click(screen.getByText("Ficha do livro"));
    estado.fetch.mockResolvedValue(resposta(true, { livros: [] }));
    const campo = screen.getByLabelText("Título");
    fireEvent.change(campo, { target: { value: "Matemática no 9º ano" } });
    estado.fetch.mockResolvedValueOnce(resposta(true, { titulo: "Matemática no 9º ano" }));
    estado.fetch.mockResolvedValueOnce(resposta(true, { ficha: {} }));
    fireEvent.click(screen.getByText("Salvar"));
    await waitFor(() => expect(screen.getByTestId("titulo-do-livro").textContent).toBe("Matemática no 9º ano"));
    const chamada = estado.fetch.mock.calls.find(([url]) => String(url).endsWith("/titulo"));
    expect(chamada?.[1].method).toBe("PUT");
    expect(JSON.parse(chamada?.[1].body)).toEqual({ titulo: "Matemática no 9º ano" });
  });

  it("sem mudar o título, só a ficha é gravada", async () => {
    estado.fetch.mockResolvedValue(resposta(true, { livros: [] }));
    render(<BotaoDaFicha bookId="bk_1" ficha={{}} onSalvo={() => {}} variante="texto" titulo={LONGO} />);
    fireEvent.click(screen.getByText("Ficha do livro"));
    estado.fetch.mockResolvedValueOnce(resposta(true, { ficha: {} }));
    fireEvent.click(screen.getByText("Salvar"));
    await waitFor(() => expect(estado.fetch.mock.calls.some(([url]) => String(url).endsWith("/ficha"))).toBe(true));
    expect(estado.fetch.mock.calls.some(([url]) => String(url).endsWith("/titulo"))).toBe(false);
  });
});

describe("guardas de sync", () => {
  const ler = (...partes: string[]) => readFileSync(path.join(RAIZ, ...partes), "utf8");
  it("o menu usa a regra do fork para a Aprendizagem", () => {
    expect(ler("components", "sidebar", "CategoryNavigation.tsx")).toContain(
      "aprendizagemEscondida(guiada, learningPolicy?.allowedSurfaces)",
    );
  });
  it("a página de aprendizagem tem os cartões do fork e esconde o criar de quem não é admin", () => {
    const fonte = ler("components", "learning", "LearningDashboard.tsx");
    expect(fonte).toContain("<CaminhosDoProfessor />");
    expect(fonte).toContain("<SoAdmin><LearningCreateMenu /></SoAdmin>");
    expect(fonte).toContain("<SoAdmin><LearningWays /></SoAdmin>");
  });
});

describe("guardas de sync do criar", () => {
  const ler = (...partes: string[]) => readFileSync(path.join(RAIZ, ...partes), "utf8");
  it("menu lateral, rota de nova atividade e estante vazia não convidam quem só lê a criar", () => {
    expect(ler("components", "sidebar", "LearningNavigation.tsx")).toContain(
      "<SoAdmin><OverviewRow href=\"/learning/new\"",
    );
    expect(ler("app", "(workspace)", "learning", "new", "page.tsx")).toContain("<ProtegeRotaDeAdmin>");
    expect(ler("app", "(workspace)", "learning", "books", "components", "BookLibrary.tsx")).toContain(
      ": SEM_LIVROS_PUBLICADOS}",
    );
  });
  it("a barra lateral usa o título do fork (inteiro)", () => {
    const fonte = ler("app", "(workspace)", "learning", "books", "components", "BookSidebar.tsx");
    expect(fonte).toContain("<TituloDoLivro book={book}");
  });
  it("exportar Markdown fica só para o admin", () => {
    const fonte = ler("app", "(workspace)", "learning", "books", "components", "BookSidebar.tsx");
    expect(fonte).toMatch(/<SoAdmin>\s*<a\s+href=\{bookApi\.exportUrl/);
  });
});

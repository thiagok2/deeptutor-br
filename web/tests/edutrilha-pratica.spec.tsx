/** Prática do aluno (specs/20261227-0037-pratica-do-aluno): entrada, resolução e bloco do professor. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), replace: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: rede.replace, push: rede.replace }),
  useSearchParams: () => new URLSearchParams(),
}));
vi.mock("@/components/branding/Logo", () => ({ Logo: () => null }));
vi.mock("@/components/common/MarkdownRenderer", () => ({ default: ({ content }: { content: string }) => <div>{content}</div> }));

import { EntrarAluno } from "@/features/edutrilha/pratica/EntrarAluno";
import { PraticaDaTurma } from "@/features/edutrilha/pratica/PraticaDaTurma";
import { PraticaDoAluno } from "@/features/edutrilha/pratica/PraticaDoAluno";

const ok = (corpo: unknown, status = 200, headers: Record<string, string> = {}) => ({
  ok: status < 400,
  status,
  headers: new Headers(headers),
  json: async () => corpo,
});

const INICIO = {
  nome: "Ana",
  turma: { nome: "9º A", escola: "Escola X" },
  componentes: [
    { componente: "LP", nome: "Língua Portuguesa", liberadas: 0, feitas: 0, certas: 0, descritores: [] },
    { componente: "MT", nome: "Matemática", liberadas: 3, feitas: 0, certas: 0, descritores: [] },
  ],
  sessao_vence: 0,
};
const QUESTAO = {
  questao: "abc123",
  componente: "MT",
  descritor: "D28",
  texto_base: "",
  enunciado: "Quanto é 15% de 140?",
  alternativas: [
    { letra: "A", texto: "14" },
    { letra: "B", texto: "21" },
  ],
  figura: null,
  figura_descricao: "",
};

beforeEach(() => {
  rede.fetch.mockReset();
  rede.replace.mockReset();
  sessionStorage.clear();
});
afterEach(cleanup);

describe("proxy", () => {
  it("as páginas do aluno não pedem login do DeepTutor", async () => {
    const { isAuthExempt } = await import("@/lib/proxy-policy");
    expect(isAuthExempt("/aluno")).toBe(true);
    expect(isAuthExempt("/aluno/pratica")).toBe(true);
    expect(isAuthExempt("/alunos-secretos")).toBe(false);
    expect(isAuthExempt("/chat")).toBe(false);
  });
});

describe("EntrarAluno", () => {
  it("código → nomes → entra na prática", async () => {
    rede.fetch.mockImplementation(async (url: string) =>
      url.endsWith("/entrar")
        ? ok({ turma: { nome: "9º A", escola: "Escola X" }, alunos: [{ chave: "k1", nome: "Ana" }] })
        : ok({ ok: true, nome: "Ana" }),
    );
    render(<EntrarAluno />);
    fireEvent.change(screen.getByLabelText("Código da turma"), { target: { value: "k7mp2q" } });
    fireEvent.click(screen.getByText("Continuar"));
    fireEvent.click(await screen.findByText("Ana"));
    await waitFor(() => expect(rede.replace).toHaveBeenCalledWith("/aluno/pratica"));
    const escolha = rede.fetch.mock.calls.find(([u]) => String(u).endsWith("/entrar/escolher"));
    expect(JSON.parse(escolha?.[1].body)).toEqual({ codigo: "K7MP2Q", chave: "k1" });
  });

  it("código errado mostra a recusa do servidor", async () => {
    rede.fetch.mockResolvedValue(ok({ detail: "Código não encontrado ou vencido. Confira com o professor." }, 400));
    render(<EntrarAluno />);
    fireEvent.change(screen.getByLabelText("Código da turma"), { target: { value: "AAAAAA" } });
    fireEvent.click(screen.getByText("Continuar"));
    expect(await screen.findByRole("alert")).toHaveProperty("textContent", "Código não encontrado ou vencido. Confira com o professor.");
  });
});

describe("PraticaDoAluno", () => {
  it("resolve: só mostra o gabarito e a resolução depois de confirmar", async () => {
    rede.fetch.mockImplementation(async (url: string, init?: RequestInit) => {
      if (url.endsWith("/inicio")) return ok(INICIO);
      if (url.includes("/descritores")) return ok({ descritores: [] });
      if (url.includes("/proxima")) return ok({ questao: QUESTAO });
      if (url.endsWith("/responder") && init?.method === "POST")
        return ok({ acertou: false, gabarito: "B", resolucao: "15% de 140 = 21.", primeira: true });
      return ok({});
    });
    render(<PraticaDoAluno />);
    expect(await screen.findByText("Quanto é 15% de 140?")).toBeTruthy();
    expect(screen.queryByText("Resolução")).toBeNull();
    expect(screen.queryByText("Língua Portuguesa")).toBeNull(); // sem liberação, sem aba
    const alternativa = screen.getByLabelText(/14/) as HTMLInputElement;
    await waitFor(() => expect(alternativa.closest("fieldset")?.disabled).toBe(false));
    fireEvent.click(alternativa);
    await waitFor(() => expect((screen.getByText("Confirmar") as HTMLButtonElement).disabled).toBe(false));
    fireEvent.click(screen.getByText("Confirmar"));
    expect(await screen.findByText("Não foi dessa vez. A resposta certa é a B.")).toBeTruthy();
    expect(screen.getByText("15% de 140 = 21.")).toBeTruthy();
    expect(screen.getByText("Próxima questão")).toBeTruthy();
  });

  it("sem liberação: avisa em linguagem simples", async () => {
    rede.fetch.mockImplementation(async (url: string) =>
      url.endsWith("/inicio") ? ok({ ...INICIO, componentes: INICIO.componentes.map((c) => ({ ...c, liberadas: 0 })) }) : ok({}),
    );
    render(<PraticaDoAluno />);
    expect(await screen.findByText(/Seu professor ainda não liberou questões/)).toBeTruthy();
  });

  it("sessão vencida volta para a entrada", async () => {
    rede.fetch.mockResolvedValue(ok({ detail: "Entre com o código da turma." }, 401));
    render(<PraticaDoAluno />);
    await waitFor(() => expect(rede.replace).toHaveBeenCalledWith("/aluno"));
    expect(sessionStorage.length).toBe(0); // sessão só vencida: nada a avisar
  });

  it("o mesmo nome entrou em outro aparelho: volta para a entrada com o aviso", async () => {
    const MSG = "Seu nome entrou em outro aparelho. Se não foi você, avise seu professor.";
    rede.fetch.mockResolvedValue(ok({ detail: MSG }, 401, { "X-Pratica-Motivo": "outra_entrada" }));
    render(<PraticaDoAluno />);
    await waitFor(() => expect(rede.replace).toHaveBeenCalledWith("/aluno"));
    cleanup();
    render(<EntrarAluno />);
    expect(await screen.findByRole("status")).toHaveProperty("textContent", MSG);
    cleanup();
    render(<EntrarAluno />); // o aviso aparece uma vez só
    expect(screen.queryByRole("status")).toBeNull();
  });
});

describe("PraticaDaTurma (professor)", () => {
  it("gera código e libera vários assuntos de uma vez", async () => {
    let codigo: unknown = null;
    rede.fetch.mockImplementation(async (url: string, init?: RequestInit) => {
      if (url.includes("/descritores"))
        return ok({
          descritores: [
            { codigo: "D28", descricao: "Porcentagem", questoes: 40 },
            { codigo: "D29", descricao: "Juros", questoes: 12 },
            { codigo: "D30", descricao: "Gráficos", questoes: 9 },
          ],
        });
      if (url.endsWith("/codigo") && init?.method === "POST") {
        codigo = { codigo: "K7MP2Q", vence_em: "2027-01-26T00:00:00Z" };
        return ok({ codigo });
      }
      if (url.endsWith("/liberacoes") && init?.method === "POST") return ok({ ids: ["l1", "l2"], liberados: ["D28", "D30"], ja_estavam: [] });
      return ok({
        turma: { nome: "9º A", ano_escolar: "9º ano", escola: "X" },
        pode: true,
        motivo: null,
        codigo,
        liberacoes: [{ id: "l0", componente: "MT", descritor: "D29", por_estacao: false, criado_em: null }],
      });
    });
    render(<PraticaDaTurma turmaId="t1" />);
    fireEvent.click(await screen.findByText("Gerar código da turma"));
    expect(await screen.findByText("K7MP2Q")).toBeTruthy();
    const d28 = await screen.findByTitle("Porcentagem");
    // O que já está liberado aparece com ✓ e não dá para marcar de novo.
    expect((screen.getByTitle("Juros") as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(d28);
    fireEvent.click(screen.getByTitle("Gráficos"));
    fireEvent.click(screen.getByText("Liberar 2 assuntos"));
    await waitFor(() => {
      const post = rede.fetch.mock.calls.find(([u, i]) => String(u).endsWith("/liberacoes") && i?.method === "POST");
      expect(JSON.parse(post?.[1].body)).toEqual({ componente: "MT", descritores: ["D28", "D30"] });
    });
  });

  it("turma que não é de 9º ano: explica e não oferece código", async () => {
    rede.fetch.mockImplementation(async (url: string) =>
      url.includes("/descritores")
        ? ok({ descritores: [] })
        : ok({ turma: {}, pode: false, motivo: "Por enquanto a Prática tem questões só de 9º ano.", codigo: null, liberacoes: [] }),
    );
    render(<PraticaDaTurma turmaId="t1" />);
    expect(await screen.findByText("Por enquanto a Prática tem questões só de 9º ano.")).toBeTruthy();
    expect(screen.queryByText("Gerar código da turma")).toBeNull();
  });

  it("passo a passo: falta liberar até ter código e liberação", async () => {
    const base = { turma: { nome: "9º A", ano_escolar: "9º ano", escola: "X" }, pode: true, motivo: null };
    const codigo = { codigo: "K7MP2Q", vence_em: "2027-01-26T00:00:00Z" };
    rede.fetch.mockImplementation(async (url: string) =>
      url.includes("/descritores") ? ok({ descritores: [] }) : ok({ ...base, codigo, liberacoes: [] }),
    );
    render(<PraticaDaTurma turmaId="t1" />);
    expect(await screen.findByText("Falta configurar")).toBeTruthy();
    expect(screen.getByText("Libere ao menos um assunto para os alunos verem questões.")).toBeTruthy();
    cleanup();
    rede.fetch.mockImplementation(async (url: string) =>
      url.includes("/descritores")
        ? ok({ descritores: [] })
        : ok({ ...base, codigo, liberacoes: [{ id: "l1", componente: "MT", descritor: null, por_estacao: false }] }),
    );
    render(<PraticaDaTurma turmaId="t1" />);
    expect(await screen.findByText("Pronta para os alunos")).toBeTruthy();
    expect(screen.getByText(/\/aluno$/)).toBeTruthy();
  });

  it("mostra quem entrou em outro aparelho nos últimos 7 dias", async () => {
    rede.fetch.mockImplementation(async (url: string) =>
      url.includes("/descritores")
        ? ok({ descritores: [] })
        : ok({
            turma: { nome: "9º A", ano_escolar: "9º ano", escola: "X" },
            pode: true,
            motivo: null,
            codigo: null,
            liberacoes: [],
            duplicadas: [{ nome: "Ana", vezes: 3 }],
          }),
    );
    render(<PraticaDaTurma turmaId="t1" />);
    expect(await screen.findByText("Entraram em outro aparelho nos últimos 7 dias")).toBeTruthy();
    expect(screen.getByText("Ana (3×)")).toBeTruthy();
  });
});

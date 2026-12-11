/** Página da turma: detalhes, período, estações com o texto oficial, alunos pelo nome; e o link "Detalhes" no widget. */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ContextoDaConversa } from "@/features/edutrilha/contexto/ContextoDaConversa";
import { anoPorExtenso } from "@/features/edutrilha/contexto/modelo";
import { __reiniciarSelecao } from "@/features/edutrilha/contexto/selecao";
import { TurmaPage } from "@/features/edutrilha/contexto/TurmaPage";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));

const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });
const pagina = {
  disponivel: true,
  turma: { id: "ta", nome: "7º A", etapa: "ENSINO_FUNDAMENTAL", ano: "9º ano", turno: "Matutino", demonstracao: false, escola: "EMEF Alencar", rede: "Rede Municipal" },
  periodo_letivo: { ano: 2026, escopo: "REDE", periodos: [
    { numero: 1, rotulo: "1º Bimestre", inicio: "2026-02-01", fim: "2026-04-20", atual: false },
    { numero: 2, rotulo: "2º Bimestre", inicio: "2026-04-21", fim: "2026-07-08", atual: true } ] },
  total_alunos: 2,
  estacoes: [{ componente: "MT", componente_nome: "Matemática", faixa: "2", nome: "Básico", quantidade: 1, proxima: "Proficiente",
    objetivos: [{ nivel: 3, descricao: "Resolver problemas com frações.\nReconhecer equivalência." }],
    alunos: [{ nome: "Álvaro Souza", proficiencia: 250.5, nivel: 3 }] }],
  alunos: [
    { nome: "Álvaro Souza", estacoes: [{ componente: "MT", faixa: "2", estacao: "Básico", proficiencia: 250.5, nivel: 3 }] },
    { nome: "Beatriz Lima", estacoes: [] } ],
};

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
  __reiniciarSelecao();
});
afterEach(cleanup);

describe("TurmaPage", () => {
  it("mostra turma, escola, período atual, estações com o texto e os alunos pelo nome", async () => {
    rede.fetch.mockResolvedValue(ok(pagina));
    render(<TurmaPage turmaId="ta" />);
    expect(await screen.findByText("7º A")).toBeTruthy();
    expect(screen.getByText("Ensino Fundamental · 9º ano · Matutino")).toBeTruthy();
    expect(screen.getByText("EMEF Alencar")).toBeTruthy();
    expect(screen.getByText("Rede Municipal")).toBeTruthy();
    expect(screen.getByText(/2º Bimestre · 21\/04 a 08\/07 · agora/)).toBeTruthy();
    expect(screen.getByText(/Matemática · Básico/)).toBeTruthy();
    expect(screen.getByText(/próxima: Proficiente/)).toBeTruthy();
    expect(screen.getByText(/Resolver problemas com frações\./)).toBeTruthy();
    expect(screen.getAllByText(/Álvaro Souza/).length).toBeGreaterThan(1); // na estação e na lista da turma
    expect(screen.getByText("Beatriz Lima")).toBeTruthy();
    expect(screen.getByText("sem resultado nesta rodada")).toBeTruthy();
    expect(screen.getByText("Alunos (2)")).toBeTruthy();
    expect(rede.fetch.mock.calls[0][0]).toBe("/api/edutrilha/contexto/turma/ta");
  });

  it("turma que não é sua ou erro mostra aviso, sem quebrar", async () => {
    rede.fetch.mockResolvedValue(ok({ disponivel: false }));
    render(<TurmaPage turmaId="x" />);
    expect(await screen.findByText(/Não consegui abrir esta turma/)).toBeTruthy();
    cleanup();
    rede.fetch.mockRejectedValue(new Error("fora"));
    render(<TurmaPage turmaId="y" />);
    expect(await screen.findByText(/Não consegui abrir esta turma/)).toBeTruthy();
  });

  it("sem período e sem estações omite a parte e avisa", async () => {
    rede.fetch.mockResolvedValue(ok({ ...pagina, periodo_letivo: null, estacoes: [], alunos: [], total_alunos: 0 }));
    render(<TurmaPage turmaId="ta" />);
    expect(await screen.findByText(/ainda não tem estações/)).toBeTruthy();
    expect(screen.queryByText(/Período letivo/)).toBeNull();
    expect(screen.getByText(/Não encontrei alunos/)).toBeTruthy();
  });
});

describe("Detalhes no widget da turma", () => {
  it("cada turma tem um link para a página dela, separado do botão que seleciona", async () => {
    rede.status.mockResolvedValue({ perfil: "DOCENTE", is_admin: false });
    rede.fetch.mockResolvedValue(ok({
      conta: { id: "u", nome: "M", perfil: "DOCENTE" }, integracao: true,
      ficha: { nome: "M", cargo: "", especialidade: "", demonstracao: false, atual: true, escolas: [],
        turmas: [{ id: "ta", nome: "7º A", etapa: "EF", ano: "9º ano", escola_id: "e", vinculo: "ESP", faixas: [] }] },
    }));
    render(<ContextoDaConversa />);
    const link = await screen.findByLabelText("Detalhes da turma 7º A");
    expect(link.getAttribute("href")).toBe("/turma/ta");
    await waitFor(() => expect(screen.getByText("9º ano")).toBeTruthy()); // sem "º anoº ano"
  });
});

describe("anoPorExtenso", () => {
  it("aceita número puro e texto por extenso", () => {
    expect(anoPorExtenso("5")).toBe("5º ano");
    expect(anoPorExtenso("5º ano")).toBe("5º ano");
    expect(anoPorExtenso("3ª série")).toBe("3ª série");
    expect(anoPorExtenso("")).toBe("");
  });
});

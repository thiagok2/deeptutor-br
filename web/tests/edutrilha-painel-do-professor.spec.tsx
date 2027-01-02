/** Painel do professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, tarefa 9). */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { __reiniciarSelecao, lerSelecao } from "@/features/edutrilha/contexto/selecao";
import { SEM_TURMA } from "@/features/edutrilha/livros/CaminhosDoProfessor";
import { inicioDaConta } from "@/features/edutrilha/painel/inicio";
import {
  PainelDoProfessor,
  INDISPONIVEL,
  SEM_ESPECIALISTA,
  SEM_PEDAGOGICO,
  type DadosDoPainelDoProfessor,
} from "@/features/edutrilha/painel/PainelDoProfessor";

const h = vi.hoisted(() => ({
  fetch: vi.fn(),
  push: vi.fn(),
  replace: vi.fn(),
  normas: vi.fn(),
  papel: { carregando: false, docente: true, gestor: false, modoProfessor: false } as Record<string, boolean>,
  inicio: "/chat" as string | null,
}));
vi.mock("@/lib/api", () => ({ apiFetch: h.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: h.replace, push: h.push }) }));
vi.mock("@/features/edutrilha/papel/usePapel", () => ({ usePapel: () => h.papel }));
vi.mock("@/features/edutrilha/papel/Normas", () => ({ abrirNormas: h.normas }));
vi.mock("@/features/edutrilha/painel/inicio", async (original) => ({
  ...(await original<typeof import("@/features/edutrilha/painel/inicio")>()),
  useInicioDecidido: () => h.inicio,
}));

const turma = (id: string, escola = "e1", nome = `Turma ${id}`) => ({ turma_id: id, escola_id: escola, nome, escola: `Escola ${escola}` });
const dados = (d: Partial<DadosDoPainelDoProfessor>): DadosDoPainelDoProfessor => ({
  tem_turma: true,
  pedagogico: true,
  livros: 4,
  anos: [{ ano: "5", rotulo: "5º ano", turmas: [turma("t1")], turmas_total: 1, especialistas: { MT: true, LP: true } }],
  ...d,
});
const responde = (corpo: unknown) => h.fetch.mockResolvedValue({ ok: true, status: 200, json: async () => corpo });

beforeEach(() => {
  h.fetch.mockReset();
  h.push.mockReset();
  h.replace.mockReset();
  h.normas.mockReset();
  h.papel = { carregando: false, docente: true, gestor: false, modoProfessor: false };
  h.inicio = "/chat";
  __reiniciarSelecao();
});
afterEach(cleanup);

describe("especialistas", () => {
  it("abrir grava turma e componente (sem escola, para o docente) e vai ao chat", async () => {
    responde(dados({}));
    render(<PainelDoProfessor />);
    fireEvent.click(await screen.findByRole("button", { name: "Matemática · 5º ano" }));
    expect(lerSelecao()).toEqual({ turmaId: "t1", componente: "MT" });
    expect(h.push).toHaveBeenCalledWith("/chat");
  });

  it("o gestor no modo professor grava também a escola", async () => {
    h.papel = { carregando: false, docente: false, gestor: true, modoProfessor: true };
    responde(dados({}));
    render(<PainelDoProfessor />);
    fireEvent.click(await screen.findByRole("button", { name: "Língua Portuguesa · 5º ano" }));
    expect(lerSelecao()).toEqual({ escolaId: "e1", turmaId: "t1", componente: "LP" });
  });

  it("ano sem especialista fica desabilitado com o motivo", async () => {
    responde(
      dados({ anos: [{ ano: "1S", rotulo: "1ª série", turmas: [turma("t9")], turmas_total: 1, especialistas: { MT: false, LP: true } }] }),
    );
    render(<PainelDoProfessor />);
    const mt = await screen.findByRole("button", { name: "Matemática · 1ª série" });
    expect(mt).toHaveProperty("disabled", true);
    expect(mt.textContent).toContain(SEM_ESPECIALISTA);
    expect(screen.getByRole("button", { name: "Língua Portuguesa · 1ª série" })).toHaveProperty("disabled", false);
  });

  it("com mais de uma turma no ano, escolhe pela lista", async () => {
    responde(
      dados({ anos: [{ ano: "5", rotulo: "5º ano", turmas: [turma("t1"), turma("t2")], turmas_total: 45, especialistas: { MT: true, LP: true } }] }),
    );
    render(<PainelDoProfessor />);
    const lista = await screen.findByRole("combobox");
    fireEvent.change(lista, { target: { value: "t2" } });
    expect(screen.getByText(/Mostrando 2 de 45 turmas/)).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Matemática · 5º ano" }));
    expect(lerSelecao()).toEqual({ turmaId: "t2", componente: "MT" });
  });
});

describe("sem turma, sem rede", () => {
  it("sem turma: especialistas e banco desabilitados; livros abertos", async () => {
    responde(dados({ tem_turma: false, anos: [] }));
    render(<PainelDoProfessor />);
    await screen.findByTestId("especialistas-sem-turma");
    const banco = screen.getByText("Banco de questões").closest("button")!;
    expect(banco.disabled).toBe(true);
    expect(banco.textContent).toContain(SEM_TURMA);
    expect(screen.getByText("Matemática").closest("button")!.disabled).toBe(true);
    fireEvent.click(screen.getByText("Livros").closest("button")!);
    expect(h.push).toHaveBeenCalledWith("/learning/books");
  });

  it("rede sem normas: parceiro pedagógico desabilitado; com normas, abre a conversa", async () => {
    responde(dados({ pedagogico: false }));
    render(<PainelDoProfessor />);
    await waitFor(() => expect(screen.getByText(SEM_PEDAGOGICO)).toBeTruthy());
    cleanup();
    responde(dados({}));
    render(<PainelDoProfessor />);
    const botao = (await screen.findByText("Parceiro pedagógico")).closest("button")!;
    await waitFor(() => expect(botao.disabled).toBe(false));
    fireEvent.click(botao);
    expect(h.normas).toHaveBeenCalled();
    expect(h.push).toHaveBeenCalledWith("/chat");
  });

  it("o gestor no modo professor abre o parceiro pedagógico sem voltar ao painel do gestor", async () => {
    h.papel = { carregando: false, docente: false, gestor: true, modoProfessor: true };
    h.inicio = "/painel-do-professor";
    responde(dados({}));
    const { rerender } = render(<PainelDoProfessor />);
    const botao = (await screen.findByText("Parceiro pedagógico")).closest("button")!;
    await waitFor(() => expect(botao.disabled).toBe(false));
    fireEvent.click(botao);
    // abrirNormas troca o modo: a tela, ainda montada, deixa de ver o modo professor
    h.papel = { carregando: false, docente: false, gestor: true, modoProfessor: false };
    h.inicio = "/painel-do-gestor";
    rerender(<PainelDoProfessor />);
    expect(h.push).toHaveBeenCalledWith("/chat");
    expect(h.replace).not.toHaveBeenCalled();
  });

  it("servidor fora: aviso e a conversa continua", async () => {
    h.fetch.mockResolvedValue({ ok: false, status: 500, json: async () => ({}) });
    render(<PainelDoProfessor />);
    expect(await screen.findByRole("alert")).toBeTruthy();
    // sem resposta não se sabe o motivo: nada de "Para quem tem turma" nem "Ainda não disponível na sua rede"
    expect(screen.queryByText(SEM_TURMA)).toBeNull();
    expect(screen.queryByText(SEM_PEDAGOGICO)).toBeNull();
    expect(screen.getAllByText(INDISPONIVEL)).toHaveLength(4);
    fireEvent.click(screen.getByText("Nova conversa"));
    expect(h.push).toHaveBeenCalledWith("/chat");
  });
});

describe("quem não é professor", () => {
  it("vai ao seu início", async () => {
    h.papel = { carregando: false, docente: false, gestor: true, modoProfessor: false };
    h.inicio = "/painel-do-gestor";
    responde(dados({}));
    render(<PainelDoProfessor />);
    await waitFor(() => expect(h.replace).toHaveBeenCalledWith("/painel-do-gestor"));
  });

  it("enquanto o início não chega, fica", async () => {
    h.papel = { carregando: false, docente: false, gestor: true, modoProfessor: false };
    h.inicio = null;
    responde(dados({}));
    render(<PainelDoProfessor />);
    await screen.findByRole("button", { name: "Matemática · 5º ano" });
    expect(h.replace).not.toHaveBeenCalled();
  });

  it("o gestor no modo professor volta ao modo gestor e ao painel dele", async () => {
    h.papel = { carregando: false, docente: false, gestor: true, modoProfessor: true };
    h.inicio = "/painel-do-professor";
    responde(dados({}));
    render(<PainelDoProfessor />);
    fireEvent.click(await screen.findByText("Voltar ao modo gestor"));
    expect(h.push).toHaveBeenCalledWith("/painel-do-gestor");
  });

  it("o docente não vê a volta ao modo gestor", async () => {
    responde(dados({}));
    render(<PainelDoProfessor />);
    await screen.findByRole("button", { name: "Matemática · 5º ano" });
    expect(screen.queryByText("Voltar ao modo gestor")).toBeNull();
  });

  it("o professor fica", async () => {
    responde(dados({}));
    render(<PainelDoProfessor />);
    await screen.findByRole("button", { name: "Matemática · 5º ano" });
    expect(h.replace).not.toHaveBeenCalled();
  });
});

describe("início de cada perfil (D6)", () => {
  const conta = (c: Record<string, unknown>) => ({ authenticated: true, is_admin: false, ...c }) as never;
  const admin = (ver_como: unknown) => ({ authenticated: true, is_admin: true, ver_como }) as never;

  it.each([
    ["admin na própria tela", admin(null), "gestor", "/painel"],
    ["gestor da rede no modo gestor", conta({ perfil: "GESTOR_REDE" }), "gestor", "/painel-do-gestor"],
    ["gestor escolar no modo normas", conta({ perfil: "GESTOR_ESCOLAR" }), "normas", "/painel-do-gestor"],
    ["gestor escolar no modo professor", conta({ perfil: "GESTOR_ESCOLAR" }), "professor", "/painel-do-professor"],
    ["admin como gestor da rede, modo gestor", admin({ conta_id: null, nome: "R", perfil: "GESTOR_REDE" }), "gestor", "/painel-do-gestor"],
    ["admin como gestor da rede, modo professor", admin({ conta_id: null, nome: "R", perfil: "GESTOR_REDE" }), "professor", "/painel-do-professor"],
    ["docente", conta({ perfil: "DOCENTE" }), "gestor", "/painel-do-professor"],
    ["docente (modo guardado não muda nada)", conta({ perfil: "DOCENTE" }), "professor", "/painel-do-professor"],
    ["admin vendo um docente", admin({ conta_id: "p", nome: "P", perfil: "DOCENTE" }), "gestor", "/painel-do-professor"],
    // spec 20261231-1253, D2: o admin vendo uma pessoa gestora começa no painel do gestor (antes, no chat).
    ["admin vendo uma pessoa gestora", admin({ conta_id: "g", nome: "G", perfil: "GESTOR_REDE" }), "gestor", "/painel-do-gestor"],
    ["admin vendo uma pessoa gestora, modo professor", admin({ conta_id: "g", nome: "G", perfil: "GESTOR_ESCOLAR" }), "professor", "/painel-do-professor"],
    ["aluno", conta({ perfil: "ALUNO" }), "gestor", "/chat"],
    ["conta sem perfil", conta({}), "gestor", "/chat"],
  ] as const)("%s", (_quem, status, modo, inicio) => {
    expect(inicioDaConta(status, modo)).toBe(inicio);
  });

  it("sem status, o chat", () => {
    expect(inicioDaConta(null)).toBe("/chat");
  });
});

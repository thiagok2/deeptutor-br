/** Painel do gestor (specs/20261226-2350-painel-do-gestor): início, menu, números e ações. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { inicioDaConta } from "@/features/edutrilha/painel/inicio";
import { acoesVisiveis, numeroCurto, WIDGETS_DO_GESTOR } from "@/features/edutrilha/painel/itens";
import { mostrar, PainelDoGestor } from "@/features/edutrilha/painel/PainelDoGestor";
import { MenuVerComo } from "@/features/edutrilha/VerComo";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => null }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), push: vi.fn() }) }));

const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
});
afterEach(cleanup);

describe("início do gestor (D2, P3)", () => {
  it("gestor da rede e escolar começam no painel do gestor", () => {
    expect(inicioDaConta({ authenticated: true, is_admin: false, perfil: "GESTOR_REDE" } as never)).toBe("/painel-do-gestor");
    expect(inicioDaConta({ authenticated: true, is_admin: false, perfil: "GESTOR_ESCOLAR" } as never)).toBe("/painel-do-gestor");
  });

  it("professor continua no chat", () => {
    expect(inicioDaConta({ authenticated: true, is_admin: false, perfil: "DOCENTE" } as never)).toBe("/chat");
  });

  it("admin como gestor da rede vai ao painel do gestor; vendo uma pessoa gestora, ao chat", () => {
    const comoRede = { conta_id: null, nome: "Rede", perfil: "GESTOR_REDE", rede: { nome: "Rede" } };
    expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: comoRede } as never)).toBe("/painel-do-gestor");
    const pessoa = { conta_id: "u1", nome: "G", perfil: "GESTOR_REDE" };
    expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: pessoa } as never)).toBe("/chat");
  });
});

describe("menu do usuário", () => {
  it("o gestor vê só o item Painel, que leva ao painel dele", async () => {
    rede.status.mockResolvedValue({ authenticated: true, is_admin: false, perfil: "GESTOR_ESCOLAR" });
    render(<MenuVerComo />);
    const item = await screen.findByText("Painel");
    expect(item.closest("a")?.getAttribute("href")).toBe("/painel-do-gestor");
    expect(screen.queryByText("Acessar como gestor de uma rede")).toBeNull();
  });

  it("o professor não vê nada", async () => {
    rede.status.mockResolvedValue({ authenticated: true, is_admin: false, perfil: "DOCENTE" });
    const { container } = render(<MenuVerComo />);
    await waitFor(() => expect(rede.status).toHaveBeenCalled());
    expect(container.textContent).toBe("");
  });
});

describe("números", () => {
  const tokens = WIDGETS_DO_GESTOR.find((w) => w.chave === "tokens")!;
  const conversas = WIDGETS_DO_GESTOR.find((w) => w.chave === "conversas")!;
  const totais = { cadastrados: 3, ativos: 2, conversas: 31, respostas: 120, tokens: 845_000, parcial: false };

  it("tokens em forma curta", () => {
    expect(numeroCurto(950)).toBe("950");
    expect(numeroCurto(845_000)).toBe("845 mil");
    expect(numeroCurto(1_200_000)).toBe("1,2 milhão");
    expect(numeroCurto(2_100_000)).toBe("2,1 milhões");
  });

  it("— sem dado, ≈ quando parcial, … carregando (P4)", () => {
    expect(mostrar(null, conversas, false)).toBe("—");
    expect(mostrar(totais, conversas, true)).toBe("…");
    expect(mostrar(totais, tokens, false)).toBe("845 mil");
    expect(mostrar({ ...totais, parcial: true }, conversas, false)).toBe("≈ 31");
  });
});

describe("ações (R4.2)", () => {
  it("ação sem permissão não aparece", () => {
    expect(acoesVisiveis(null).map((a) => a.chave)).toEqual(["parceiro"]);
    expect(acoesVisiveis({ normas: true, modo_professor: false, equipe: false }).map((a) => a.chave)).toEqual(["parceiro", "normas"]);
    expect(acoesVisiveis({ normas: true, modo_professor: true, equipe: true })).toHaveLength(4);
  });

  it("a tela mostra o alcance, o geral e só as ações permitidas", async () => {
    rede.fetch.mockResolvedValue(
      ok({
        dias: 7,
        alcance: { tipo: "escola", nome: "Escola A", professores: 10, turmas: 14, cadastrados: 12, ativos: 4, conversas: 31, respostas: 120, tokens: 845000, parcial: false },
        geral: { cadastrados: 60, ativos: 9, conversas: 70, respostas: 300, tokens: 2100000, parcial: false },
        acoes: { normas: true, modo_professor: false, equipe: false },
      }),
    );
    render(<PainelDoGestor />);
    expect(await screen.findByText("Escola: Escola A")).toBeTruthy();
    expect(screen.getByText("últimos 7 dias")).toBeTruthy();
    expect(screen.getByText("845 mil")).toBeTruthy();
    expect(screen.getByText("em todo o Tutor: 2,1 milhões")).toBeTruthy();
    expect(screen.getByText("Conversar com um parceiro que entende das normas e regras")).toBeTruthy();
    expect(screen.queryByText("Conversar como professor")).toBeNull();
    expect(screen.queryByText("Equipe e cota")).toBeNull();
  });

  it("o botão de informação abre o detalhe do número", async () => {
    rede.fetch.mockResolvedValue(
      ok({
        dias: 7,
        alcance: { tipo: "rede", nome: "Rede X", professores: 3, turmas: 14, cadastrados: 3, ativos: 1, conversas: 5, respostas: 7, tokens: 61969, parcial: false },
        geral: { cadastrados: 5, ativos: 2, conversas: 6, respostas: 8, tokens: 68162, parcial: false },
        acoes: { normas: false, modo_professor: false, equipe: false },
      }),
    );
    render(<PainelDoGestor />);
    fireEvent.click(await screen.findByLabelText("O que é Tokens"));
    const modal = screen.getByRole("dialog", { name: "Tokens" });
    expect(modal.textContent).toContain("750 palavras");
    expect(modal.textContent).toContain("Todo o Tutor (todas as redes)");
    expect(modal.textContent).toContain("62 mil");
    fireEvent.click(screen.getByLabelText("Fechar"));
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});

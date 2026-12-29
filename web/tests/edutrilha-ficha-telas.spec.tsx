/** Cabeçalho de identidade, página-resumo e lista de professores. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CabecalhoIdentidade } from "@/features/edutrilha/identidade/CabecalhoIdentidade";
import { FichaPage } from "@/features/edutrilha/identidade/FichaPage";
import { ProfessoresPage } from "@/features/edutrilha/identidade/ProfessoresPage";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));
const rotas = vi.hoisted(() => ({ push: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ push: rotas.push, replace: vi.fn(), prefetch: vi.fn() }) }));
// O caminho de volta ao início (pedido de 29/12) tem o seu próprio teste (edutrilha-caminho-de-volta.spec.tsx).
vi.mock("@/features/edutrilha/identidade/CaminhoDeVolta", () => ({ CaminhoDeVolta: () => null }));

const ficha = {
  conta: { id: "u1", nome: "Maria Silva", perfil: "DOCENTE" },
  integracao: true,
  ficha: {
    nome: "Maria Silva", cargo: "Professora", especialidade: "", demonstracao: false, atual: true,
    escolas: [{ id: "e1", nome: "Escola Nabuco", funcao: "PROFESSOR", rede: "Rede Maceió" }],
    turmas: [{ id: "t1", nome: "5º A", etapa: "FUNDAMENTAL_I", ano: "5", escola_id: "e1", vinculo: "TITULAR",
      faixas: [{ componente: "MT", faixa: "F2", nome: "Estação 2", nivel: 2, quantidade: 7 }] }],
  },
};
const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
});
afterEach(cleanup);

describe("CabecalhoIdentidade", () => {
  it("mostra só o primeiro nome; função e escola ficam no quadro, que leva ao resumo", async () => {
    rede.status.mockResolvedValue({ display_name: "Maria Silva", perfil: "DOCENTE" });
    rede.fetch.mockResolvedValue(ok(ficha));
    render(<CabecalhoIdentidade />);
    const botao = await screen.findByRole("button", { name: /Maria: ver função e escola/ });
    expect(botao.textContent).toBe("Maria");
    expect(screen.queryByText("Escola Nabuco")).toBeNull();
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    fireEvent.click(botao);
    expect(await screen.findByText("Escola Nabuco")).toBeTruthy();
    expect(screen.getByText("Docente")).toBeTruthy();
    expect(screen.getByText("Maria Silva")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: "Ver meu resumo" }));
    expect(rotas.push).toHaveBeenCalledWith("/ficha");
  });

  it("sem ficha o quadro mostra só nome e função", async () => {
    rede.status.mockResolvedValue({ display_name: "Maria Silva", perfil: "DOCENTE" });
    rede.fetch.mockRejectedValue(new Error("fora"));
    render(<CabecalhoIdentidade />);
    fireEvent.click(await screen.findByRole("button", { name: /Maria: ver função e escola/ }));
    expect(await screen.findByText("Docente")).toBeTruthy();
    expect(screen.queryByText("Escola")).toBeNull();
  });

  it("conta sem perfil do EduTrilha não mostra nada e não consulta a ficha", async () => {
    rede.status.mockResolvedValue({ username: "admin", perfil: null });
    const { container } = render(<CabecalhoIdentidade />);
    await waitFor(() => expect(rede.status).toHaveBeenCalled());
    expect(container.textContent).toBe("");
    expect(rede.fetch).not.toHaveBeenCalled();
  });
});

describe("FichaPage", () => {
  it("lista escolas, turmas e estações, e pede a ficha do professor escolhido", async () => {
    rede.fetch.mockResolvedValue(ok(ficha));
    render(<FichaPage userId="u1" />);
    expect(await screen.findByText("5º A")).toBeTruthy();
    expect(screen.getByText(/Matemática · Estação 2 · 7 alunos/)).toBeTruthy();
    expect(rede.fetch.mock.calls[0][0]).toBe("/api/edutrilha/ficha/u1");
  });

  it("falha ou sem permissão mostra aviso, não quebra", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 403, json: async () => ({}) });
    render(<FichaPage userId="u1" />);
    expect(await screen.findByText(/Não consegui abrir/)).toBeTruthy();
  });
});

describe("ProfessoresPage", () => {
  it("busca no servidor, pagina e aponta cada professor para a ficha", async () => {
    rede.fetch.mockResolvedValue(
      ok({ integracao: true, total: 45, itens: [{ id: "u1", nome: "Maria Silva", perfil: "DOCENTE", escola: "Escola Nabuco", rede: "Rede Maceió", outras_escolas: 0 }] }),
    );
    render(<ProfessoresPage />);
    const nome = await screen.findByText("Maria Silva");
    expect(nome.closest("a")?.getAttribute("href")).toBe("/ficha/u1");
    fireEvent.change(screen.getByLabelText("Filtrar por escola"), { target: { value: "nabuco" } });
    await waitFor(() => expect(rede.fetch.mock.calls.at(-1)?.[0]).toContain("escola=nabuco"));
    expect(rede.fetch.mock.calls.at(-1)?.[0]).toContain("pagina=1");
    fireEvent.click(screen.getByText("Próxima"));
    await waitFor(() => expect(rede.fetch.mock.calls.at(-1)?.[0]).toContain("pagina=2"));
  });
});

import { SaudacaoDoProfessor } from "@/features/edutrilha/identidade/SaudacaoDoProfessor";

describe("SaudacaoDoProfessor", () => {
  it("chama pelo primeiro nome e sugere uma das turmas; sem ficha não mostra nada", async () => {
    rede.fetch.mockResolvedValue(ok(ficha));
    const { container } = render(<SaudacaoDoProfessor />);
    expect(await screen.findByText(/Maria, que tal uma atividade para o 5º A/)).toBeTruthy();
    fireEvent.click(screen.getByText("Outra ideia"));
    expect(container.textContent).toContain("5º A");
    cleanup();
    rede.fetch.mockResolvedValue({ ok: false, status: 500, json: async () => ({}) });
    const vazio = render(<SaudacaoDoProfessor />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(vazio.container.textContent).toBe("");
  });
});

import { MarcaDeDesenvolvimento, SeloDeBuild, formatarBuild, formatarBuildCurto } from "@/features/edutrilha/MarcaDeDesenvolvimento";

describe("marca de desenvolvimento", () => {
  it("formata a data do build em Maceió e avisa quando falta", () => {
    expect(formatarBuild("2026-12-10T14:05:00Z")).toBe("10/12/2026 às 11:05");
    expect(formatarBuild(undefined)).toContain("indisponível");
    expect(formatarBuild("lixo")).toContain("indisponível");
  });
  it("o selo do rodapé traz a data curta e a marca não repete o texto de build", () => {
    expect(formatarBuildCurto("2026-12-10T14:05:00Z")).toBe("10/12 11:05");
    expect(formatarBuildCurto(undefined)).toBe("");
    const { container } = render(<SeloDeBuild />);
    expect(container.textContent).toContain("Em desenvolvimento");
    const marca = render(<MarcaDeDesenvolvimento />);
    expect(marca.container.textContent).not.toContain("build");
  });
  it("aparece sem capturar cliques", () => {
    const { container } = render(<MarcaDeDesenvolvimento />);
    expect(container.textContent).toContain("Em desenvolvimento");
    expect(container.firstElementChild?.className).toContain("pointer-events-none");
  });
});

/** Painel do administrador (specs/20261226-2200-painel-do-administrador): início da conta, widgets e ações. */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { readFileSync } from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { destinoDoLogin, inicioDaConta } from "@/features/edutrilha/painel/inicio";
import { ACOES, destinoDaAcao, WIDGETS } from "@/features/edutrilha/painel/itens";
import { PainelDoAdmin } from "@/features/edutrilha/painel/PainelDoAdmin";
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

describe("início da conta", () => {
  it("o administrador na própria tela começa no Painel; os outros, no chat (P1, P2)", () => {
    expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: null } as never)).toBe("/painel");
    expect(inicioDaConta({ authenticated: true, is_admin: false } as never)).toBe("/chat");
    expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: { conta_id: "p", nome: "P", perfil: "DOCENTE" } } as never)).toBe("/painel-do-professor");
    expect(inicioDaConta(null)).toBe("/chat");
  });

  it("depois do login, o destino pedido vale; só o padrão vira o início da conta", () => {
    const admin = { authenticated: true, is_admin: true } as never;
    expect(destinoDoLogin("/", admin)).toBe("/painel");
    expect(destinoDoLogin("/knowledge-bases", admin)).toBe("/knowledge-bases");
    expect(destinoDoLogin("/", { authenticated: true, is_admin: false } as never)).toBe("/chat");
  });

  it("as linhas do fork continuam no login e na aba Início (guarda do upstream)", () => {
    const ler = (arquivo: string) => readFileSync(path.resolve(__dirname, "..", arquivo), "utf8");
    const login = ler("app/(auth)/login/page.tsx");
    expect(login.match(/destinoDoLogin\(resolvedNext\(\), status\)/g)).toHaveLength(2);
    const abas = ler("components/sidebar/CategoryNavigation.tsx");
    expect(abas).toContain("const inicio = useInicio()");
    expect(abas).toContain("if (category.id === 'home' && inicio !== category.href) navigateTask(inicio, router.push)");
  });
});

describe("ações", () => {
  it("a ação com parceiro fica em breve enquanto ele não existe (R3.2)", () => {
    const mercado = ACOES.find((a) => a.parceiro)!;
    expect(destinoDaAcao(mercado, [])).toBeNull();
    expect(destinoDaAcao(mercado, [mercado.parceiro!])).toBe(`/partners/${mercado.parceiro}`);
    const conversa = ACOES.find((a) => a.rotulo === "Iniciar conversa")!;
    expect(destinoDaAcao(conversa, [])).toBe("/chat");
  });
});

describe("Painel", () => {
  it("mostra os números, '—' no que falhou e as ações", async () => {
    rede.fetch.mockResolvedValue(
      ok({
        numeros: {
          usuarios: { total: 6, DOCENTE: 4, GESTOR_ESCOLAR: 0, GESTOR_REDE: 1, admin: 1, outros: 0 },
          ativos: { sete_dias: 3, trinta_dias: 5 },
          bases: { total: 30 },
          questoes: null,
          parceiros: { total: 44, do_gestor: 23, municipios: 22, estaduais: 1, especialistas: 18, portugues: 9, matematica: 9, outros: 3 },
        },
        parceiros_existentes: [],
      }),
    );
    render(<PainelDoAdmin />);
    const usuarios = await screen.findByRole("region", { name: "Usuários" });
    await waitFor(() => expect(usuarios.textContent).toContain("6"));
    expect(usuarios.textContent).toContain("4 professores");
    expect(screen.getByRole("region", { name: "Ativos em 7 dias" }).textContent).toContain("5 em 30 dias");
    expect(screen.getByRole("region", { name: "Questões no banco" }).textContent).toContain("—");
    expect(screen.getByRole("link", { name: /Acessar como gestor de uma rede/ }).getAttribute("href")).toBe("/como-gestor");
    expect(screen.getByRole("link", { name: /Iniciar conversa/ }).getAttribute("href")).toBe("/chat");
    expect(screen.getByRole("link", { name: /área de aprendizagem/ }).getAttribute("href")).toBe("/learning");
    expect(screen.queryByRole("link", { name: /especialista de mercado/ })).toBeNull();
    expect(screen.getByText("em breve")).toBeTruthy();
    // Pedido de 31/12 (spec 20261231-1253): os botões do fim saíram (o "ver como" segue no menu do usuário).
    expect(screen.queryByRole("button", { name: /Ver como professor sorteado/ })).toBeNull();
    expect(screen.queryByRole("link", { name: "Administração" })).toBeNull();
    const daRede = screen.getByRole("region", { name: "Especialistas nos municípios" }).textContent;
    expect(daRede).toContain("23");
    expect(daRede).toContain("Educação de 22 municípios e 1 rede estadual");
    const didaticos = screen.getByRole("region", { name: "Especialistas didáticos" }).textContent;
    expect(didaticos).toContain("18");
    expect(didaticos).toContain("9 de Português · 9 de Matemática");
    expect(screen.getByRole("region", { name: "Mensagens sem resposta" })).toBeTruthy();
    expect(WIDGETS).toHaveLength(7);
  });

  it("cada número leva à sua área (pedido de 31/12)", async () => {
    rede.fetch.mockResolvedValue(ok({ numeros: {}, parceiros_existentes: [] }));
    render(<PainelDoAdmin />);
    const destinos: Record<string, string> = {
      "Usuários": "/admin/users",
      "Ativos em 7 dias": "/professores",
      "Bases de conhecimento": "/knowledge-bases",
      "Questões no banco": "/banco-de-questoes",
      "Especialistas nos municípios": "/partners",
      "Especialistas didáticos": "/partners",
    };
    for (const [rotulo, href] of Object.entries(destinos)) {
      expect((await screen.findByRole("link", { name: `Abrir ${rotulo}` })).getAttribute("href")).toBe(href);
    }
  });

  it("sem resposta do servidor, avisa e mantém as ações", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 500, json: async () => ({}) });
    render(<PainelDoAdmin />);
    expect(await screen.findByRole("alert")).toBeTruthy();
    expect(screen.getByRole("link", { name: /Iniciar conversa/ })).toBeTruthy();
  });

  it("o menu do usuário tem o item Painel para o administrador", async () => {
    rede.status.mockResolvedValue({ is_admin: true, ver_como: null });
    render(<MenuVerComo />);
    expect((await screen.findByRole("link", { name: "Painel" })).getAttribute("href")).toBe("/painel");
  });

  it("vendo uma pessoa gestora, o menu leva ao Painel do gestor e mantém o Voltar (spec 20261231-1253, D2)", async () => {
    rede.status.mockResolvedValue({ is_admin: true, ver_como: { conta_id: "g1", nome: "G", perfil: "GESTOR_ESCOLAR" } });
    render(<MenuVerComo />);
    expect((await screen.findByRole("link", { name: "Painel" })).getAttribute("href")).toBe("/painel-do-gestor");
    expect(screen.getByRole("button", { name: "Voltar à minha tela" })).toBeTruthy();
  });

  it("vendo um docente, o menu não mostra o Painel do gestor", async () => {
    rede.status.mockResolvedValue({ is_admin: true, ver_como: { conta_id: "d1", nome: "D", perfil: "DOCENTE" } });
    render(<MenuVerComo />);
    expect(await screen.findByRole("button", { name: "Voltar à minha tela" })).toBeTruthy();
    expect(screen.queryByRole("link", { name: "Painel" })).toBeNull();
  });
});

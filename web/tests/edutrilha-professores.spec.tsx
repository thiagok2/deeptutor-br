/** Equipe e cota com todos os professores do EduTrilha (specs/20261231-1710-equipe-com-todos-os-professores). */
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ProfessoresPage, textoDaSituacao } from "@/features/edutrilha/identidade/ProfessoresPage";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));
vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (k: string) => k, i18n: { language: "pt" } }) }));

const hoje = new Date();
const ana = {
  id: "ua", nome: "Ana Lima", perfil: "DOCENTE", escola: "Escola Um", rede: "Rede Municipal de Maceió", outras_escolas: 0,
  conta: true, situacao: "usou", ultimo_uso: hoje.toISOString(), entrou_em: "2026-12-01T10:00:00+00:00",
  uso: { janela_pct: 10, semana_pct: 5, bloqueado: false }, cpf: "52998224725",
};
const caio = { ...ana, id: "uc", nome: "Caio Melo", situacao: "entrou", ultimo_uso: null, cpf: "" };
const dora = {
  id: "et:pd", nome: "Dora Alves", perfil: "GESTOR_ESCOLAR", escola: "Escola Um", rede: "Rede Municipal de Maceió",
  outras_escolas: 0, conta: false, situacao: "nao_entrou", ultimo_uso: null, entrou_em: null, uso: null,
};
const resposta = (extra: object = {}) => ({
  ok: true,
  status: 200,
  json: async () => ({
    integracao: true, administrador: true, total: 3, resumo: { pessoas: 3, acessaram: 2, usaram_7_dias: 1 },
    itens: [ana, caio, dora], ...extra,
  }),
});

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockResolvedValue({ is_admin: true, ver_como: null });
});
afterEach(cleanup);

describe("textoDaSituacao", () => {
  const agora = new Date(2026, 11, 31, 15, 0);
  it("diz há quanto tempo usou, ou se só entrou, ou se nem entrou", () => {
    const usou = (d: Date) => textoDaSituacao({ ...ana, ultimo_uso: d.toISOString() } as never, agora);
    expect(usou(new Date(2026, 11, 31, 8, 0))).toBe("Usou hoje");
    expect(usou(new Date(2026, 11, 30, 23, 0))).toBe("Usou ontem");
    expect(usou(new Date(2026, 11, 21, 12, 0))).toBe("Usou há 10 dias");
    expect(textoDaSituacao(caio as never, agora)).toBe("Entrou, ainda sem conversa");
    expect(textoDaSituacao(dora as never, agora)).toBe("Ainda não entrou");
  });
});

describe("Equipe e cota com todos os professores", () => {
  it("números do topo, quem acessou primeiro e separador de quem não entrou", async () => {
    rede.fetch.mockResolvedValue(resposta());
    render(<ProfessoresPage />);
    expect(await screen.findByText("2 de 3 acessaram o Tutor")).toBeTruthy();
    expect(screen.getByRole("heading", { level: 1, name: "Equipe e cota" })).toBeTruthy();
    expect(within(screen.getByRole("region", { name: "Pessoas" })).getByText("3")).toBeTruthy();
    expect(within(screen.getByRole("region", { name: "Usaram em 7 dias" })).getByText("1")).toBeTruthy();
    expect(screen.getByText("Usou hoje")).toBeTruthy();
    expect(screen.getByText("Entrou, ainda sem conversa")).toBeTruthy();
    expect(screen.getByText("Ainda não entrou")).toBeTruthy();
    expect(screen.getByText("Ainda não entraram (1)")).toBeTruthy();
  });

  it("Ficha, uso, CPF e ações só para quem tem conta", async () => {
    rede.fetch.mockResolvedValue(resposta());
    render(<ProfessoresPage />);
    const nomeDaAna = await screen.findByText("Ana Lima");
    expect(nomeDaAna.closest("a")?.getAttribute("href")).toBe("/ficha/ua");
    expect(screen.getByRole("button", { name: "Ver como Ana Lima" })).toBeTruthy();
    expect(screen.getByText("CPF 529.982.247-25")).toBeTruthy();
    expect(screen.getByText("Dora Alves").closest("a")).toBeNull();
    expect(screen.queryByRole("button", { name: "Ver como Dora Alves" })).toBeNull();
    expect(screen.queryByLabelText("Zerar Dora Alves")).toBeNull();
    const linhaDaDora = screen.getByText("Dora Alves").closest("tr") as HTMLElement;
    expect(linhaDaDora.getAttribute("data-situacao")).toBe("nao_entrou");
    expect(within(linhaDaDora).queryByText(/CPF/)).toBeNull();
  });

  it("filtro rápido manda o acesso ao servidor e marca o botão escolhido", async () => {
    rede.fetch.mockResolvedValue(resposta());
    render(<ProfessoresPage />);
    await screen.findByText("Ana Lima");
    expect(rede.fetch.mock.calls.at(-1)?.[0]).toContain("acesso=todos");
    const botao = screen.getByRole("button", { name: "Ainda não entraram" });
    fireEvent.click(botao);
    await waitFor(() => expect(rede.fetch.mock.calls.at(-1)?.[0]).toContain("acesso=nao_entraram"));
    expect(botao.getAttribute("aria-pressed")).toBe("true");
    expect(screen.getByRole("button", { name: "Todos" }).getAttribute("aria-pressed")).toBe("false");
  });

  it("sem o EduTrilha avisa que a lista é só de contas", async () => {
    rede.fetch.mockResolvedValue(resposta({ integracao: false, itens: [ana], total: 1, resumo: { pessoas: 1, acessaram: 1, usaram_7_dias: 1 } }));
    render(<ProfessoresPage />);
    expect(await screen.findByText(/a lista mostra só quem tem conta no Tutor/)).toBeTruthy();
  });

  it("a explicação longa fica na dica", async () => {
    rede.fetch.mockResolvedValue(resposta());
    render(<ProfessoresPage />);
    await screen.findByText("Ana Lima");
    expect(screen.queryByText(/zerar libera sem apagar o histórico/)).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Sobre esta tela" }));
    expect(screen.getByText(/zerar libera sem apagar o histórico/)).toBeTruthy();
  });
});

describe("folha estreita (celular e tablet)", () => {
  it("a lista vira cartões pela largura da folha (container query no theme.css)", async () => {
    const { readFileSync } = await import("node:fs");
    const { join } = await import("node:path");
    const css = readFileSync(join(__dirname, "..", "features/edutrilha/theme.css"), "utf8");
    expect(css).toMatch(/@container \(max-width: 680px\) \{\s*\.et-equipe,/);
    rede.fetch.mockResolvedValue(resposta());
    render(<ProfessoresPage />);
    const linha = (await screen.findByText("Ana Lima")).closest("tr") as HTMLElement;
    expect(linha.className).toContain("et-equipe-linha");
    expect(screen.getByRole("table").className).toContain("et-equipe");
  });
});

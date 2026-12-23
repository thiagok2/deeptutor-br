/** Tela única de professores (specs/20261223-1130-tela-de-professores): uso, CPF e ações na mesma lista. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ProfessoresPage } from "@/features/edutrilha/identidade/ProfessoresPage";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));
vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (k: string) => k, i18n: { language: "pt" } }) }));

const maria = {
  id: "u1", nome: "Maria Silva", perfil: "DOCENTE", escola: "Escola Nabuco", rede: "Rede Maceió", outras_escolas: 0,
  uso: { janela_pct: 85, semana_pct: 10, bloqueado: true },
};
const lista = (extra: object, item: object = maria) => ({ ok: true, status: 200, json: async () => ({ integracao: true, total: 1, itens: [item], ...extra }) });

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockResolvedValue({ is_admin: true, ver_como: null });
});
afterEach(cleanup);

describe("ProfessoresPage (tela única)", () => {
  it("administrador: CPF, uso, Ver como e zerar só depois da confirmação", async () => {
    rede.fetch.mockImplementation(async (_url: string, init?: RequestInit) =>
      init?.method === "POST" ? { ok: true, status: 200, json: async () => ({ ok: true }) } : lista({ administrador: true }, { ...maria, cpf: "52998224725" }),
    );
    render(<ProfessoresPage />);
    expect(await screen.findByText("CPF 529.982.247-25")).toBeTruthy();
    expect(screen.getByText("No limite")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Ver como Maria Silva" })).toBeTruthy();

    fireEvent.change(screen.getByLabelText("Zerar Maria Silva"), { target: { value: "janela" } });
    expect(rede.fetch.mock.calls.some(([, i]) => i?.method === "POST")).toBe(false); // ainda não zerou
    fireEvent.click(screen.getByText("Zerar"));
    await waitFor(() => {
      const post = rede.fetch.mock.calls.find(([, i]) => i?.method === "POST");
      expect(post?.[0]).toBe("/api/edutrilha/cota/u1/zerar");
      expect(post?.[1].body).toBe(JSON.stringify({ alvo: "janela" }));
    });
  });

  it("gestor de rede: sem CPF e sem Ver como, mas pode zerar", async () => {
    rede.fetch.mockResolvedValue(lista({ administrador: false }));
    render(<ProfessoresPage />);
    expect(await screen.findByText("Maria Silva")).toBeTruthy();
    expect(screen.queryByText(/CPF/)).toBeNull();
    expect(screen.queryByRole("button", { name: /Ver como/ })).toBeNull();
    expect(screen.getByLabelText("Zerar Maria Silva")).toBeTruthy();
  });

  it("sem permissão mostra o aviso e nenhuma lista", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 403, json: async () => ({}) });
    render(<ProfessoresPage />);
    expect(await screen.findByText(/administrador e do gestor/)).toBeTruthy();
    expect(screen.queryByRole("table")).toBeNull();
  });
});

/** Tela da equipe: lista, confirma em duas etapas e zera sem apagar nada. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { EquipePage } from "@/features/edutrilha/equipe/EquipePage";

const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (k: string) => k, i18n: { language: "pt" } }) }));

const equipe = { professores: [{ id: "u1", nome: "Maria Silva", funcao: "DOCENTE", janela_pct: 85, semana_pct: 10, bloqueado: false }] };

beforeEach(() => rede.fetch.mockReset());
afterEach(cleanup);

describe("EquipePage", () => {
  it("lista o professor e só zera depois da confirmação", async () => {
    rede.fetch.mockImplementation(async (url: string, init?: RequestInit) =>
      init?.method === "POST" ? { ok: true, status: 200, json: async () => ({ ok: true }) } : { ok: true, status: 200, json: async () => equipe },
    );
    render(<EquipePage />);
    expect(await screen.findByText("Maria Silva")).toBeTruthy();
    fireEvent.change(screen.getByLabelText("Zerar Maria Silva"), { target: { value: "janela" } });
    expect(rede.fetch.mock.calls.some(([, i]) => i?.method === "POST")).toBe(false); // ainda não zerou
    fireEvent.click(screen.getByText("Zerar"));
    await waitFor(() => {
      const post = rede.fetch.mock.calls.find(([, i]) => i?.method === "POST");
      expect(post?.[0]).toBe("/api/edutrilha/cota/u1/zerar");
      expect(post?.[1].body).toBe(JSON.stringify({ alvo: "janela" }));
    });
  });

  it("sem permissão mostra o aviso e nenhuma lista", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 403, json: async () => ({}) });
    render(<EquipePage />);
    expect(await screen.findByText(/administrador e do gestor/)).toBeTruthy();
    expect(screen.queryByRole("table")).toBeNull();
  });
});

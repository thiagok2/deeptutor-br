/** Medidor de cota do professor: aparece só quando a cota está ligada e o servidor responde. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { MedidorDeCota } from "@/features/edutrilha/cota/MedidorDeCota";

const guiada = vi.hoisted(() => ({ lista: { seletorDeModelo: false } as unknown }));
const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => guiada.lista }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("react-i18next", () => ({
  useTranslation: () => ({
    t: (k: string, o?: Record<string, unknown>) =>
      o ? k.replace(/\{\{(\w+)\}\}/g, (_, n) => String(o[n])) : k,
    i18n: { language: "pt" },
  }),
}));

const base = { ativa: true, livre: false, bloqueado: false, janela_pct: 40, semana_pct: 12, janela_aberta: true, janela_renova_em: 1_900_000_000, semana_renova_em: 1_900_500_000, perguntas_janela: 45, perguntas_semana: 300 };
const responde = (corpo: unknown, ok = true) => rede.fetch.mockResolvedValue({ ok, json: async () => corpo });

beforeEach(() => {
  guiada.lista = { seletorDeModelo: false };
  rede.fetch.mockReset();
});
afterEach(cleanup);

describe("MedidorDeCota", () => {
  it("mostra a porcentagem e, aberto, os dois limites sem tokens nem modelo", async () => {
    responde(base);
    render(<MedidorDeCota terminou={false} />);
    const botao = await screen.findByRole("button", { name: /Seu uso do Edu/ });
    expect(botao.textContent).toBe("40%");
    fireEvent.click(botao);
    expect(screen.getByText("Janela de algumas horas")).toBeTruthy();
    expect(screen.getByText("Semana")).toBeTruthy();
    expect(screen.queryByText(/token/i)).toBeNull();
  });

  it("some para o admin e não chama o servidor", () => {
    guiada.lista = null;
    const { container } = render(<MedidorDeCota terminou={false} />);
    expect(container.innerHTML).toBe("");
    expect(rede.fetch).not.toHaveBeenCalled();
  });

  it("some com a cota desligada, livre, com erro de rede ou resposta ruim", async () => {
    for (const corpo of [{ ...base, ativa: false }, { ...base, livre: true }]) {
      responde(corpo);
      const { container, unmount } = render(<MedidorDeCota terminou={false} />);
      await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
      expect(container.innerHTML).toBe("");
      unmount();
      rede.fetch.mockReset();
    }
    rede.fetch.mockRejectedValue(new Error("rede"));
    const r = render(<MedidorDeCota terminou={false} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(r.container.innerHTML).toBe("");
    r.unmount();
    responde({}, false);
    const q = render(<MedidorDeCota terminou={false} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(q.container.innerHTML).toBe("");
  });

  it("80%: abre o painel uma vez; 100%: mostra o limite e o motivo", async () => {
    responde({ ...base, janela_pct: 85, aviso: true });
    render(<MedidorDeCota terminou={false} />);
    expect(await screen.findByRole("dialog", { name: "Seu uso do Edu" })).toBeTruthy();
    cleanup();
    responde({ ...base, janela_pct: 100, bloqueado: true, motivo: "janela", mensagem: "Você chegou ao limite." });
    render(<MedidorDeCota terminou={false} />);
    const botao = await screen.findByRole("button", { name: /Seu uso do Edu/ });
    expect(botao.textContent).toBe("Limite atingido");
    fireEvent.click(botao);
    expect(screen.getByText("Você chegou ao limite.")).toBeTruthy();
  });

  it("abre o modal 'Como usar melhor' com as dicas", async () => {
    responde(base);
    render(<MedidorDeCota terminou={false} />);
    fireEvent.click(await screen.findByRole("button", { name: /Seu uso do Edu/ }));
    fireEvent.click(screen.getByText("Como usar melhor"));
    expect(screen.getByRole("dialog", { name: "Como fazer o seu uso render mais" })).toBeTruthy();
    expect(screen.getByText(/Comece uma conversa nova/)).toBeTruthy();
  });
});

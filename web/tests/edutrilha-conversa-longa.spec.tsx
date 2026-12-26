/** Aviso de conversa longa (spec 20261224-1643-custo-por-pergunta): sugere conversa nova, uma vez por conversa. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { AvisoDeConversaLonga, tokensDaConversa } from "@/features/edutrilha/cota/AvisoDeConversaLonga";

const guiada = vi.hoisted(() => ({ lista: { seletorDeModelo: false } as unknown }));
const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => guiada.lista }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (k: string) => k, i18n: { language: "pt" } }) }));

const TEXTO = "Esta conversa já está longa. Para respostas mais rápidas e econômicas, comece uma conversa nova.";
const cota = { ativa: true, livre: false, bloqueado: false, conversa_longa_tokens: 1000 };
const responde = (corpo: unknown) => rede.fetch.mockResolvedValue({ ok: true, json: async () => corpo });
const msgs = (caracteres: number) => [{ content: "a".repeat(caracteres / 2) }, { content: "b".repeat(caracteres / 2) }];

beforeEach(() => {
  guiada.lista = { seletorDeModelo: false };
  rede.fetch.mockReset();
  window.localStorage.clear();
});
afterEach(cleanup);

describe("AvisoDeConversaLonga", () => {
  it("estima tokens por caracteres ÷ 4 e ignora mensagem sem texto", () => {
    expect(tokensDaConversa([{ content: "abcd" }, { content: null }, {}])).toBe(1);
  });

  it("abaixo do limite não aparece; acima aparece", async () => {
    responde(cota);
    const { rerender } = render(<AvisoDeConversaLonga mensagens={msgs(3_996)} sessionId="s1" terminou={false} onNova={() => {}} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(screen.queryByText(TEXTO)).toBeNull();
    rerender(<AvisoDeConversaLonga mensagens={msgs(4_000)} sessionId="s1" terminou={false} onNova={() => {}} />);
    expect(await screen.findByText(TEXTO)).toBeTruthy();
  });

  it("sem o campo no servidor usa 20 mil tokens", async () => {
    responde({ ativa: true, livre: false, bloqueado: false });
    const { rerender } = render(<AvisoDeConversaLonga mensagens={msgs(79_998)} sessionId="s1" terminou={false} onNova={() => {}} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(screen.queryByText(TEXTO)).toBeNull();
    rerender(<AvisoDeConversaLonga mensagens={msgs(80_000)} sessionId="s1" terminou={false} onNova={() => {}} />);
    expect(await screen.findByText(TEXTO)).toBeTruthy();
  });

  it("'Continuar aqui' some e não volta na mesma conversa; em outra aparece de novo", async () => {
    responde(cota);
    const { unmount } = render(<AvisoDeConversaLonga mensagens={msgs(8_000)} sessionId="s1" terminou={false} onNova={() => {}} />);
    fireEvent.click(await screen.findByText("Continuar aqui"));
    expect(screen.queryByText(TEXTO)).toBeNull();
    unmount();
    const segunda = render(<AvisoDeConversaLonga mensagens={msgs(8_000)} sessionId="s1" terminou={false} onNova={() => {}} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalledTimes(2));
    expect(screen.queryByText(TEXTO)).toBeNull();
    segunda.unmount();
    render(<AvisoDeConversaLonga mensagens={msgs(8_000)} sessionId="s2" terminou={false} onNova={() => {}} />);
    expect(await screen.findByText(TEXTO)).toBeTruthy();
  });

  it("'Começar conversa nova' chama a ação e lembra a conversa", async () => {
    responde(cota);
    const onNova = vi.fn();
    render(<AvisoDeConversaLonga mensagens={msgs(8_000)} sessionId="s1" terminou={false} onNova={onNova} />);
    fireEvent.click(await screen.findByText("Começar conversa nova"));
    expect(onNova).toHaveBeenCalledOnce();
    expect(window.localStorage.getItem("edutrilha:conversa-longa:s1")).toBe("1");
  });

  it("administrador (sem lista guiada, cota livre) não vê", async () => {
    guiada.lista = null;
    responde({ ativa: true, livre: true, bloqueado: false });
    const { container } = render(<AvisoDeConversaLonga mensagens={msgs(80_000)} sessionId="s1" terminou={false} onNova={() => {}} />);
    await new Promise((r) => setTimeout(r, 20));
    expect(container.innerHTML).toBe("");
  });
});

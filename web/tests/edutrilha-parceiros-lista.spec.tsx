/** Listagem de parceiros em dois blocos, status e botão de ligar (spec 20261226-1738, D5–D6). */
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const api = vi.hoisted(() => ({
  listPartners: vi.fn(),
  startPartner: vi.fn(),
  stopPartner: vi.fn(),
}));
vi.mock("@/lib/partners-api", () => api);
vi.mock("@/lib/partner-groups-api", () => ({ listPartnerGroups: vi.fn(async () => []) }));

import PartnersPage from "@/app/(workspace)/partners/page";

const professor = {
  partner_id: "mat9",
  name: "Parceiro de Matemática 9º ano",
  description: "Oficina de Matemática",
  emoji: "🐱",
  running: true,
  can_manage: true,
  channels: [],
};
const traipu = {
  partner_id: "traipu",
  name: "Parceiro do Gestor · Traipu",
  description: "Rede municipal · AL · Panorama da rede",
  running: true,
  can_manage: true,
  channels: [],
};
const pilar = { ...traipu, partner_id: "pilar", name: "Parceiro do Gestor · Pilar", running: false };

beforeEach(() => {
  api.listPartners.mockReset().mockResolvedValue([professor, traipu, pilar]);
  api.startPartner.mockReset().mockResolvedValue({ ...pilar, running: true });
  api.stopPartner.mockReset().mockResolvedValue(undefined);
});
afterEach(cleanup);

describe("listagem de parceiros", () => {
  it("separa professor e gestor da rede, com nome curto e status sem 'Interrompido'", async () => {
    render(<PartnersPage />);
    const gestor = await screen.findByRole("region", { name: "Network manager partners" });
    const docente = screen.getByRole("region", { name: "Teacher partners" });
    expect(within(docente).getByText("Parceiro de Matemática 9º ano")).toBeTruthy();
    expect(within(gestor).getByText("Traipu")).toBeTruthy();
    expect(within(gestor).getByText("Pilar")).toBeTruthy();
    expect(within(gestor).getAllByText("Partner available")).toHaveLength(1);
    expect(screen.queryByText("Stopped")).toBeNull();
    expect(within(gestor).queryByText("No channels connected")).toBeNull();
  });

  it("o botão desliga sem abrir o parceiro e atualiza o status", async () => {
    render(<PartnersPage />);
    const gestor = await screen.findByRole("region", { name: "Network manager partners" });
    const card = within(gestor).getByText("Traipu").closest("a")!;
    const botao = within(card).getByRole("button", { name: "Turn off partner" });
    const clique = new MouseEvent("click", { bubbles: true, cancelable: true });
    fireEvent(botao, clique);
    expect(clique.defaultPrevented).toBe(true);
    await waitFor(() => expect(api.stopPartner).toHaveBeenCalledWith("traipu"));
    await waitFor(() => expect(within(card).getByText("Partner available")).toBeTruthy());
  });

  it("o botão liga quem está disponível", async () => {
    render(<PartnersPage />);
    const gestor = await screen.findByRole("region", { name: "Network manager partners" });
    const card = within(gestor).getByText("Pilar").closest("a")!;
    fireEvent.click(within(card).getByRole("button", { name: "Turn on partner" }));
    await waitFor(() => expect(api.startPartner).toHaveBeenCalledWith("pilar"));
    await waitFor(() => expect(within(card).getByText("Partner active")).toBeTruthy());
  });

  it("quem não gerencia o parceiro não vê o botão", async () => {
    api.listPartners.mockResolvedValue([{ ...traipu, can_manage: false }]);
    render(<PartnersPage />);
    await screen.findByText("Traipu");
    expect(screen.queryByRole("button", { name: /partner/i })).toBeNull();
  });
});

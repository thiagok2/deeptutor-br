/** Nome curto, iniciais e grupo dos parceiros (spec 20261226-1738, D1–D3). */
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import PartnerAvatar from "@/components/partners/PartnerAvatar";
import { PartnerRoster } from "@/components/sidebar/PartnerRoster";
import { grupoDoParceiro, indiceDeCor, iniciais, nomeCurto } from "@/features/edutrilha/parceiros/nome";

afterEach(cleanup);

describe("regra do nome", () => {
  it("fica com o que vem depois do último ·", () => {
    expect(nomeCurto("Parceiro do Gestor · Traipu")).toBe("Traipu");
    expect(nomeCurto("Parceiro do Gestor · São José da Tapera")).toBe("São José da Tapera");
    expect(nomeCurto("A · B · Alagoas")).toBe("Alagoas");
    expect(nomeCurto("Parceiro de Matemática 9º ano")).toBe("Parceiro de Matemática 9º ano");
    expect(nomeCurto("Parceiro · ")).toBe("Parceiro ·");
  });

  it("faz as iniciais sem as palavras de ligação", () => {
    expect(iniciais("Traipu")).toBe("Tr");
    expect(iniciais("Alagoas")).toBe("Al");
    expect(iniciais("São José da Tapera")).toBe("SJ");
    expect(iniciais("União dos Palmares")).toBe("UP");
    expect(iniciais("São Sebastião")).toBe("SS");
    expect(iniciais("")).toBe("?");
  });

  it("dá cor estável pelo nome curto e espalha as cores", () => {
    expect(indiceDeCor("Parceiro do Gestor · Traipu", 8)).toBe(indiceDeCor("Traipu", 8));
    const cidades = ["Traipu", "Pilar", "Penedo", "Murici", "Atalaia", "Craíbas", "Coruripe", "Maceió", "Arapiraca", "Rio Largo"];
    expect(new Set(cidades.map((c) => indiceDeCor(c, 8))).size).toBeGreaterThanOrEqual(5);
  });

  it("separa gestor e professor pelo nome", () => {
    expect(grupoDoParceiro({ name: "Parceiro do Gestor · Pilar" })).toBe("gestor");
    expect(grupoDoParceiro({ name: "Parceiro de Língua Portuguesa 9º ano" })).toBe("professor");
  });
});

describe("telas do upstream (guarda do sync)", () => {
  it("a bolinha mostra as iniciais do nome curto", () => {
    const { container } = render(<PartnerAvatar name="Parceiro do Gestor · Traipu" />);
    expect(container.textContent).toBe("Tr");
  });

  it("o menu lateral mostra o nome curto e guarda o completo na dica", () => {
    render(
      <PartnerRoster
        activeHref=""
        partners={[{ partner_id: "traipu", name: "Parceiro do Gestor · Traipu" } as never]}
      />,
    );
    const link = screen.getByRole("link", { name: "Parceiro do Gestor · Traipu" });
    expect(link.getAttribute("title")).toBe("Parceiro do Gestor · Traipu");
    expect(link.textContent).toContain("Traipu");
    expect(link.textContent).not.toContain("Gestor");
  });
});

describe("seletor de parceiros da conversa (PartnerLinkMenu)", () => {
  const gestor = (id: string, cidade: string) =>
    ({ partner_id: id, name: `Parceiro do Gestor · ${cidade}`, description: "Rede municipal · AL · Panorama da rede" }) as never;
  const opcoes = [
    { partner_id: "mat9", name: "Parceiro de Matemática 9º ano", emoji: "🐱", description: "Oficina" } as never,
    ...["Traipu", "Pilar", "Penedo", "Murici", "Atalaia", "Craíbas", "Coruripe", "Maceió"].map((c, i) => gestor(`g${i}`, c)),
  ];

  it("mostra nome curto, blocos e busca pelo município quando a lista é longa", async () => {
    const { PartnerLinkMenu } = await import("@/components/chat/home/AnswerModeMenu");
    const onSelect = vi.fn();
    render(<PartnerLinkMenu placement="up" partners={{ options: opcoes, selected: null, onSelect }} />);
    fireEvent.click(screen.getByRole("button", { name: /Partners/ }));
    expect(screen.getByText("Network manager partners")).toBeTruthy();
    expect(screen.getByRole("option", { name: /Traipu/ }).textContent).not.toContain("Parceiro do Gestor");
    fireEvent.change(screen.getByPlaceholderText("Search partners"), { target: { value: "penedo" } });
    expect(screen.getAllByRole("option")).toHaveLength(1);
    fireEvent.click(screen.getByRole("option", { name: /Penedo/ }));
    expect(onSelect).toHaveBeenCalledWith("g2");
  });
});

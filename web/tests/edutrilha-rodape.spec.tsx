// specs/20261223-0815-rodape-e-sobre: Observatório no rodapé e EduTrilha já logado.
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const api = vi.hoisted(() => ({ apiFetch: vi.fn(), apiUrl: (p: string) => p }));
vi.mock("@/lib/api", () => api);

import { Footer } from "@/components/branding/Footer";
import { EDUTRILHA_URL } from "@/features/edutrilha/LinkDoEduTrilha";

afterEach(() => vi.restoreAllMocks());

function abaFalsa() {
  const aba = { opener: {} as unknown, location: { href: "about:blank" } };
  vi.spyOn(window, "open").mockReturnValue(aba as unknown as Window);
  return aba;
}

describe("rodapé do Tutor", () => {
  it("tem o link do Observatório", () => {
    render(<Footer brand />);
    const link = screen.getByRole("link", { name: /Observatório/ });
    expect(link.getAttribute("href")).toBe("https://edutrilha.com.br/observatorio");
    expect(link.getAttribute("target")).toBe("_blank");
  });

  it("abre o EduTrilha já logado com o endereço que o servidor devolve", async () => {
    api.apiFetch.mockResolvedValue({ ok: true, json: async () => ({ url: "https://edutrilha.test/entrar-pelo-tutor#bilhete=x" }) });
    const aba = abaFalsa();
    render(<Footer brand />);
    fireEvent.click(screen.getByRole("link", { name: /EduTrilha ↗/ }));
    expect(window.open).toHaveBeenCalledWith("about:blank", "_blank");
    expect(aba.opener).toBeNull();
    await waitFor(() => expect(aba.location.href).toBe("https://edutrilha.test/entrar-pelo-tutor#bilhete=x"));
    expect(api.apiFetch).toHaveBeenCalledWith("/api/edutrilha/entrada", { method: "POST" });
  });

  it("sem sessão ou com erro, abre o EduTrilha de sempre", async () => {
    api.apiFetch.mockResolvedValue({ ok: false, json: async () => ({}) });
    const aba = abaFalsa();
    render(<Footer brand />);
    fireEvent.click(screen.getByRole("link", { name: /EduTrilha ↗/ }));
    await waitFor(() => expect(aba.location.href).toBe(EDUTRILHA_URL));
  });
});

describe("página Sobre", () => {
  it("apresenta as três soluções com as telas, sem nome interno", async () => {
    const { existsSync, readFileSync } = await import("node:fs");
    const { join } = await import("node:path");
    const { default: AboutPage } = await import("@/app/(utility)/about/page");
    const { container } = render(<AboutPage />);
    for (const titulo of ["EduTrilha", "Observatório da Educação", "EduTrilha Tutor", "Como as três se ligam"]) {
      expect(screen.getByRole("heading", { name: titulo })).toBeInTheDocument();
    }
    for (const nome of ["edutrilha", "observatorio", "tutor"]) {
      expect(existsSync(join(process.cwd(), "public/sobre", `${nome}.webp`)), nome).toBe(true);
    }
    expect(screen.getByRole("link", { name: /Abrir o Observatório/ })).toHaveAttribute(
      "href",
      "https://edutrilha.com.br/observatorio",
    );
    expect(screen.getByRole("link", { name: /Abrir o EduTrilha/ })).toHaveAttribute("href", EDUTRILHA_URL);
    // As duas funções em destaque (só texto, sem tela).
    for (const titulo of ["Em destaque", "EduTrilha Diagnóstico", "Tutor gestor"]) {
      expect(screen.getByRole("heading", { name: titulo })).toBeInTheDocument();
    }
    expect(container.textContent).toMatch(/cartão-resposta é lido por foto/);
    expect(container.textContent).toMatch(/Maceió, Murici, Palmeira dos Índios ou Alagoas/);
    expect(container.textContent).not.toMatch(/sis2tea/i);
    expect(readFileSync(join(process.cwd(), "app/(utility)/about/page.tsx"), "utf8")).not.toMatch(/sis2tea/i);
  });
});

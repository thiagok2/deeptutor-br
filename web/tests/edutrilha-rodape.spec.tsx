// specs/20261223-0815-rodape-e-sobre: Observatório no rodapé e EduTrilha já logado.
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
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
    const { default: SobrePage } = await import("@/app/(publico)/sobre/page");
    const { container } = render(<SobrePage />);
    for (const titulo of ["EduTrilha", "Observatório da Educação", "EduTrilha Tutor", "Como as três se ligam"]) {
      expect(screen.getByRole("heading", { name: titulo })).toBeInTheDocument();
    }
    const telas = [
      ...["escola", "rede", "professor", "turmas", "frequencia"].map((n) => `gestao-${n}`),
      ...["escola", "painel", "descritores", "rede", "itens"].map((n) => `diagnostico-${n}`),
      ...["professor", "folha-aluno", "folha-professor", "gestor"].map((n) => `tutor-${n}`),
      ...["inicio", "maceio", "rede", "demografia", "financiamento"].map((n) => `observatorio-${n}`),
    ];
    for (const nome of telas) {
      expect(existsSync(join(process.cwd(), "public/sobre", `${nome}.webp`)), nome).toBe(true);
    }
    expect(screen.getByRole("link", { name: /Abrir o Observatório/ })).toHaveAttribute(
      "href",
      "https://edutrilha.com.br/observatorio",
    );
    expect(screen.getByRole("link", { name: /Abrir o EduTrilha/ })).toHaveAttribute("href", EDUTRILHA_URL);
    // Cada sistema numa caixa, com as suas funções lado a lado.
    const caixa = (id: string) => container.querySelector(`section#${id}`) as HTMLElement;
    expect(within(caixa("edutrilha")).getByRole("heading", { name: "Gestão escolar" })).toBeInTheDocument();
    expect(within(caixa("edutrilha")).getByRole("heading", { name: "EduTrilha Diagnóstico" })).toBeInTheDocument();
    expect(within(caixa("tutor")).getByRole("heading", { name: "Tutor professor" })).toBeInTheDocument();
    expect(within(caixa("tutor")).getByRole("heading", { name: "Tutor gestor" })).toBeInTheDocument();
    expect(within(caixa("observatorio")).getByRole("heading", { name: "Observatório da Educação" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Sobre o EduTrilha" })).toBeInTheDocument();
    // A galeria do Observatório: a miniatura troca a tela grande.
    const galeria = within(caixa("observatorio"));
    expect(galeria.getAllByRole("button", { name: /^Ver a tela:/ })).toHaveLength(5);
    expect(galeria.getByRole("button", { name: "Ver a tela: Início: o Brasil em números" })).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(galeria.getByRole("button", { name: "Ver a tela: Financiamento" }));
    expect(galeria.getByRole("button", { name: "Ver a tela: Financiamento" })).toHaveAttribute("aria-pressed", "true");
    expect(galeria.getByRole("img", { name: /Financiamento da educação em Maceió/ })).toBeInTheDocument();
    expect(container.textContent).not.toMatch(/Plano de ganho/);
    // Cada função tem o seu carrossel; o Tutor gestor, com uma tela só, não tem miniaturas.
    expect(within(caixa("edutrilha")).getAllByRole("list", { name: /^Telas: / })).toHaveLength(2);
    expect(within(caixa("tutor")).getAllByRole("list", { name: /^Telas: / })).toHaveLength(1);
    const professor = within(container.querySelector("article#tutor-professor") as HTMLElement);
    fireEvent.click(professor.getByRole("button", { name: "Telas: Tutor professor: próxima tela" }));
    expect(professor.getByRole("img", { name: /Folha do aluno gerada pelo EduTrilha Tutor/ })).toBeInTheDocument();
    // A IA do Tutor e os números do Observatório.
    expect(screen.getByRole("heading", { name: "Como a inteligência artificial do Tutor funciona" })).toBeInTheDocument();
    for (const termo of [/RAG/, /Engenharia de contexto/, /Modelos de linguagem \(LLM\)/, /segundo plano/]) {
      expect(container.textContent).toMatch(termo);
    }
    expect(container.textContent).toMatch(/cerca de 20 fontes públicas/);
    expect(container.textContent).toMatch(/cartão-resposta é lido por foto/);
    expect(container.textContent).toMatch(/Maceió, Murici, Palmeira dos Índios ou Alagoas/);
    expect(container.textContent).not.toMatch(/sis2tea/i);
    expect(readFileSync(join(process.cwd(), "app/(publico)/sobre/page.tsx"), "utf8")).not.toMatch(/sis2tea/i);
  });

  it("é pública, indexável e /about leva até ela", async () => {
    const { readFileSync } = await import("node:fs");
    const { join } = await import("node:path");
    const { isAuthExempt } = await import("@/lib/proxy-policy");
    expect(isAuthExempt("/sobre")).toBe(true);
    expect(isAuthExempt("/sitemap.xml")).toBe(true);
    expect(isAuthExempt("/robots.txt")).toBe(true);
    expect(isAuthExempt("/sobre/outra")).toBe(false);
    expect(isAuthExempt("/chat")).toBe(false);
    const { metadata } = await import("@/app/(publico)/sobre/page");
    expect(metadata.alternates?.canonical).toBe("/sobre");
    expect(metadata.robots).toMatchObject({ index: true, follow: true });
    const { default: robots } = await import("@/app/robots");
    expect(robots().rules).toEqual([{ userAgent: "*", allow: ["/sobre"], disallow: ["/"] }]);
    const { default: sitemap } = await import("@/app/sitemap");
    expect(sitemap().map((e) => e.url)).toEqual(["https://tutor.edutrilha.com.br/sobre"]);
    expect(readFileSync(join(process.cwd(), "next.config.js"), "utf8")).toMatch(
      /source: "\/about", destination: "\/sobre", permanent: true/,
    );
    render(<Footer />);
    expect(screen.getByRole("link", { name: "Sobre" })).toHaveAttribute("href", "/sobre");
  });
});

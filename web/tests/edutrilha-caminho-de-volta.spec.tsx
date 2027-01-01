/** "⌂ Início › página" no alto de toda tela (pedido de 29/12, conferência da spec 20261229-0144). */
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CaminhoDeVolta, nomeDaPagina } from "@/features/edutrilha/identidade/CaminhoDeVolta";

const h = vi.hoisted(() => ({ caminho: "/learning/books", inicio: "/painel-do-professor" as string | null }));
vi.mock("next/navigation", () => ({ usePathname: () => h.caminho }));
vi.mock("@/features/edutrilha/painel/inicio", () => ({ TELA_DO_INICIO: "/inicio", useInicioDecidido: () => h.inicio }));

beforeEach(() => {
  h.caminho = "/learning/books";
  h.inicio = "/painel-do-professor";
});
afterEach(cleanup);

describe("caminho de volta ao início", () => {
  it("leva ao início do perfil da tela e diz onde a pessoa está", () => {
    render(<CaminhoDeVolta />);
    expect(screen.getByRole("link", { name: "Início" }).getAttribute("href")).toBe("/painel-do-professor");
    expect(screen.getByText("Livros").getAttribute("aria-current")).toBe("page");
  });

  it("o admin como gestor da rede volta ao painel do gestor", () => {
    h.caminho = "/co-writer/abc";
    h.inicio = "/painel-do-gestor";
    render(<CaminhoDeVolta />);
    expect(screen.getByRole("link", { name: "Início" }).getAttribute("href")).toBe("/painel-do-gestor");
    expect(screen.getByText("Escrita com IA")).toBeTruthy();
  });

  it("na própria página inicial, e enquanto o início não chega, não aparece", () => {
    h.caminho = "/painel-do-professor";
    const { container } = render(<CaminhoDeVolta />);
    expect(container.textContent).toBe("");
    cleanup();
    h.caminho = "/chat";
    h.inicio = null;
    const outro = render(<CaminhoDeVolta />);
    expect(outro.container.textContent).toBe("");
  });

  it("página sem nome conhecido: só o Início", () => {
    h.caminho = "/settings";
    render(<CaminhoDeVolta />);
    expect(screen.getByRole("link", { name: "Início" })).toBeTruthy();
    expect(screen.queryByRole("navigation")?.textContent).toBe("Início");
  });

  it("nomes: o mais específico primeiro", () => {
    expect(nomeDaPagina("/painel")).toBe("Painel");
    expect(nomeDaPagina("/painel-do-gestor")).toBe("Painel do gestor");
    expect(nomeDaPagina("/learning/reading/x")).toBe("Leitura imersiva");
    expect(nomeDaPagina("/learning")).toBe("Aprendizagem");
    expect(nomeDaPagina("/painelx")).toBeNull();
  });
});

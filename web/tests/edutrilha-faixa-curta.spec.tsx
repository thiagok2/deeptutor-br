/**
 * Spec 20261231-1253, tarefas 5 e 6 (D4): a faixa "como gestor" curta no celular, a marca de desenvolvimento fora do
 * topo do celular e o fundo sem ondas e sem faixa de cor abaixo de 768 px.
 */
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

const auth = vi.hoisted(() => ({ status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: vi.fn(), apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: auth.status }));

import { BrandBackdrop } from "@/features/edutrilha/brand/BrandBackdrop";
import { MarcaDeDesenvolvimento } from "@/features/edutrilha/MarcaDeDesenvolvimento";
import { FaixaVerComo, nomeCurtoDaRede } from "@/features/edutrilha/VerComo";

const ler = (caminho: string) => readFileSync(join(__dirname, "..", caminho), "utf8");
const maceio = { codigo: "2704302", nome: "Rede Municipal de Maceió", uf: "AL" };

afterEach(cleanup);

describe("nomeCurtoDaRede", () => {
  it("tira o prefixo da rede", () => {
    expect(nomeCurtoDaRede("Rede Municipal de Maceió")).toBe("Maceió");
    expect(nomeCurtoDaRede("Rede Estadual de Alagoas")).toBe("Alagoas");
    expect(nomeCurtoDaRede("rede municipal do Recife")).toBe("Recife");
    expect(nomeCurtoDaRede("Rede Estadual de Ensino da Paraíba")).toBe("Paraíba");
  });
  it("sem o prefixo, o nome fica como veio", () => {
    expect(nomeCurtoDaRede("Maceió")).toBe("Maceió");
    expect(nomeCurtoDaRede("  Secretaria de Educação  ")).toBe("Secretaria de Educação");
  });
});

describe("faixa curta no celular", () => {
  it("como gestor: nome curto no celular, longo acima de 640 px, ações com nome acessível e dica", async () => {
    auth.status.mockResolvedValue({
      is_admin: true,
      ver_como: { conta_id: null, nome: "Rede Municipal de Maceió", perfil: "GESTOR_REDE", rede: maceio },
    });
    render(<FaixaVerComo />);
    const longo = await screen.findByText("Rede Municipal de Maceió");
    expect(longo.className).toContain("max-sm:hidden");
    expect(screen.getByText("Maceió").className).toContain("sm:hidden");
    expect(screen.getByText("Como gestor da rede ·").className).toContain("max-sm:hidden");
    const trocar = screen.getByRole("link", { name: "Trocar a rede" });
    const voltar = screen.getByRole("button", { name: "Voltar à minha tela" });
    for (const acao of [trocar, voltar]) {
      expect(acao.getAttribute("title")).toBeNull(); // dica pelo Tooltip do upstream, não por title nativo
      expect(acao.querySelector("svg")?.getAttribute("aria-hidden")).toBe("true");
      expect(acao.querySelector("span")?.className).toContain("max-sm:sr-only");
    }
    expect(screen.getByRole("status").className).toContain("max-sm:flex-nowrap");
  });

  it("vendo como pessoa: texto longo continua, e no celular cabe numa linha", async () => {
    auth.status.mockResolvedValue({
      is_admin: true,
      ver_como: { conta_id: "c1", nome: "Helena Marques", perfil: "DOCENTE" },
    });
    render(<FaixaVerComo />);
    const faixa = await screen.findByRole("status");
    expect(faixa).toHaveTextContent("Vendo como Helena Marques · Docente");
    expect(screen.getByText("Vendo como").className).toContain("max-sm:hidden");
    expect(screen.getByRole("button", { name: "Sortear outro" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Voltar à minha tela" }).getAttribute("title")).toBeNull();
  });
});

describe("fundo e marca no celular", () => {
  it("a marca de desenvolvimento some do topo abaixo de 640 px", () => {
    const { container } = render(<MarcaDeDesenvolvimento />);
    expect((container.firstChild as HTMLElement).className).toContain("max-sm:hidden");
  });

  it("ondas e faixa de cor do alto têm classe própria e somem abaixo de 768 px", () => {
    const { container } = render(<BrandBackdrop />);
    expect(container.querySelector(".et-fundo-ondas")).toBeTruthy();
    expect(container.querySelector(".et-fundo-faixa")).toBeTruthy();
    const css = ler("features/edutrilha/theme.css");
    expect(css).toMatch(/@media \(max-width: 767px\) \{\s*\.et-fundo-ondas,\s*\.et-fundo-faixa \{\s*display: none;/);
  });

  it("rodapé: ganchos et-rodape* presos no Footer e o corte por container no theme.css", () => {
    const rodape = ler("components/branding/Footer.tsx");
    for (const gancho of ["et-rodape w-full", "et-rodape-lema", "et-rodape-copyright"]) expect(rodape).toContain(gancho);
    expect(ler("features/edutrilha/MarcaDeDesenvolvimento.tsx")).toContain('className="et-rodape-build"');
    const css = ler("features/edutrilha/theme.css");
    expect(css).toContain("@container (max-width: 740px)");
    expect(css).toContain(".et-rodape .et-rodape-copyright");
  });
});

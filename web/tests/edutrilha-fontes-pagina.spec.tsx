// specs/20261224-0154-fontes-rastreaveis: a página de uma fonte do parceiro do gestor (R2, R4, D3, D4).
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { PaginaDaFonteView } from "@/features/edutrilha/fontes/PaginaDaFonteView";
import { dataLegivel, nomeDaPagina, type PaginaDaFonte } from "@/features/edutrilha/fontes/fontes";
import { generateMetadata, generateStaticParams } from "@/app/fontes/[arquivo]/page";

const base: PaginaDaFonte = {
  arquivo: "exemplo.md",
  titulo: "Maceió: um exemplo",
  titulo_original: "# exemplo",
  apresentacao: "Para que serve esta página.",
  origem: "Dados do Inep.",
  corpo: "## Seção\n\nVer o [Ideb](https://www.gov.br/inep/ideb).",
  observatorio: "https://edutrilha.com.br/observatorio/municipio/2704302",
  atualizado_em: "2026-12-20",
  situacao: "ok",
};

describe("página da fonte", () => {
  it("mostra título, arquivo, data, origem, corpo e o link do Observatório em outra aba", () => {
    render(<PaginaDaFonteView pagina={base} />);
    expect(screen.getByRole("heading", { level: 1, name: "Maceió: um exemplo" })).toBeTruthy();
    expect(screen.getByText("exemplo.md")).toBeTruthy();
    expect(screen.getByText(/atualizado em 20\/12\/2026/)).toBeTruthy();
    expect(screen.getByRole("region", { name: "De onde vêm estes dados" }).textContent).toContain("Dados do Inep.");
    expect(screen.getByRole("link", { name: "Ideb" }).getAttribute("href")).toBe("https://www.gov.br/inep/ideb");
    const obs = screen.getByRole("link", { name: /ver no Observatório/ });
    expect(obs.getAttribute("target")).toBe("_blank");
    expect(screen.queryByRole("note")).toBeNull();
  });

  it("avisa quando a anotação ficou velha e some com o que não tem", () => {
    render(<PaginaDaFonteView pagina={{ ...base, situacao: "anotação velha", origem: "", observatorio: null }} />);
    expect(screen.getByRole("note").textContent).toMatch(/mudou depois da última revisão/);
    expect(screen.queryByRole("region", { name: "De onde vêm estes dados" })).toBeNull();
    expect(screen.queryByRole("link", { name: /ver no Observatório/ })).toBeNull();
  });
});

describe("rota /fontes/[arquivo]", () => {
  it("gera uma página por arquivo do índice, sem o .md", () => {
    const params = generateStaticParams();
    expect(params.length).toBeGreaterThan(30);
    expect(params).toContainEqual({ arquivo: "2704302-maceio-ficha" });
    expect(params.every((p) => !p.arquivo.endsWith(".md"))).toBe(true);
  });

  it("não deixa indexar e usa o título da fonte", async () => {
    const meta = await generateMetadata({ params: Promise.resolve({ arquivo: "2704302-maceio-ficha" }) });
    expect(meta.robots).toEqual({ index: false, follow: false });
    expect(meta.title).toBe("Maceió: ficha da rede municipal · Fontes · EduTrilha Tutor");
  });

  it("nome fora do índice ou com caminho não é lido", async () => {
    for (const arquivo of ["nao-existe", "../segredo", "a/b"]) {
      const meta = await generateMetadata({ params: Promise.resolve({ arquivo }) });
      expect(meta.title).toBe("Fonte · EduTrilha Tutor");
    }
  });

  it("helpers: nome da página e data legível", () => {
    expect(nomeDaPagina("x-y.md")).toBe("x-y");
    expect(dataLegivel("2026-12-24")).toBe("24/12/2026");
    expect(dataLegivel(null)).toBe("");
  });
});

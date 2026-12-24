// specs/20261224-0154-fontes-rastreaveis: a página de uma fonte do parceiro do gestor (R2, R4, D3, D4).
import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { PaginaDaFonteView } from "@/features/edutrilha/fontes/PaginaDaFonteView";
import { dataLegivel, idDoTitulo, indiceDaPagina, nomeDaPagina, type PaginaDaFonte } from "@/features/edutrilha/fontes/fontes";
import { markdownHeadingId } from "@/components/common/markdown-renderer-core";
import { readFileSync } from "node:fs";
import path from "node:path";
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

describe("índice da página", () => {
  it("seções com subseções, sem o prefixo do lugar e sem o link do título", () => {
    const corpo = "## Maceió: resumo\n\ntexto\n\n## Maceió: escolas\n\n### [Escola Alfa](https://x/escola/1) (Maceió, Inep 1)\n```\n## não é título\n```";
    expect(indiceDaPagina(corpo)).toEqual([
      { titulo: "resumo", id: idDoTitulo("Maceió: resumo"), filhos: [] },
      {
        titulo: "escolas",
        id: idDoTitulo("Maceió: escolas"),
        filhos: [{ titulo: "Escola Alfa (Maceió, Inep 1)", id: idDoTitulo("Escola Alfa (Maceió, Inep 1)") }],
      },
    ]);
  });

  it("o id é o mesmo que o MarkdownRenderer põe no título", () => {
    for (const t of ["Maceió: o que não se sabe", "Escola Municipal Padre Brandao Lima (Maceió, Inep 27227090)", "1. Ideb — 2025"]) {
      expect(idDoTitulo(t)).toBe(markdownHeadingId(t));
    }
  });

  it("na ficha de Maceió, as escolas ficam dentro da sua seção e a busca acha pelo nome", async () => {
    const ficha = JSON.parse(
      readFileSync(path.join(process.cwd(), "features/edutrilha/fontes/geradas/2704302-maceio-ficha.json"), "utf-8"),
    ) as PaginaDaFonte;
    const indice = indiceDaPagina(ficha.corpo);
    expect(indice.length).toBe(19);
    expect(indice.find((i) => i.titulo === "cada escola da rede")?.filhos.length).toBe(158);

    render(<PaginaDaFonteView pagina={ficha} />);
    const nav = screen.getByRole("navigation", { name: "Índice" });
    fireEvent.change(screen.getByRole("searchbox", { name: "Procurar no índice" }), { target: { value: "brandao" } });
    const link = within(nav).getByRole("link", { name: /Padre Brandao Lima/ });
    const alvo = link.getAttribute("href")!.slice(1);
    // O título na página tem esse id e o nome da escola é o link do Observatório (sem a linha repetida embaixo).
    await waitFor(() => expect(document.getElementById(alvo)).not.toBeNull());
    const titulo = document.getElementById(alvo)!;
    expect(within(titulo).getByRole("link").getAttribute("href")).toBe("https://edutrilha.com.br/observatorio/escola/27227090");
    expect(screen.queryByText("página da escola")).toBeNull();
    expect(screen.getByRole("link", { name: "Voltar ao índice" }).getAttribute("href")).toBe("#indice");
  });
});

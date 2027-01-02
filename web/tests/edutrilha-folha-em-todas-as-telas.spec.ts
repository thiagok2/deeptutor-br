/**
 * Pedido de 02/01/2027: toda tela é o mesmo painel branco sobre o fundo. As regras ficam no CSS do fork, presas a ganchos
 * do upstream (`FeaturePage`); se um sync apagar um gancho, um destes testes falha.
 */
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

import { FOLHA_DA_PAGINA } from "@/features/edutrilha/brand/tela";

const ler = (caminho: string) => readFileSync(join(__dirname, "..", caminho), "utf8");
const tema = ler("features/edutrilha/theme.css");

describe("a folha em todas as telas", () => {
  it("as páginas do fork e as do upstream dividem o mesmo fundo quase opaco", () => {
    expect(tema).toMatch(
      /\.et-folha,\s*main \[data-feature-page\] > \.dt-page-container \{[^}]*background: color-mix\(in srgb, var\(--card\) 80%, transparent\);/,
    );
  });

  it("a folha não usa opacidade do Tailwind sobre variável, que não gera regra nenhuma", () => {
    expect(FOLHA_DA_PAGINA).toContain("et-folha");
    expect(FOLHA_DA_PAGINA).not.toMatch(/(bg|border)-\[var\([^)]*\)\]\//);
  });

  it("os ganchos do upstream continuam existindo", () => {
    const pagina = ler("components/layout/FeaturePage.tsx");
    for (const gancho of ["data-feature-page", "dt-page-container", "data-page-header", "dt-page-icon"])
      expect(pagina).toContain(gancho);
    expect(ler("components/layout/LocationCrumbs.tsx")).toContain("is-feature");
  });

  it("o título aparece dentro da folha, na escala do padrão, sem repetir na barra", () => {
    expect(tema).toMatch(
      /main:has\(\.dt-page-bar\[data-exact\]\) \[data-feature-page\] \[data-page-header\]\[data-level="1"\] > :first-child \{\s*position: static;[^}]*clip-path: none;/,
    );
    // o recorte continua no upstream; o fork só o desfaz com escopo
    expect(ler("features/ui-layout/modern/modern.css")).toContain(
      'main:has(.dt-page-bar[data-exact]) [data-page-header][data-level="1"] > :first-child',
    );
    for (const px of [22, 26, 30]) expect(tema).toMatch(new RegExp(`level="1"\\] h1 \\{\\s*font-size: ${px}px;`));
    expect(tema).toContain(".dt-page-bar[data-exact] > :has(> .dt-crumb.is-feature)");
  });

  it("turma, aluno, quiz e banco de questões usam a folha do padrão", () => {
    for (const arquivo of ["features/edutrilha/contexto/TurmaPage.tsx", "features/edutrilha/pratica/acompanhamento/visual.tsx"]) {
      expect(ler(arquivo)).toContain("${FOLHA_DA_PAGINA} et-folha-clara");
      expect(ler(arquivo)).not.toContain("bg-[#f2f4f8]");
    }
  });
});

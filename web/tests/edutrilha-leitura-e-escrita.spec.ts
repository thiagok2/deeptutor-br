/**
 * Spec 20261231-2254 (D9): guardas da Leitura imersiva e da Escrita com IA no padrão de tela do fork. As regras ficam
 * no CSS do fork presas a ganchos do upstream; se um sync apagar uma regra, um destes testes falha.
 */
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

const ler = (caminho: string) => readFileSync(join(__dirname, "..", caminho), "utf8");
const tema = ler("features/edutrilha/theme.css");
const secao = tema.slice(tema.indexOf("Leitura imersiva e Escrita com IA no padrão (spec 20261231-2254)"));

describe("D2: fundo fora do leitor e do editor", () => {
  it("a seção da spec existe no CSS do fork", () => {
    expect(tema).toContain("Leitura imersiva e Escrita com IA no padrão (spec 20261231-2254)");
  });

  it("esconde as ondas e a assinatura no leitor e no editor", () => {
    expect(secao).toMatch(
      /main:has\(\[data-reading-workspace\]\) > :is\(\.et-fundo-ondas, \.et-fundo-assinatura\),\s*main:has\(\.dt-note-workspace\) > :is\(\.et-fundo-ondas, \.et-fundo-assinatura\) \{\s*display: none;/,
    );
  });

  it("deixa as ondas suaves nas listas", () => {
    expect(secao).toMatch(/main:has\(\.reading-v2:not\(\[data-reading-workspace\]\)\) > \.et-fundo-ondas/);
    expect(secao).toMatch(/\.dt-notes-toolbar, \.dt-notes-empty, \.dt-notes-skeleton\)\) > \.et-fundo-ondas \{\s*opacity: 0\.3;/);
  });

  it("os ganchos do upstream continuam existindo", () => {
    expect(ler("components/reading/workspace/ReadingWorkspace.tsx")).toContain("data-reading-workspace");
    expect(ler("features/notes/components/NoteWorkspace.tsx")).toContain('className="dt-note-workspace"');
    expect(ler("components/reading/library/LibraryShell.tsx")).toContain('className="reading-v2"');
    const lista = ler("app/(workspace)/co-writer/page.tsx");
    expect(lista).toContain("dt-notes-toolbar");
    expect(lista).toContain("dt-notes-empty");
  });
});

describe("D8: Escrita com IA no nome e em Aprendizagem", () => {
  it("o overlay pt-BR chama o Co-Writer de Escrita com IA", () => {
    const overlay = JSON.parse(ler("overlays/pt-BR.json")) as Record<string, string>;
    expect(overlay["Co-Writer"]).toBe("Escrita com IA");
    expect(overlay["Learning notebook"]).toBe("Escrita com IA");
    expect(overlay["Pages for what you are learning — write, link, and study them with Dito."]).toBe(
      "Páginas para escrever e estudar com o Edu.",
    );
  });

  it("o /co-writer pertence a Aprendizagem", async () => {
    const { categoryForPath } = await import("@/lib/navigation");
    expect(categoryForPath("/co-writer")).toBe("learning");
    expect(categoryForPath("/co-writer/abc")).toBe("learning");
  });

  it("o menu lista a Escrita com IA em Aprendizagem, e não em Início", async () => {
    const { pageSections, locatePage } = await import("@/components/sidebar/page-sections");
    const secoes = pageSections({ t: (k: string) => k, zh: false, allowedSurfaces: null, isAvailable: () => true });
    const hrefs = (id: string) => secoes.find((s) => s.id === id)!.pages.map((p) => p.href);
    expect(hrefs("learning")).toContain("/co-writer");
    expect(hrefs("home")).not.toContain("/co-writer");
    expect(locatePage("/co-writer", secoes)?.section.id).toBe("learning");
  });
});

describe("D3: cabeçalho com título nas listas", () => {
  it("desfaz o recorte do título do upstream só na leitura", () => {
    expect(secao).toMatch(
      /main:has\(\.dt-page-bar\[data-exact\]\) \.reading-v2 \[data-page-header\]\[data-level="1"\] > :first-child \{\s*position: static;[\s\S]*?clip-path: none;/,
    );
    // o recorte continua no upstream; o fork só o desfaz com escopo
    expect(ler("features/ui-layout/modern/modern.css")).toContain(
      'main:has(.dt-page-bar[data-exact]) [data-page-header][data-level="1"] > :first-child',
    );
  });

  it("o título segue a escala do padrão nas duas listas", () => {
    expect(secao).toContain("[data-page-header][data-level=\"1\"] h1 {\n  font-size: 22px;");
    expect(secao).toMatch(/min-width: 1024px\)[\s\S]*?font-size: 30px;/);
  });

  it("o nome repetido sai da barra do topo nas listas da leitura", () => {
    expect(secao).toContain("main:has([data-feature-page].reading-v2) .dt-page-bar > :has(> .dt-crumb.is-feature)");
    expect(ler("components/layout/LocationCrumbs.tsx")).toContain('className="dt-crumb is-feature"');
  });

  it("a serifa sai dos avisos, mas não da leitura escolhida pela pessoa", () => {
    expect(secao).toContain(".reading-v2 .font-serif:not([data-reader-unit] *)");
  });
});

describe("D4: escada de letra mínima", () => {
  it("contagens e datas sobem para 12 px", () => {
    expect(secao).toMatch(/:is\(\.text-\\\[10px\\\], \.text-\\\[10\\\.5px\\\], \.text-\\\[11px\\\]\),[\s\S]*?\{\s*font-size: 12px;/);
  });

  it("texto de ação sobe para 13 px no computador e 14 px no celular", () => {
    expect(secao).toMatch(/:is\(\.text-\\\[11\\\.5px\\\], \.text-\\\[12px\\\], \.text-\\\[12\\\.5px\\\], \.text-xs\),[\s\S]*?font-size: 13px;/);
    expect(secao).toMatch(/@media \(max-width: 640px\) \{[\s\S]*?\.text-xs\)[\s\S]*?font-size: 14px;/);
  });

  it("as classes da escrita que recebem o mapa continuam no upstream", () => {
    const folhas = ["note-workspace.css", "note-library.css", "note-companion.css"]
      .map((f) => ler(`features/notes/components/${f}`))
      .join("\n");
    for (const classe of [".dt-note-status", ".dt-note-outline-head", ".dt-notes-card footer", ".dt-note-companion-head p"])
      expect(folhas).toContain(classe);
  });
});

describe("D5: cartões do padrão", () => {
  it("as coleções viram cartões e a pasta sem cor fica azul", () => {
    expect(secao).toContain("--folder-default: #7fa3e6;");
    expect(secao).toContain(".reading-v2 ul.grid:has(> li.group > a) > li > a {");
    expect(ler("app/globals.css")).toContain("--folder-default");
    expect(ler("components/reading/library/ReadingLibrary.tsx")).toContain('<li className="group relative">');
  });

  it("as páginas da escrita usam as cores do padrão", () => {
    expect(secao).toMatch(/:root \.dt-notes-card \{[\s\S]*?linear-gradient\(135deg, #ffffff, #f1f6ff\)/);
  });
});

describe("D6: escrita na fonte e na escala do padrão", () => {
  it("troca a serifa pela fonte do padrão só na escrita", () => {
    expect(secao).toMatch(/:root \.dt-note-workspace,\s*:root \[data-feature-page\]:has\([^)]*\) \{\s*--font-serif: var\(--font-sans\);/);
    expect(ler("features/notes/components/notes.css")).toContain("font-family: var(--font-serif), Georgia, serif;");
  });

  it("título 32 px, corpo 16 px e coluna de 880 px", () => {
    expect(secao).toMatch(/:root \.dt-note-page-title \{\s*font-size: 32px;/);
    expect(secao).toMatch(/:root \.dt-note-editor \.bn-editor \{\s*font-size: 16px;/);
    expect(secao).toContain("--note-measure: 880px;");
  });

  it("no celular a barra dá espaço ao nome da página", () => {
    expect(secao).toMatch(/:root \.dt-note-ask \{\s*font-size: 0;/);
    expect(secao).toMatch(/:root \.dt-note-status\.is-idle \{\s*display: none;/);
    expect(ler("features/notes/components/NoteTopBar.tsx")).toContain("dt-note-ask");
  });
});

describe("D7: leitor com nomes inteiros e uma barra no topo do celular", () => {
  it("o chip repetido sai e a coleção ganha espaço", () => {
    expect(secao).toMatch(/\[data-reading-workspace\] \.dt-reading-feature \{\s*display: none;/);
    expect(secao).toMatch(/\[data-reading-workspace\] \.dt-reading-collection \{\s*max-width: 360px;/);
    const barra = ler("components/reading/workspace/ReadingBar.tsx");
    expect(barra).toContain("dt-reading-feature");
    expect(barra).toContain("dt-reading-collection");
  });

  it("no celular a folha perde moldura e a fileira de ajustes vai para o rodapé", () => {
    expect(secao).toMatch(/\[data-reading-workspace\] \[data-reader-unit\] article \{\s*padding: 18px 14px 24px;/);
    expect(secao).toMatch(
      /\[data-reading-workspace\] div:has\(> \.dt-reader-scroll\) > div:has\(\+ \.dt-reader-scroll\) \{\s*order: 2;/,
    );
  });

  it("a fileira de ajustes continua logo antes da rolagem no upstream", () => {
    const texto = ler("components/reading/TextUnitView.tsx");
    const fileira = texto.indexOf("<ReaderDisplayControls");
    const rolagem = texto.indexOf('className="dt-reader-scroll');
    expect(fileira).toBeGreaterThan(0);
    expect(rolagem).toBeGreaterThan(fileira);
    expect(texto.indexOf("data-reader-unit")).toBeGreaterThan(fileira);
  });
});

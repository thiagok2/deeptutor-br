/** A linha "Fonte: ..." do fim da resposta sai do corpo para aparecer com menos destaque. */
import { describe, expect, it } from "vitest";

import { pedacosDaFonte, separarFonte } from "@/features/edutrilha/fonteDaResposta";
import { temPagina, temPaginaEstatica } from "@/features/edutrilha/fontes/fontes";

describe("separarFonte", () => {
  it("tira a fonte do fim, com ou sem negrito", () => {
    expect(separarFonte("O Ideb subiu.\n\nFonte: ideb-maceio.md, saeb.md")).toEqual({
      corpo: "O Ideb subiu.",
      fonte: "Fonte: ideb-maceio.md, saeb.md",
    });
    expect(separarFonte("Texto.\n\n**Fontes:** `a.md`; `b.md`").fonte).toBe("Fontes: a.md; b.md");
  });

  it("deixa o texto como está sem fonte no fim ou com 'Fonte:' no meio de texto longo", () => {
    expect(separarFonte("Sem fonte aqui.")).toEqual({ corpo: "Sem fonte aqui.", fonte: null });
    const meio = "Fonte: a.md\n\nDepois vem um parágrafo inteiro que continua a resposta.";
    expect(separarFonte(meio)).toEqual({ corpo: meio, fonte: null });
  });
});

describe("pedacosDaFonte", () => {
  const comPagina = (a: string) => a === "a.md" || a === "c.md";

  it("liga só os nomes com página e deixa o resto como texto", () => {
    expect(pedacosDaFonte("Fontes: a.md, b.md; maceio/c.md.", comPagina)).toEqual([
      { texto: "Fontes: " },
      { arquivo: "a.md", href: "/fontes/a" },
      { texto: ", b.md; maceio/" },
      { arquivo: "c.md", href: "/fontes/c" },
      { texto: "." },
    ]);
  });

  it("sem nome com página, a linha fica um texto só", () => {
    expect(pedacosDaFonte("Fonte: b.md", comPagina)).toEqual([{ texto: "Fonte: b.md" }]);
  });

  it("spec 20261226-2359: todo .md da linha vira link; a página revisada continua no índice", () => {
    expect(temPaginaEstatica("2704302-maceio-ficha.md")).toBe(true);
    expect(temPaginaEstatica("BR-ldb.md")).toBe(false);
    expect(temPagina("BR-ldb.md")).toBe(true);
    expect(temPagina("../x.md")).toBe(false);
    const pedacos = pedacosDaFonte("Fonte: 2704302-maceio-ficha.md, BR-ldb.md; Censo Escolar", temPagina);
    expect(pedacos.filter((p) => "href" in p)).toEqual([
      { arquivo: "2704302-maceio-ficha.md", href: "/fontes/2704302-maceio-ficha" },
      { arquivo: "BR-ldb.md", href: "/fontes/BR-ldb" },
    ]);
  });
});

/** A linha "Fonte: ..." do fim da resposta sai do corpo para aparecer com menos destaque. */
import { describe, expect, it } from "vitest";

import { separarFonte } from "@/features/edutrilha/fonteDaResposta";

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

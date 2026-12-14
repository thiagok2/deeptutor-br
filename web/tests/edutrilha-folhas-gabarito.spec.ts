import { describe, expect, it } from "vitest";

import { extrairFolhas } from "@/lib/folhas-impressao";

const QUESTOES = Array.from({ length: 6 }, (_, i) => `${i + 1}. Pergunta de exemplo número ${i + 1} sobre localização?\nA) um\nB) dois\nC) três\nD) quatro`).join("\n\n");

describe("extrairFolhas", () => {
  it("com títulos de folha, mantém o comportamento", () => {
    const md = `## Folha do aluno\n${QUESTOES}\n\n## Folha do professor\nGabarito: 1) A 2) B 3) C 4) D 5) A 6) B, com notas para a turma toda.`;
    expect(extrairFolhas(md).map((f) => f.tipo).sort()).toEqual(["aluno", "professor"]);
  });

  it("sem títulos de folha, mas com seção de gabarito, separa aluno e professor", () => {
    const md = `Aqui vai a avaliação.\n\n${QUESTOES}\n\n### Gabarito do professor\n1) A 2) B 3) C 4) D 5) A 6) B`;
    const folhas = extrairFolhas(md);
    expect(folhas.map((f) => f.tipo)).toEqual(["aluno", "professor"]);
    expect(folhas[0].conteudo).not.toContain("Gabarito");
    expect(folhas[1].conteudo).toContain("Gabarito");
  });

  it("sem gabarito, não inventa folhas", () => {
    expect(extrairFolhas(`Texto livre.\n\n${QUESTOES}`)).toEqual([]);
  });
});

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

import { idsDoBanco } from "@/lib/folhas-impressao";

describe("idsDoBanco", () => {
  it("lista os [ID] do banco na ordem, sem repetir e sem pegar marcador de figura", () => {
    const md = "[[figura:MT9-5A26F4]]\n**1. [MT9-5A26F4]** x\n**2. [T-LP9-8CAC4E-3]** y\n**1. [MT9-5A26F4]** de novo [D23] [Texto]";
    expect(idsDoBanco(md)).toEqual(["MT9-5A26F4", "T-LP9-8CAC4E-3"]);
  });

  it("as folhas extraídas levam os ids da resposta inteira", () => {
    const md = `## Folha do aluno\n**1. [MT9-AAAAAA]** ${"texto ".repeat(20)}\n\n## Folha do professor\nGabarito curto, sem os ids mas com texto suficiente aqui para passar.`;
    for (const f of extrairFolhas(md)) expect(f.ids).toEqual(["MT9-AAAAAA"]);
  });
});

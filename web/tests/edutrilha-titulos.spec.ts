/**
 * Spec 20270101-2353: o marcador interno "New conversation" nunca aparece cru na tela, e o pt não usa "companheiro"
 * (o assistente da leitura é o "Tutor de leitura"). Se um sync desfizer uma das linhas, este teste falha.
 */
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

const ler = (caminho: string) => readFileSync(join(__dirname, "..", caminho), "utf8");

describe("D1: marcador traduzido", () => {
  it.each([
    ["components/reading/workspace/ReadingBar.tsx", 'displaySessionTitle(title, t("Reading companion title"))'],
    ["components/reading/library/ReadingFolder.tsx", 'displaySessionTitle(session.title, t("New reading conversation"))'],
    ["components/sidebar/PartnerNavigation.tsx", "displaySessionTitle(row.title, t('New conversation'))"],
    ["components/sidebar/CommandPalette.tsx", "displaySessionTitle(session.title, t('New conversation'))"],
  ])("%s usa displaySessionTitle", (arquivo, trecho) => {
    expect(ler(arquivo)).toContain(trecho);
  });
});

describe("D2: termos pt", () => {
  const pt = JSON.parse(ler("locales/pt/app.json")) as Record<string, string>;

  it("nenhum texto pt usa companheiro", () => {
    const com = Object.entries(pt).filter(([, valor]) => /companheir/i.test(valor));
    expect(com).toEqual([]);
  });

  it("o assistente da leitura é o Tutor de leitura", () => {
    expect(pt["Reading companion title"]).toBe("Tutor de leitura");
    expect(pt["Reading companion"]).toBe("Tutor de leitura");
    expect(pt["New conversation"]).toBe("Nova conversa");
  });
});

/**
 * O assistente se chama Edu, e o professor não vê o modelo nem as ferramentas
 * que gastam (spec home guiada, pedidos de 10/12/2026).
 */
import { readFileSync } from "node:fs";
import path from "node:path";
import { render } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import ModelSelector from "@/components/chat/home/ModelSelector";
import { POR_PERFIL } from "@/features/edutrilha/home-guiada";

const guiada = vi.hoisted(() => ({ lista: undefined as unknown }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => guiada.lista }));
vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (key: string) => key }) }));

const lerJson = (arquivo: string) =>
  JSON.parse(readFileSync(path.resolve(__dirname, "..", arquivo), "utf8")) as Record<string, string>;

describe("o assistente se chama Edu", () => {
  const overlay = lerJson("overlays/pt-BR.json");
  const pt = lerJson("locales/pt/app.json");

  it("a chave do nome e as frases com o nome trocam Dito por Edu", () => {
    expect(overlay["Dito"]).toBe("Edu");
    expect(overlay["Ask Dito"]).toBe("Perguntar ao Edu");
  });

  it("nenhuma frase em português do upstream mostra o nome antigo", () => {
    const sobra = Object.keys(pt).filter((k) => /\bDito\b/.test(pt[k]) && !/\bEdu\b/.test(overlay[k] ?? ""));
    expect(sobra).toEqual([]);
  });

  it("os nomes escritos direto no código passam pela tradução", () => {
    for (const arquivo of [
      "components/chat/home/SideChatResponderMenu.tsx",
      "components/chat/home/ResponderList.tsx",
      "components/chat/home/SessionViewerPanel.tsx",
      "components/quiz/QuizFollowupTabBody.tsx",
    ]) {
      const fonte = readFileSync(path.resolve(__dirname, "..", arquivo), "utf8");
      expect(fonte, arquivo).toContain('t("Dito")');
      expect(fonte, arquivo).not.toMatch(/(label=|\? |: )"Dito"/);
    }
  });
});

describe("o professor não vê o modelo", () => {
  const props = {
    options: [],
    activeDefault: null,
    value: null,
    loading: false,
    error: false,
    onChange: () => {},
    onSelectReasoning: () => {},
    onRefresh: () => {},
  };

  it("o seletor some para o professor, em qualquer caixa de mensagem", () => {
    guiada.lista = POR_PERFIL.DOCENTE;
    const { container } = render(<ModelSelector {...props} />);
    expect(container).toBeEmptyDOMElement();
  });

  it("o administrador continua com o seletor", () => {
    guiada.lista = null;
    const { container } = render(<ModelSelector {...props} />);
    expect(container).not.toBeEmptyDOMElement();
  });

  it("a lista guarda o nome do modelo, a nota, a barra de endereço e os outros respondentes", () => {
    const { ferramentas, seletorDeModelo } = POR_PERFIL.DOCENTE;
    expect(seletorDeModelo).toBe(false);
    expect(ferramentas).toEqual({
      outrosRespondentes: false,
      nota: false,
      arquivo: true,
      geogebra: true,
      endereco: false,
    });
  });
});

describe("ligações com o upstream", () => {
  it.each([
    ["components/chat/home/ModelSelector.tsx", "useListaGuiada"],
    ["components/chat/home/ContextBudgetChip.tsx", "useListaGuiada"],
    ["components/chat/home/ViewerLauncher.tsx", "ferramentas"],
    ["components/chat/home/ChatComposer.tsx", "guiada?.composer"],
  ])("%s continua chamando %s", (arquivo, marca) => {
    expect(readFileSync(path.resolve(__dirname, "..", arquivo), "utf8")).toContain(marca);
  });
});

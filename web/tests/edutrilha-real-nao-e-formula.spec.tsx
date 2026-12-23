import { render, waitFor } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { initI18n } from "@/i18n/init";

initI18n("pt");

// specs/20261222-2346-ajustes-tela-do-chat: "R$" é moeda, nunca fórmula.
describe("valores em reais no chat", () => {
  it("mostra R$ como texto, sem virar fórmula entre dois cifrões", async () => {
    const { container } = render(
      <MarkdownRenderer
        content={
          // Texto real da resposta (sessão unified_1797992552938, mensagem 54).
          "**Maceió recebeu R$ 7,3 mi em 2023, R$ 13,3 mi em 2024, ficou em R$ 0 em 2025 e 2026, e deve voltar para R$ 13,5 mi a R$ 17,7 mi em 2027.**\n\n" +
          "- Em **2025**, deixaram de entrar **R$ 24,3 mi a R$ 32,9 mi**.\n" +
          "  - a parte de **aprendizagem** não entrou **porque o indicador caiu**: **R$ 12,9 mi a R$ 17,5 mi**."
        }
        variant="prose"
      />,
    );
    await waitFor(() => expect(container).toHaveTextContent("R$ 7,3 mi em 2023, R$ 13,3 mi em 2024"));
    expect(container.querySelectorAll(".katex")).toHaveLength(0);
    expect(container).toHaveTextContent("R$ 13,5 mi a R$ 17,7 mi em 2027");
    expect(container).toHaveTextContent("R$ 24,3 mi a R$ 32,9 mi");
    expect(container).toHaveTextContent("R$ 12,9 mi a R$ 17,5 mi");
  });

  it("continua desenhando a fórmula de verdade na mesma resposta", async () => {
    const { container } = render(
      <MarkdownRenderer content={"Custa R$ 2,50 e $0,25 = \\frac{1}{4}$ do total."} variant="prose" />,
    );
    await waitFor(() => expect(container.querySelectorAll(".katex")).toHaveLength(1));
    expect(container).toHaveTextContent("Custa R$ 2,50 e");
  });

  it("não mexe em R$ dentro de código", async () => {
    const { container } = render(<MarkdownRenderer content={"Use `R$ 1` aqui."} variant="prose" />);
    await waitFor(() => expect(container.querySelector("code")?.textContent).toBe("R$ 1"));
  });
});

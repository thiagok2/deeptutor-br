/** Erro técnico da resposta: na tela uma frase simples, o detalhe no console (pedido de 24/12). */
import { afterEach, describe, expect, it, vi } from "vitest";

import { erroAmigavel } from "@/features/edutrilha/erroAmigavel";

afterEach(() => vi.restoreAllMocks());

describe("erroAmigavel", () => {
  it("troca o erro do provedor por frase simples e manda o detalhe ao console", () => {
    const console_ = vi.spyOn(console, "error").mockImplementation(() => {});
    const tela = erroAmigavel("[openai (api.openai.com)] HTTP 429: Rate limit reached for gpt-5.4", "padrão");
    expect(tela).toBe("O assistente está com muita procura agora. Tente de novo em instantes.");
    expect(console_).toHaveBeenCalledWith("[EduTrilha] a resposta falhou:", expect.stringContaining("HTTP 429"));
    expect(erroAmigavel("Request timed out after 60s", "padrão")).toBe("A resposta demorou demais. Tente de novo.");
    expect(erroAmigavel("KeyError: 'choices'", "padrão")).toBe("Não consegui responder agora. Tente de novo em instantes.");
  });

  it("mantém a mensagem já escrita para a pessoa e usa o padrão quando não há detalhe", () => {
    expect(erroAmigavel("Você chegou ao limite desta janela. Ela renova às 15h.", "padrão")).toBe(
      "Você chegou ao limite desta janela. Ela renova às 15h.",
    );
    expect(erroAmigavel(undefined, "padrão")).toBe("padrão");
    expect(erroAmigavel("  ", "padrão")).toBe("padrão");
  });
});

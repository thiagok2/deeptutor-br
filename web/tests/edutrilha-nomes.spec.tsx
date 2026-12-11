/** Código do aluno -> nome, só na tela: troca em qualquer mensagem, sem rede quando não há código. */
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { __reiniciarNomes, acharCodigos, trocarCodigos } from "@/features/edutrilha/contexto/nomes";

const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));

const A = "ALUNO_7F3A9C21B4";
const B = "ALUNO_0123456789";
const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });

beforeEach(() => {
  rede.fetch.mockReset();
  __reiniciarNomes();
});
afterEach(cleanup);

describe("troca de código por nome", () => {
  it("acha os códigos válidos e ignora o que parece mas não é", () => {
    expect(acharCodigos(`Comece pelo ${A}, depois ${A} e ${B}. ALUNO_curto e ALUNO_7f3a9c21b4 não valem.`)).toEqual([A, B]);
    expect(acharCodigos("texto comum")).toEqual([]);
  });

  it("mostra o nome no lugar do código em qualquer mensagem, e mantém o código que o servidor não conhece", async () => {
    rede.fetch.mockResolvedValue(ok({ nomes: { [A]: "Beatriz Lima" } }));
    render(<MarkdownRenderer content={`Comece pelo ${A}; o ${B} segue igual.`} />);
    expect(await screen.findByText(/Comece pelo Beatriz Lima \(ALUNO_7F3A9C21B4\); o ALUNO_0123456789 segue igual\./)).toBeTruthy();
    expect(rede.fetch.mock.calls[0][0]).toBe(`/api/edutrilha/contexto/nomes?codigos=${A},${B}`);
  });

  it("outra mensagem com o mesmo aluno usa o nome já conhecido, sem nova consulta", async () => {
    rede.fetch.mockResolvedValue(ok({ nomes: { [A]: "Beatriz Lima" } }));
    const { unmount } = render(<MarkdownRenderer content={`Olhe o ${A}.`} />);
    await screen.findByText(/Olhe o Beatriz Lima \(ALUNO_7F3A9C21B4\)\./);
    unmount();
    render(<MarkdownRenderer content={`Mensagem antiga sobre o ${A}.`} />);
    expect(await screen.findByText(/Mensagem antiga sobre o Beatriz Lima \(ALUNO_7F3A9C21B4\)\./)).toBeTruthy();
    expect(rede.fetch).toHaveBeenCalledTimes(1);
  });

  it("texto sem código não consulta o servidor", async () => {
    render(<MarkdownRenderer content="Plano de aula sobre frações." />);
    expect(await screen.findByText("Plano de aula sobre frações.")).toBeTruthy();
    expect(rede.fetch).not.toHaveBeenCalled();
  });

  it("falha na consulta deixa o código, sem quebrar", async () => {
    rede.fetch.mockRejectedValue(new Error("fora"));
    render(<MarkdownRenderer content={`Veja o ${B}.`} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(await screen.findByText(/Veja o ALUNO_0123456789\./)).toBeTruthy();
    expect(trocarCodigos(`x ${B}`)).toBe(`x ${B}`);
  });

  it("o MarkdownRenderer chama a troca (falha se um sync apagar)", async () => {
    const { readFileSync } = await import("node:fs");
    expect(readFileSync("components/common/MarkdownRenderer.tsx", "utf-8")).toContain("useNomesDosAlunos(content)");
  });

  it("o ritmo do texto das respostas está no globals.css (falha se um sync apagar)", async () => {
    const { readFileSync } = await import("node:fs");
    expect(readFileSync("app/globals.css", "utf-8")).toContain("ritmo do texto das respostas no chat");
  });
});

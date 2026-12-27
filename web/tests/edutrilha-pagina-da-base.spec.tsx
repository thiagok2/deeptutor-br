/** Página de um arquivo da base sem página revisada (spec 20261226-2359-fonte-em-todas-as-respostas, D3). */
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { mensagemDoErro, PaginaDaBase } from "@/features/edutrilha/fontes/PaginaDaBase";

const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("next/image", () => ({ default: () => null }));
vi.mock("@/components/common/MarkdownRenderer", () => ({ default: ({ content }: { content: string }) => <div>{content}</div> }));

beforeEach(() => rede.fetch.mockReset());
afterEach(cleanup);

describe("PaginaDaBase", () => {
  it("mostra o arquivo da base com a faixa 'sem revisão'", async () => {
    rede.fetch.mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({
        arquivo: "BR-ldb.md",
        titulo: "LDB",
        titulo_original: "LDB",
        apresentacao: "",
        origem: "",
        corpo: "Art. 24.",
        observatorio: null,
        atualizado_em: "2026-12-26",
        situacao: "sem revisão",
      }),
    });
    render(<PaginaDaBase arquivo="BR-ldb.md" />);
    expect(await screen.findByText("LDB")).toBeTruthy();
    expect(screen.getByText(/Texto da base, sem revisão/)).toBeTruthy();
    expect(rede.fetch).toHaveBeenCalledWith("/api/edutrilha/fontes/BR-ldb.md");
  });

  it("explica quando não acha ou o nome é repetido", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 404 });
    render(<PaginaDaBase arquivo="x.md" />);
    expect(await screen.findByRole("alert")).toBeTruthy();
    expect(mensagemDoErro(409)).toMatch(/mais de um arquivo/);
  });
});

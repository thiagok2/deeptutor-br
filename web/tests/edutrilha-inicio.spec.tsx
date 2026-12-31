/** O início de cada conta pelo endereço raiz (specs/20261231-1253-ajustes-de-layout-e-ux, D1). */
import { cleanup, render, renderHook, screen, waitFor } from "@testing-library/react";
import { readFileSync } from "node:fs";
import path from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { IrParaOInicio } from "@/features/edutrilha/painel/IrParaOInicio";
import { destinoDoLogin, inicioDaConta, TELA_DO_INICIO, useInicio } from "@/features/edutrilha/painel/inicio";

const h = vi.hoisted(() => ({ status: vi.fn(), replace: vi.fn(), modo: "gestor" as string }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: h.status }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: h.replace, push: vi.fn() }) }));
vi.mock("@/features/edutrilha/gestor/meuParceiro", () => ({
  useMeuParceiro: () => null,
  useModoDoGestor: () => h.modo,
}));

const ler = (arquivo: string) => readFileSync(path.resolve(__dirname, "..", arquivo), "utf8");

beforeEach(() => {
  h.status.mockReset();
  h.replace.mockReset();
  h.modo = "gestor";
});
afterEach(cleanup);

describe("início pelo endereço raiz", () => {
  it("o endereço raiz vai a /inicio, e não ao chat (guarda do next.config.js do upstream)", () => {
    const config = ler("next.config.js");
    expect(config).toContain('{ source: "/", destination: "/inicio", permanent: false }');
    expect(config).not.toContain('{ source: "/", destination: "/chat"');
    expect(TELA_DO_INICIO).toBe("/inicio");
  });

  it("no login, / e /inicio viram o início da conta; um pedido explícito vale (R1.5)", () => {
    const docente = { authenticated: true, is_admin: false, perfil: "DOCENTE" } as never;
    expect(destinoDoLogin("/", docente)).toBe("/painel-do-professor");
    expect(destinoDoLogin("/inicio", docente)).toBe("/painel-do-professor");
    expect(destinoDoLogin("/learning/books/abc", docente)).toBe("/learning/books/abc");
    expect(destinoDoLogin("/chat", docente)).toBe("/chat");
  });

  it("a conta sem perfil continua começando no chat (resposta 1)", () => {
    expect(inicioDaConta({ authenticated: true, is_admin: false } as never)).toBe("/chat");
    expect(destinoDoLogin("/inicio", { authenticated: true, is_admin: false } as never)).toBe("/chat");
  });

  it("o link Início aponta para /inicio enquanto o status não chega, nunca para o chat (R1.6)", async () => {
    let soltar: (s: unknown) => void = () => undefined;
    h.status.mockReturnValue(new Promise((r) => (soltar = r)));
    const { result } = renderHook(() => useInicio());
    expect(result.current).toBe("/inicio");
    soltar({ authenticated: true, is_admin: false, perfil: "GESTOR_REDE" });
    await waitFor(() => expect(result.current).toBe("/painel-do-gestor"));
  });

  it.each([
    [{ authenticated: true, is_admin: true, ver_como: null }, "gestor", "/painel"],
    [{ authenticated: true, is_admin: false, perfil: "GESTOR_ESCOLAR" }, "gestor", "/painel-do-gestor"],
    [{ authenticated: true, is_admin: false, perfil: "GESTOR_REDE" }, "professor", "/painel-do-professor"],
    [{ authenticated: true, is_admin: false, perfil: "DOCENTE" }, "gestor", "/painel-do-professor"],
    [{ authenticated: true, is_admin: false }, "gestor", "/chat"],
  ])("a página /inicio mostra o carregamento e leva ao início certo (%o, modo %s)", async (status, modo, destino) => {
    h.modo = modo;
    h.status.mockResolvedValue(status);
    render(<IrParaOInicio />);
    expect(screen.getByRole("status")).toBeTruthy();
    await waitFor(() => expect(h.replace).toHaveBeenCalledWith(destino));
    expect(h.replace).toHaveBeenCalledTimes(1);
  });

  it("a página /inicio é do fork e só chama o componente", () => {
    expect(ler("app/(utility)/inicio/page.tsx")).toContain("<IrParaOInicio />");
  });
});

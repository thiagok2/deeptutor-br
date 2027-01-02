// Novidades da versão (specs/20270102-1340-novidades-da-versao).
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const quem = vi.hoisted(() => ({ lista: {} as object | null | undefined, papel: {} as Record<string, boolean> }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => quem.lista }));
vi.mock("@/features/edutrilha/papel/usePapel", () => ({ usePapel: () => quem.papel }));

import { CHAVE_VISTA, NovidadesDaVersao } from "@/features/edutrilha/novidades/NovidadesDaVersao";
import { NOVIDADES, VERSAO } from "@/features/edutrilha/novidades/versao";

const abrir = () => {
  render(<NovidadesDaVersao />);
  fireEvent.click(screen.getByRole("button", { name: /Novidades da versão/ }));
  return screen.getByRole("dialog");
};

beforeEach(() => {
  window.localStorage.clear();
  quem.lista = {};
  quem.papel = { carregando: false, gestor: false, podeModoProfessor: false };
});
afterEach(cleanup);

describe("novidades da versão", () => {
  it("mostra o número da versão e, ao professor, só o que é dele", () => {
    const texto = abrir().textContent;
    expect(texto).toContain(`Novidades da versão ${VERSAO.numero}`);
    expect(texto).toContain("Botão de quiz");
    expect(texto).not.toContain("meta do Ideb");
    expect(texto).not.toContain("Administração");
  });

  it("o gestor vê a gestão; com modo professor, também a sala de aula", () => {
    quem.papel = { carregando: false, gestor: true, podeModoProfessor: false };
    expect(abrir().textContent).toContain("meta do Ideb");
    expect(screen.getByRole("dialog").textContent).not.toContain("Botão de quiz");
    cleanup();
    quem.papel.podeModoProfessor = true;
    expect(abrir().textContent).toContain("Botão de quiz");
  });

  it("o administrador vê tudo", () => {
    quem.lista = null;
    const texto = abrir().textContent;
    for (const g of NOVIDADES) for (const n of g.itens) expect(texto).toContain(n.titulo);
  });

  it("a bolinha some ao abrir e volta quando a versão muda", () => {
    render(<NovidadesDaVersao />);
    expect(screen.getByTestId("novidade-nao-vista")).toBeTruthy();
    fireEvent.click(screen.getByRole("button"));
    expect(screen.queryByTestId("novidade-nao-vista")).toBeNull();
    cleanup();
    render(<NovidadesDaVersao />);
    expect(screen.queryByTestId("novidade-nao-vista")).toBeNull();
    cleanup();
    window.localStorage.setItem(CHAVE_VISTA, "0.9");
    render(<NovidadesDaVersao />);
    expect(screen.getByTestId("novidade-nao-vista")).toBeTruthy();
  });

  it("Esc fecha e devolve o foco; sem saber quem é, não aparece", () => {
    abrir();
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(document.activeElement).toBe(screen.getByRole("button"));
    cleanup();
    quem.lista = undefined;
    const { container } = render(<NovidadesDaVersao />);
    expect(container.textContent).toBe("");
  });

  it("está na moldura de todas as telas", () => {
    expect(readFileSync(join(process.cwd(), "components/layout/AppShell.tsx"), "utf-8")).toContain("<NovidadesDaVersao />");
  });
});

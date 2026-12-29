/** Reconstruir e gerar de novo escondidos e com aviso forte (spec 20261228-0008, a pedido em 28/12). */
import { readFileSync } from "node:fs";
import path from "node:path";

import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { BotaoDeNovaGeracao, PALAVRA_DO_LIVRO, ReconstruirEscondido } from "@/features/edutrilha/livros/AcaoPerigosa";

afterEach(cleanup);
const RAIZ = path.resolve(__dirname, "..");

describe("reconstruir o livro", () => {
  it("fica em Opções avançadas e só roda depois de digitar a palavra", () => {
    const onRebuild = vi.fn();
    render(<ReconstruirEscondido onRebuild={onRebuild} />);
    expect(screen.getByTestId("opcoes-avancadas").hasAttribute("open")).toBe(false);
    fireEvent.click(screen.getByText("Reconstruir o livro inteiro…"));
    const dialogo = screen.getByRole("alertdialog");
    expect(dialogo.textContent).toContain("Apaga TODAS as páginas");
    const confirmar = screen.getByText("Apagar e gerar de novo") as HTMLButtonElement;
    expect(confirmar.disabled).toBe(true);
    fireEvent.change(screen.getByLabelText(`Para continuar, digite ${PALAVRA_DO_LIVRO}`), { target: { value: "reconstrui" } });
    expect(confirmar.disabled).toBe(true);
    fireEvent.change(screen.getByLabelText(`Para continuar, digite ${PALAVRA_DO_LIVRO}`), { target: { value: "reconstruir" } });
    fireEvent.click(confirmar);
    expect(onRebuild).toHaveBeenCalledTimes(1);
  });

  it("cancelar não reconstrói", () => {
    const onRebuild = vi.fn();
    render(<ReconstruirEscondido onRebuild={onRebuild} />);
    fireEvent.click(screen.getByText("Reconstruir o livro inteiro…"));
    fireEvent.click(screen.getByText("Cancelar"));
    expect(screen.queryByRole("alertdialog")).toBeNull();
    expect(onRebuild).not.toHaveBeenCalled();
  });
});

describe("gerar a página de novo", () => {
  it("pede confirmação antes", () => {
    const onRecompile = vi.fn();
    render(<BotaoDeNovaGeracao onRecompile={onRecompile} />);
    fireEvent.click(screen.getByText("Gerar página de novo…"));
    expect(onRecompile).not.toHaveBeenCalled();
    expect(screen.getByRole("alertdialog").textContent).toContain("Custa IA");
    fireEvent.click(screen.getByText("Apagar e gerar de novo"));
    expect(onRecompile).toHaveBeenCalledTimes(1);
  });
});

describe("guardas de sync", () => {
  const ler = (...partes: string[]) => readFileSync(path.join(RAIZ, ...partes), "utf8");
  it("a barra lateral não tem mais o reconstruir no topo, só o escondido", () => {
    const fonte = ler("app", "(workspace)", "learning", "books", "components", "BookSidebar.tsx");
    expect(fonte).toContain("<ReconstruirEscondido onRebuild={onRebuild}");
    expect(fonte).not.toContain('t("Rebuild book")');
  });
  it("o ↻ do bloco pede confirmação e a barrinha não some mais", () => {
    const fonte = ler("app", "(workspace)", "learning", "books", "components", "blocks", "BlockRenderer.tsx");
    expect(fonte).toContain("onClick={() => setConfirmaRegenerar(true)}");
    expect(fonte).toContain("avisos={AVISO_DO_BLOCO}");
    // Só o "Tentar de novo" do bloco com erro segue direto (não há texto a perder).
    expect(fonte.split("onClick={() => onRegenerate(block)}").length - 1).toBe(1);
    expect(fonte).not.toContain("group-hover:opacity-100");
  });
  it("a página usa o botão com confirmação", () => {
    const fonte = ler("app", "(workspace)", "learning", "books", "components", "PageReader.tsx");
    expect(fonte).toContain("<BotaoDeNovaGeracao onRecompile={onRecompile}");
    expect(fonte).not.toContain('t("Force regenerate")');
  });
});

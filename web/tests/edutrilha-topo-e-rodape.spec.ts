// Pedidos de 02/01: o logo vai para o fim da linha com nome grande; o rodapé só aparece na borda de baixo.
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { describe, expect, it } from "vitest";

import { nomeChegaNoLogo } from "@/features/edutrilha/identidade/logoNoFim";

const ler = (p: string) => readFileSync(join(process.cwd(), p), "utf-8");

describe("logo do topo", () => {
  it("fica no meio com nome curto e sai com nome grande", () => {
    expect(nomeChegaNoLogo(500, 960, 230)).toBe(false);
    expect(nomeChegaNoLogo(840, 960, 230)).toBe(true); // encostaria no logo
    expect(nomeChegaNoLogo(1100, 960, 230)).toBe(true);
  });
});

describe("rodapé do sistema", () => {
  it("fica preso ao mouse, com sensor e foco do teclado", () => {
    expect(ler("components/layout/AppShell.tsx")).toContain("et-rodape-sensor");
    const css = ler("features/edutrilha/theme.css");
    expect(css).toMatch(/hover: hover\) and \(pointer: fine\) \{\s+\.et-rodape-area/);
    expect(css).toContain(".et-rodape-area:is(:hover, :focus-within)");
  });
});

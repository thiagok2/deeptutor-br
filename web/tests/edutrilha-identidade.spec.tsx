/**
 * Identidade visual do EduTrilha Tutor (spec 20261208-2250). Se um sync com o
 * upstream apagar uma das ligações do fork, um destes falha.
 */
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { act, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { Footer } from "@/components/branding/Footer";
import { Logo } from "@/components/branding/Logo";
import { EntrandoNoAmbiente } from "@/features/edutrilha/EntrandoNoAmbiente";
import { FORCED_LANGUAGE } from "@/features/edutrilha/language";
import overlay from "@/overlays/pt-BR.json";

const root = process.cwd();
const read = (file: string) => readFileSync(path.join(root, file), "utf8");

describe("nome", () => {
  it("o overlay em português não fala dos nomes antigos", () => {
    const antigos = Object.entries(overlay).filter(
      ([, value]) => typeof value === "string" && /Meu Tutor EPT/.test(value),
    );
    expect(antigos).toEqual([]);
    const deeptutor = Object.entries(overlay).filter(
      ([key, value]) =>
        typeof value === "string" &&
        value.includes("DeepTutor") &&
        // créditos e endereços do upstream continuam com o nome dele
        !/HKUDS\/DeepTutor|SiliconFlow/.test(`${key} ${value}`),
    );
    expect(deeptutor).toEqual([]);
  });

  it("frase nova do upstream com o nome antigo é acusada depois de um sync", () => {
    // O catálogo `pt` do upstream pode ganhar frases com "DeepTutor"; cada uma
    // precisa de uma entrada no overlay. Se este teste falhar, rode o roteiro
    // "Depois do merge" do SYNC_UPSTREAM_BR.md.
    const pt = JSON.parse(read("locales/pt/app.json")) as Record<string, unknown>;
    const faltando = Object.entries(pt).filter(
      ([key, value]) =>
        typeof value === "string" &&
        value.includes("DeepTutor") &&
        !(key in overlay) &&
        !/HKUDS\/DeepTutor|SiliconFlow/.test(`${key} ${value}`),
    );
    expect(faltando.map(([key]) => key)).toEqual([]);
  });

  it("título da aba e idioma da página", () => {
    const layout = read("app/layout.tsx");
    expect(layout).toContain('title: "EduTrilha Tutor"');
    expect(layout).toContain('lang="pt-BR"');
    expect(layout).toContain("@/features/edutrilha/theme.css");
  });

  it("o logo mostra EduTrilha e Tutor; o rodapé não tem link vazio", () => {
    render(
      <>
        <Logo />
        <Footer />
      </>,
    );
    expect(screen.getAllByText("EduTrilha").length).toBeGreaterThan(0);
    expect(screen.getAllByText("Tutor").length).toBeGreaterThan(0);
    expect(document.querySelector('a[href="#"]')).toBeNull();
  });
});

describe("Observatório", () => {
  it("não sobra arquivo nem referência", () => {
    expect(existsSync(path.join(root, "public/brand/logo-observatorio.svg"))).toBe(false);
    expect(existsSync(path.join(root, "components/branding/Watermark.tsx"))).toBe(false);
    for (const file of ["components/branding/Logo.tsx", "app/(auth)/layout.tsx"]) {
      expect(read(file), file).not.toMatch(/observat[oó]rio|Watermark|Meu Tutor EPT/i);
    }
    // O rodapé e o Sobre podem apontar para o Observatório público do EduTrilha
    // (spec 20261223-0815-rodape-e-sobre), mas a marca antiga não volta.
    for (const file of ["components/branding/Footer.tsx", "app/(utility)/about/page.tsx"]) {
      expect(read(file), file).not.toMatch(/logo-observatorio|Watermark|Meu Tutor EPT/i);
    }
  });
});

describe("tom do texto", () => {
  it("SAEB e IDEB não aparecem soltos na interface", () => {
    expect(read("components/branding/Footer.tsx")).not.toMatch(/SAEB|IDEB/);
    expect(read("app/layout.tsx")).not.toMatch(/SAEB|IDEB/);
  });
});

describe("slogan, estação dourada e prévia do link", () => {
  it("o login traz o slogan do EduTrilha", () => {
    const login = read("app/(auth)/login/page.tsx");
    expect(login).toContain("Cada estudante, uma trilha.");
    expect(login).toContain("Cada trilha, uma conquista.");
  });

  it("o fundo tem a estação dourada da conquista", () => {
    expect(read("features/edutrilha/brand/assets/fundo-claro.svg")).toContain("#f59e0b");
  });

  it("a imagem de prévia existe, tem menos de 300 KB e o layout a anuncia", () => {
    const file = path.join(root, "public/og-image.jpg");
    expect(existsSync(file)).toBe(true);
    expect(readFileSync(file).length).toBeLessThan(300 * 1024);
    const layout = read("app/layout.tsx");
    expect(layout).toContain("og-image.jpg");
    expect(layout).toContain("SITE_URL");
  });
});

describe("links do upstream", () => {
  it("ficam escondidos; o crédito segue em texto", () => {
    expect(read("features/edutrilha/upstream-links.ts")).toContain("SHOW_UPSTREAM_LINKS = false");
    expect(read("features/settings/sections/AboutSettingsSection.tsx")).toContain("SHOW_UPSTREAM_LINKS &&");
    const about = read("app/(utility)/about/page.tsx");
    expect(about).toContain("DeepTutor");
    expect(about).not.toContain("github.com");
  });
});

describe("tema", () => {
  it("só o claro do EduTrilha é aplicado, mesmo com outro guardado", async () => {
    localStorage.setItem("deeptutor-theme", "dark");
    const theme = await import("@/lib/theme");
    expect(theme.resolveTheme("dark")).toBe("snow");
    expect(theme.resolveTheme(null)).toBe("snow");
    theme.applyThemeToDocument("glass");
    expect(document.documentElement.classList.contains("theme-snow")).toBe(true);
    expect(document.documentElement.classList.contains("dark")).toBe(false);
    expect(theme.getStoredTheme()).toBeNull();
  });

  it("o script de abertura e o seletor respeitam o tema fixo", () => {
    expect(read("components/ThemeScript.tsx")).toContain("FORCED_THEME");
    expect(read("features/settings/sections/AppearanceSettingsSection.tsx")).toContain(
      "FORCED_THEME",
    );
  });
});

describe("rodapé e fundo da marca", () => {
  it("a área de conteúdo tem o fundo e o rodapé do EduTrilha", () => {
    const shell = read("components/layout/AppShell.tsx");
    expect(shell).toContain("<BrandBackdrop />");
    expect(shell).toContain("<Footer brand />");
    expect(shell).toContain("SHOW_UPSTREAM_LINKS && <ModelGoPromoCard />");
  });
});

describe("idioma", () => {
  it("é fixo em português e o seletor fica desabilitado", () => {
    expect(FORCED_LANGUAGE).toBe("pt");
    expect(read("i18n/I18nProvider.tsx")).toContain("FORCED_LANGUAGE");
    expect(read("components/settings/SettingsOverview.tsx")).toContain("disabled");
  });
});

describe("cores", () => {
  const css = read("features/edutrilha/theme.css");
  const hex = (v: string) => {
    const n = parseInt(v.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((c) => {
      const s = c / 255;
      return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
    });
  };
  const lum = (v: string) => {
    const [r, g, b] = hex(v);
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const contrast = (a: string, b: string) => {
    const [hi, lo] = [lum(a), lum(b)].sort((x, y) => y - x);
    return (hi + 0.05) / (lo + 0.05);
  };

  it("cada tema tem contraste de pelo menos 4,5:1 no botão principal", () => {
    const blocks = [...css.matchAll(/([.:\w-]+)\s*\{([^}]*)\}/g)];
    expect(blocks.length).toBeGreaterThanOrEqual(4);
    for (const [, selector, body] of blocks) {
      const primary = body.match(/--primary:\s*(#[0-9a-f]{6})/i)?.[1];
      const on = body.match(/--primary-foreground:\s*(#[0-9a-f]{6})/i)?.[1];
      if (!primary || !on) continue;
      expect(contrast(primary, on), selector).toBeGreaterThanOrEqual(4.5);
    }
  });

  it("nenhum tema usa mais o terracota ou o roxo", () => {
    expect(css).not.toMatch(/#b0501e|#d4734b|#a855f7/i);
    expect(css.match(/#2563eb|#3b82f6/gi)?.length).toBeGreaterThanOrEqual(4);
  });
});

describe("livro depois do login", () => {
  afterEach(() => vi.useRealTimers());

  it("folheia por alguns segundos, diz o que abre e então segue", () => {
    vi.useFakeTimers();
    const onPronto = vi.fn();
    render(<EntrandoNoAmbiente nome="Maria" onPronto={onPronto} />);
    expect(screen.getByRole("status").textContent).toContain("Welcome");
    expect(screen.getByRole("status").textContent).toContain("Opening your workspace");
    act(() => vi.advanceTimersByTime(2000));
    expect(screen.getByRole("status").textContent).toContain("Gathering your classes");
    expect(onPronto).not.toHaveBeenCalled();
    act(() => vi.advanceTimersByTime(3000));
    expect(onPronto).toHaveBeenCalledTimes(1);
  });
});

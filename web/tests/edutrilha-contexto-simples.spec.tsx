/** O professor vê só a porcentagem e uma frase simples; nada de tokens, cache ou modelo. */
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import ContextBudgetChip from "@/components/chat/home/ContextBudgetChip";
import { UsageFooter } from "@/features/edutrilha/UsageFooterGuiado";

const guiada = vi.hoisted(() => ({ lista: null as unknown }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => guiada.lista }));
vi.mock("react-i18next", () => ({
  useTranslation: () => ({ t: (k: string) => k, i18n: { language: "pt" } }),
}));

const budget = {
  window: 400000,
  used_tokens: 9300,
  free_tokens: 390700,
  model: "gpt-5.4-nano",
  segments: [{ key: "system_tools", tokens: 5200 }],
};

describe("contexto simples para o professor", () => {
  it("professor: sem modelo, sem segmentos, com frase simples", () => {
    guiada.lista = { seletorDeModelo: false };
    render(<ContextBudgetChip budget={budget} />);
    fireEvent.click(screen.getByRole("button"));
    expect(screen.queryByText("gpt-5.4-nano")).toBeNull();
    expect(screen.queryByText("contextBudget.segment.system_tools")).toBeNull();
    expect(screen.getByText("Memória da conversa")).toBeTruthy();
  });

  it("admin: painel completo", () => {
    guiada.lista = null;
    render(<ContextBudgetChip budget={budget} />);
    fireEvent.click(screen.getByRole("button"));
    expect(screen.getByText("gpt-5.4-nano")).toBeTruthy();
  });

  it("rodapé de tokens some para o professor", () => {
    guiada.lista = { seletorDeModelo: false };
    const { container } = render(<UsageFooter turn={{} as never} session={{} as never} />);
    expect(container.innerHTML).toBe("");
  });
});

import { PlayAudioButton } from "@/components/voice/SpeechButton";
import { SoCompleto } from "@/features/edutrilha/SoCompleto";

describe("voz poupada para o professor", () => {
  it("botão de ouvir e filhos 'só completo' somem para o professor e aparecem para o admin", () => {
    guiada.lista = { seletorDeModelo: false };
    const a = render(<><PlayAudioButton content="oi" autoPlayFresh={false} /><SoCompleto><b>x</b></SoCompleto></>);
    expect(a.container.innerHTML).toBe("");
    a.unmount();
    guiada.lista = null;
    const b = render(<SoCompleto><b>x</b></SoCompleto>);
    expect(b.container.innerHTML).toContain("x");
  });
});

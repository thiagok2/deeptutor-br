/** Fork (EduTrilha): professor e gestor não veem a aba Atividade do painel lateral. */
import { act, render, screen, waitFor } from "@testing-library/react";
import { useRef } from "react";
import { expect, it, vi } from "vitest";

import SessionViewerPanel, { type SessionViewerPanelHandle } from "@/components/chat/home/SessionViewerPanel";
import { initI18n } from "@/i18n/init";
import { buildSessionActivity } from "@/lib/session-activity";

vi.mock("@/components/tasks/TaskPanelSection", () => ({ default: () => null }));
initI18n("en");

function Painel({ semAtividade, onClose, alca }: {
  semAtividade: boolean; onClose: () => void; alca?: { atual: SessionViewerPanelHandle | null };
}) {
  const ref = useRef<SessionViewerPanelHandle>(null);
  if (alca) alca.atual = ref.current;
  return (
    <SessionViewerPanel ref={(h) => { ref.current = h; if (alca) alca.atual = h; }} open sessionId="s1"
      activity={buildSessionActivity([])} onClose={onClose} onAutoOpen={() => {}} semAtividade={semAtividade} />
  );
}

it("o administrador continua vendo a aba Atividade", async () => {
  render(<Painel semAtividade={false} onClose={vi.fn()} />);
  expect(await screen.findByRole("button", { name: "Activity" })).toBeTruthy();
});

it("sem atividade: nem a aba nem a tela dela, e o painel vazio se fecha", async () => {
  const onClose = vi.fn();
  render(<Painel semAtividade onClose={onClose} />);
  await waitFor(() => expect(onClose).toHaveBeenCalled());
  expect(screen.queryByRole("button", { name: "Activity" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Back to conversation" })).toBeNull();
});

it("sem atividade: uma nota aberta aparece, sem a aba Atividade ao lado", async () => {
  const onClose = vi.fn();
  const alca: { atual: SessionViewerPanelHandle | null } = { atual: null };
  render(<Painel semAtividade onClose={onClose} alca={alca} />);
  await waitFor(() => expect(alca.atual).not.toBeNull());
  act(() => alca.atual?.openMarkdownNoteTab());
  expect(await screen.findByText(/note/i)).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Activity" })).toBeNull();
});

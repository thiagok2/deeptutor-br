/**
 * Telas do login pelo EduTrilha (spec 20261208-2340-login). Se um sync com o
 * upstream apagar uma das ligações do fork, um destes falha.
 */
import { readFileSync } from "node:fs";
import path from "node:path";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import LoginPage from "@/app/(auth)/login/page";
import { DisableAccountButton } from "@/features/edutrilha/DisableAccountButton";
import { displayName } from "@/features/edutrilha/display-name";
import { filterUsersByQuery } from "@/lib/admin-users";

const auth = vi.hoisted(() => ({ login: vi.fn() }));
const api = vi.hoisted(() => ({ apiFetch: vi.fn() }));

vi.mock("@/lib/auth", () => ({
  login: auth.login,
  fetchAuthStatus: () => Promise.resolve(null),
  checkIsFirstUser: () => Promise.resolve(false),
}));
vi.mock("@/lib/api", () => ({
  apiFetch: api.apiFetch,
  apiUrl: (p: string) => p,
}));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: vi.fn() }),
  useSearchParams: () => new URLSearchParams(),
}));

describe("login", () => {
  it("pede CPF ou e-mail, sem oferecer cadastro", () => {
    render(<LoginPage />);
    expect(screen.getByLabelText("CPF or email")).toBeTruthy();
    expect(document.querySelector('a[href="/register"]')).toBeNull();
    expect(document.body.textContent).toContain("EduTrilha Tutor");
    expect(document.body.textContent).not.toContain("DeepTutor");
  });

  it("mostra o motivo da recusa", async () => {
    auth.login.mockResolvedValue({
      ok: false,
      error: "O Tutor é para professores e gestores",
    });
    render(<LoginPage />);
    fireEvent.change(screen.getByLabelText("CPF or email"), {
      target: { value: "52998224725" },
    });
    fireEvent.change(screen.getByLabelText("Password"), {
      target: { value: "x" },
    });
    fireEvent.click(screen.getByRole("button"));
    await waitFor(() =>
      expect(
        screen.getByText("O Tutor é para professores e gestores"),
      ).toBeTruthy(),
    );
  });
});

describe("conta vinculada", () => {
  const linked = {
    username: "edu_123",
    full_name: "Maria Silva",
    linked: true,
  };

  it("aparece e é encontrada pelo nome", () => {
    expect(displayName(linked)).toBe("Maria Silva");
    expect(displayName({ username: "edu_123", display_name: "Maria" })).toBe(
      "Maria",
    );
    expect(displayName({ username: "ana", full_name: "Ana Lima" })).toBe("ana");
    expect(filterUsersByQuery([linked], "maria")).toEqual([linked]);
  });

  it("pode ser desativada pelo administrador", async () => {
    api.apiFetch.mockResolvedValue({ ok: true });
    const onChange = vi.fn();
    render(
      <DisableAccountButton
        username="edu_123"
        name="Maria Silva"
        disabled={false}
        isSelf={false}
        onChange={onChange}
        onError={() => {}}
      />,
    );
    fireEvent.click(screen.getByRole("button"));
    await waitFor(() => expect(onChange).toHaveBeenCalledWith(true));
    expect(api.apiFetch).toHaveBeenCalledWith(
      "/api/auth/users/edu_123/disabled",
      expect.objectContaining({ method: "PUT", body: '{"disabled":true}' }),
    );
  });

  it("continua ligada às telas do upstream", () => {
    for (const [file, symbol] of [
      ["app/(admin)/admin/users/page.tsx", "<DisableAccountButton"],
      ["app/(admin)/admin/users/page.tsx", "Role is set in EduTrilha"],
      ["app/(utility)/profile/page.tsx", "displayName(profile)"],
      ["components/auth/ProfileLink.tsx", "displayName(status)"],
    ]) {
      const source = readFileSync(path.join(process.cwd(), file), "utf8");
      expect(source, file).toContain(symbol);
    }
  });
});

"use client";

import { useState } from "react";
import { UserCheck, UserX } from "lucide-react";
import { useTranslation } from "react-i18next";
import { apiFetch, apiUrl } from "@/lib/api";
import Tooltip from "@/shared/ui/Tooltip";

interface Props {
  username: string;
  name: string;
  disabled: boolean;
  isSelf: boolean;
  onChange: (disabled: boolean) => void;
  onError: (message: string) => void;
}

/** Desativa ou reativa uma conta. Vale no próximo pedido dela. */
export function DisableAccountButton({
  username,
  name,
  disabled,
  isSelf,
  onChange,
  onError,
}: Props) {
  const { t } = useTranslation();
  const [busy, setBusy] = useState(false);
  const label = disabled
    ? t("Reactivate {{name}}", { name })
    : t("Deactivate {{name}}", { name });

  async function toggle() {
    setBusy(true);
    onError("");
    try {
      const res = await apiFetch(
        apiUrl(`/api/auth/users/${encodeURIComponent(username)}/disabled`),
        {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ disabled: !disabled }),
        },
      );
      if (!res.ok) throw new Error();
      onChange(!disabled);
    } catch {
      onError(t("Failed to update the account"));
    } finally {
      setBusy(false);
    }
  }

  return (
    <Tooltip label={label} side="top">
      <button
        type="button"
        onClick={toggle}
        disabled={isSelf || busy}
        aria-label={label}
        className="rounded-lg p-1.5 text-[var(--muted-foreground)]
                   hover:bg-[var(--background)] hover:text-[var(--foreground)]
                   disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
      >
        {disabled ? <UserCheck size={15} /> : <UserX size={15} />}
      </button>
    </Tooltip>
  );
}

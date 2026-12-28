"use client";

import { useModules, moduleRouteAvailable } from "@/hooks/useModules";
import { useTranslation } from "react-i18next";
import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";

import { capabilityForPath } from "@/lib/capability-routes";

import { RequireCapability } from "./RequireCapability";
import { LogoutButton } from "@/components/auth/LogoutButton";

/**
 * Route-level gate: derives the required model capability from the current
 * pathname and locks the page when the user lacks it. Mounted once per authed
 * layout group, so direct-URL access to a gated feature is covered too.
 */
export default function CapabilityGate({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname() ?? "";
  const capability = capabilityForPath(pathname);
  const { modules, error, reload } = useModules();
  const { t } = useTranslation();
  // Fork (EduTrilha): se o servidor estava fora quando a página abriu, várias
  // partes (nome no topo, modo do professor, ficha) leram o login uma vez só e
  // ficaram erradas. Quando ele volta, recarrega a página uma vez.
  const falhou = useRef(false);
  if (error && !modules) falhou.current = true;
  useEffect(() => {
    if (modules && falhou.current) window.location.reload();
  }, [modules]);
  // Fork (EduTrilha): com o servidor reiniciando, a página toda some atrás
  // deste aviso; ele tenta de novo sozinho e mantém o caminho para sair.
  if (error) {
    return (
      <div role="alert" className="mx-auto mt-16 flex max-w-sm flex-col items-center gap-3 p-6 text-center text-sm text-[var(--muted-foreground)]">
        <p>{t("O servidor está reiniciando. Tentando de novo…")}</p>
        <button
          type="button"
          onClick={reload}
          className="rounded-lg border border-[var(--border)] px-4 py-2 text-[var(--foreground)] hover:bg-[var(--accent)]"
        >
          {t("Retry")}
        </button>
        <div className="w-40"><LogoutButton /></div>
      </div>
    );
  }
  if (!modules) return <div aria-busy="true">{t("Loading...")}</div>;
  if (!moduleRouteAvailable(pathname, modules)) {
    return <p className="p-6">{t("This module is not installed or is disabled.")}</p>;
  }
  return (
    <RequireCapability capability={capability}>{children}</RequireCapability>
  );
}

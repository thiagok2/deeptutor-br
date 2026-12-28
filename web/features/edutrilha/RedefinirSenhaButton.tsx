"use client";

import { useEffect, useState } from "react";
import { KeyRound, X } from "lucide-react";
import { useTranslation } from "react-i18next";
import { apiFetch, apiUrl } from "@/lib/api";
import Tooltip from "@/shared/ui/Tooltip";
import {
  SENHA_MINIMA,
  gerarSenhaProvisoria,
  mensagemDoErro,
} from "@/features/edutrilha/senha-provisoria";

interface Props {
  username: string;
  name: string;
  isSelf: boolean;
  linked: boolean;
}

/**
 * Fork (EduTrilha): o admin dá uma senha provisória a outra conta (spec 20261227-2030). A pessoa troca no primeiro acesso.
 * Não aparece na própria conta (troca pelo perfil) nem em conta ligada ao EduTrilha (troca lá).
 * A senha vive só neste estado e é zerada ao fechar.
 */
export function RedefinirSenhaButton({ username, name, isSelf, linked }: Props) {
  const { t } = useTranslation();
  const [aberta, setAberta] = useState(false);
  const [senha, setSenha] = useState("");
  const [erro, setErro] = useState("");
  const [busy, setBusy] = useState(false);
  const [feito, setFeito] = useState(false);
  const [copiado, setCopiado] = useState("");

  useEffect(() => {
    if (!aberta) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape" && !busy) fechar();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [aberta, busy]);

  if (isSelf || linked) return null;

  const label = t("Reset password for {{name}}", { name });

  function abrir() {
    setSenha(gerarSenhaProvisoria());
    setErro("");
    setFeito(false);
    setCopiado("");
    setAberta(true);
  }

  function fechar() {
    setAberta(false);
    setSenha("");
    setErro("");
    setFeito(false);
    setCopiado("");
  }

  async function copiar() {
    try {
      await navigator.clipboard.writeText(senha);
      setCopiado(t("Copied"));
    } catch {
      setCopiado(t("Select and copy the password"));
    }
  }

  async function confirmar() {
    setCopiado("");
    if (senha.length < SENHA_MINIMA) {
      setErro(mensagemDoErro("Password must be at least 8 characters"));
      return;
    }
    setBusy(true);
    setErro("");
    try {
      const res = await apiFetch(
        apiUrl(`/api/auth/users/${encodeURIComponent(username)}/password`),
        {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ new_password: senha }),
        },
      );
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        setErro(mensagemDoErro(data?.detail));
        return;
      }
      setFeito(true);
    } catch {
      setErro(mensagemDoErro(undefined));
    } finally {
      setBusy(false);
    }
  }

  const botaoSecundario =
    "rounded-lg border border-[var(--border)] px-2.5 py-1.5 text-xs text-[var(--muted-foreground)] hover:text-[var(--foreground)] disabled:opacity-40";

  return (
    <>
      <Tooltip label={label} side="top">
        <button
          type="button"
          onClick={abrir}
          aria-label={label}
          className="rounded-lg p-1.5 text-[var(--muted-foreground)]
                     hover:bg-[var(--background)] hover:text-[var(--foreground)]
                     transition-colors"
        >
          <KeyRound size={15} />
        </button>
      </Tooltip>

      {aberta && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-[var(--overlay)] px-4"
          role="dialog"
          aria-modal="true"
          aria-label={label}
          onClick={() => {
            if (!busy) fechar();
          }}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-sm rounded-2xl border border-[var(--border)] bg-[var(--card)] p-5 text-left shadow-xl"
          >
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-base font-semibold text-[var(--foreground)]">
                {feito ? t("Password reset") : t("Reset password")}
              </h2>
              <button
                type="button"
                onClick={fechar}
                disabled={busy}
                className="rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--background)] hover:text-[var(--foreground)] disabled:opacity-40"
                aria-label={t("Close")}
              >
                <X size={16} />
              </button>
            </div>

            <div className="mb-4 space-y-3 text-sm text-[var(--muted-foreground)]">
              <p>
                {feito
                  ? t("Give this password to {{name}}:", { name })
                  : t("New temporary password for {{name}}:", { name })}
              </p>

              {feito ? (
                <div className="select-all rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-2 font-mono text-base text-[var(--foreground)]">
                  {senha}
                </div>
              ) : (
                <input
                  type="text"
                  value={senha}
                  onChange={(e) => {
                    setSenha(e.target.value);
                    setErro("");
                    setCopiado("");
                  }}
                  autoComplete="off"
                  spellCheck={false}
                  disabled={busy}
                  aria-label={t("Temporary password")}
                  className="w-full rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-2 font-mono text-base text-[var(--foreground)] outline-none focus:border-[var(--primary)]"
                />
              )}

              <div className="flex items-center gap-2">
                {!feito && (
                  <button
                    type="button"
                    onClick={() => {
                      setSenha(gerarSenhaProvisoria());
                      setErro("");
                      setCopiado("");
                    }}
                    disabled={busy}
                    className={botaoSecundario}
                  >
                    {t("Generate password")}
                  </button>
                )}
                <button
                  type="button"
                  onClick={copiar}
                  disabled={busy || !senha}
                  className={botaoSecundario}
                >
                  {t("Copy")}
                </button>
                {copiado && <span className="text-xs">{copiado}</span>}
              </div>

              {(erro || (!feito && senha.length < SENHA_MINIMA)) && (
                <p className="text-xs text-red-500">
                  {erro || mensagemDoErro("Password must be at least 8 characters")}
                </p>
              )}

              <p className="text-xs">
                {t(
                  "The person signs in with this password and will be asked to create a new one on first access.",
                )}
              </p>
            </div>

            <div className="flex items-center justify-end gap-2">
              {feito ? (
                <button
                  type="button"
                  onClick={fechar}
                  autoFocus
                  className="rounded-lg bg-[var(--foreground)] px-3 py-1.5 text-sm font-medium text-[var(--background)] hover:opacity-90"
                >
                  {t("Close")}
                </button>
              ) : (
                <>
                  <button
                    type="button"
                    onClick={fechar}
                    disabled={busy}
                    className="rounded-lg px-3 py-1.5 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)] disabled:opacity-40"
                  >
                    {t("Cancel")}
                  </button>
                  <button
                    type="button"
                    onClick={confirmar}
                    disabled={busy || senha.length < SENHA_MINIMA}
                    className="rounded-lg bg-[var(--foreground)] px-3 py-1.5 text-sm font-medium text-[var(--background)] hover:opacity-90 disabled:opacity-40"
                  >
                    {busy ? t("Saving...") : t("Reset password")}
                  </button>
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}

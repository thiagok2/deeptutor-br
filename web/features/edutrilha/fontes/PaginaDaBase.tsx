"use client";

/**
 * Fork (EduTrilha): a página de um arquivo da base sem página revisada (spec 20261226-2359-fonte-em-todas-as-respostas,
 * D3). O servidor devolve o `.md` que o parceiro leu (`/api/edutrilha/fontes/<arquivo>`), só das bases que a pessoa vê;
 * a página tem a mesma cara das revisadas, com a faixa "sem revisão".
 */

import Link from "next/link";
import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import type { PaginaDaFonte } from "./fontes";
import { PaginaDaFonteView } from "./PaginaDaFonteView";

type Estado = { tipo: "carregando" } | { tipo: "ok"; pagina: PaginaDaFonte } | { tipo: "erro"; mensagem: string };

export function mensagemDoErro(status: number): string {
  if (status === 404) return "Não encontramos esta fonte nas bases que você pode ver.";
  if (status === 409) return "Há mais de um arquivo com este nome; não dá para saber qual abrir.";
  return "A fonte não abriu agora. Tente de novo em instantes.";
}

export function PaginaDaBase({ arquivo }: { arquivo: string }) {
  const [estado, setEstado] = useState<Estado>({ tipo: "carregando" });
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl(`/api/edutrilha/fontes/${encodeURIComponent(arquivo)}`));
        if (!vivo) return;
        if (r.ok) setEstado({ tipo: "ok", pagina: (await r.json()) as PaginaDaFonte });
        else setEstado({ tipo: "erro", mensagem: mensagemDoErro(r.status) });
      } catch {
        if (vivo) setEstado({ tipo: "erro", mensagem: mensagemDoErro(0) });
      }
    })();
    return () => {
      vivo = false;
    };
  }, [arquivo]);

  if (estado.tipo === "ok") return <PaginaDaFonteView pagina={estado.pagina} />;
  return (
    <main className="mx-auto max-w-[680px] px-6 py-16 text-center">
      <p className="text-[13px] text-[var(--muted-foreground)]">
        Fonte <code className="rounded bg-[var(--muted)] px-1 py-0.5 text-[12px]">{arquivo}</code>
      </p>
      <p role={estado.tipo === "erro" ? "alert" : "status"} className="mt-3 text-[15px] text-[var(--foreground)]">
        {estado.tipo === "carregando" ? "Abrindo a fonte…" : estado.mensagem}
      </p>
      {estado.tipo === "erro" ? (
        <Link href="/chat" prefetch={false} className="mt-6 inline-block text-[13.5px] font-medium text-[#1e3a8a] underline underline-offset-2">
          Voltar à conversa
        </Link>
      ) : null}
    </main>
  );
}

"use client";

/**
 * fork (EduTrilha): o link "EduTrilha ↗" do rodapé, que entra já logado
 * (specs/20261223-0815-rodape-e-sobre, requisito 2).
 *
 * A aba abre na hora do clique (senão o navegador a bloqueia, porque o pedido ao servidor vem depois) e vai para o
 * endereço que o servidor devolver: com bilhete de 60 s para conta vinculada, ou o EduTrilha de sempre. Sem
 * JavaScript ou sem resposta, vale o `href` de sempre.
 */

import type { ReactNode } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

export const EDUTRILHA_URL = process.env.NEXT_PUBLIC_EDUTRILHA_URL || "https://edutrilha.com.br/";

export async function enderecoDeEntrada(): Promise<string> {
  try {
    const resposta = await apiFetch(apiUrl("/api/edutrilha/entrada"), { method: "POST" });
    if (!resposta.ok) return EDUTRILHA_URL;
    const { url } = (await resposta.json()) as { url?: string };
    return url || EDUTRILHA_URL;
  } catch {
    return EDUTRILHA_URL;
  }
}

export function LinkDoEduTrilha({ className, children }: { className?: string; children: ReactNode }) {
  return (
    <a
      href={EDUTRILHA_URL}
      target="_blank"
      rel="noopener noreferrer"
      title="Abrir o EduTrilha: turmas, trilhas e acompanhamento dos seus alunos"
      className={className}
      onClick={(evento) => {
        if (evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.button !== 0) return;
        evento.preventDefault();
        const aba = window.open("about:blank", "_blank");
        if (!aba) {
          window.open(EDUTRILHA_URL, "_blank", "noopener,noreferrer");
          return;
        }
        aba.opener = null;
        void enderecoDeEntrada().then((url) => {
          aba.location.href = url;
        });
      }}
    >
      {children}
    </a>
  );
}

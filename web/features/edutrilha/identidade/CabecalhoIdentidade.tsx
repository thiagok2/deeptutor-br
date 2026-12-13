"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { fetchAuthStatus } from "@/lib/auth";
import { ROTULO_PERFIL, useFicha } from "./useFicha";

/**
 * Fork (EduTrilha): nome · perfil · escola, discreto, no alto da página (fica visível com o
 * menu recolhido). Clicar abre a página-resumo da ficha. Só aparece para conta vinculada ao
 * EduTrilha; sem ficha mostra apenas nome e perfil.
 */
export function CabecalhoIdentidade() {
  const [quem, setQuem] = useState<{ nome: string; perfil: string } | null>(null);
  useEffect(() => {
    let vivo = true;
    void fetchAuthStatus().then((s) => {
      if (vivo && s?.perfil) setQuem({ nome: s.display_name || s.username || "", perfil: s.perfil });
    });
    return () => {
      vivo = false;
    };
  }, []);
  const ficha = useFicha(undefined, quem !== null);
  if (!quem || !quem.nome) return null;
  const escolas = (ficha?.ficha?.escolas ?? []).map((e) => e.nome).filter(Boolean).join(" / ");
  const partes = [quem.nome, ROTULO_PERFIL[quem.perfil] ?? "Docente", escolas].filter(Boolean);
  return (
    <div className="relative flex items-center justify-end px-4 pt-1.5 text-[12px] text-[var(--muted-foreground)]">
      <span
        aria-hidden="true"
        className="pointer-events-none absolute left-1/2 top-1 -translate-x-1/2 select-none text-[13px] font-semibold uppercase tracking-[0.32em] text-[#1e3a8a] dark:text-[#93b4ff]"
      >
        EduTrilha
      </span>
      <Link
        href="/ficha"
        prefetch={false}
        title="Ver meu resumo"
        className="max-w-full truncate rounded px-1.5 py-0.5 hover:bg-[var(--muted)] hover:text-[var(--foreground)]"
      >
        {partes.join(" · ")}
      </Link>
    </div>
  );
}

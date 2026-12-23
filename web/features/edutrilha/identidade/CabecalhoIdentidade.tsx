"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { fetchAuthStatus } from "@/lib/auth";
import { EduTrilhaMark } from "../brand/EduTrilhaMark";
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
      // Administrador vendo como alguém: o nome é o da pessoa vista, como o resto da linha (ver_como).
      if (vivo && s?.perfil) setQuem({ nome: s.ver_como?.nome || s.display_name || s.username || "", perfil: s.perfil });
    });
    return () => {
      vivo = false;
    };
  }, []);
  const ficha = useFicha(undefined, quem !== null);
  if (!quem || !quem.nome) return null;
  const escolas = (ficha?.ficha?.escolas ?? []).map((e) => e.nome).filter(Boolean).join(" / ");
  // Só o primeiro nome: o nome inteiro tomava a linha no celular.
  const primeiroNome = quem.nome.trim().split(/\s+/)[0] ?? quem.nome;
  const partes = [primeiroNome, ROTULO_PERFIL[quem.perfil] ?? "Docente", escolas].filter(Boolean);
  return (
    <div className="relative flex min-h-[44px] items-center justify-end px-4 text-[12px] text-[var(--muted-foreground)]">
      <span
        aria-hidden="true"
        className="pointer-events-none absolute left-1/2 top-1/2 flex -translate-x-1/2 -translate-y-1/2 select-none items-center gap-2.5 max-md:hidden"
      >
        <EduTrilhaMark size={30} className="drop-shadow-sm" />
        <span className="text-[22px] font-black uppercase leading-none tracking-[0.22em] text-[#1e3a8a] dark:text-[#93b4ff]">
          EduTrilha
        </span>
      </span>
      <Link
        href="/ficha"
        prefetch={false}
        title={`${partes.join(" · ")} — ver meu resumo`}
        // No computador o logo fica no centro: a linha para antes dele e o resto vai no título.
        className="max-w-full truncate rounded md:max-w-[calc(50%-128px)] px-1.5 py-0.5 hover:bg-[var(--muted)] hover:text-[var(--foreground)]"
      >
        {partes.join(" · ")}
      </Link>
    </div>
  );
}

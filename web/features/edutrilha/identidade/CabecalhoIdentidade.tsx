"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { fetchAuthStatus } from "@/lib/auth";
import { EduTrilhaMark } from "../brand/EduTrilhaMark";
import { ROTULO_PERFIL, useFicha } from "./useFicha";

/**
 * Fork (EduTrilha): só o primeiro nome, discreto, no alto da página (fica visível com o menu
 * recolhido). Clicar abre um quadro com função e escola, e dali a página-resumo da ficha: a linha
 * "nome · função · escolas" ficava longa demais (pedido de 23/12). Só aparece para conta vinculada
 * ao EduTrilha; sem ficha o quadro mostra apenas nome e função.
 */
export function CabecalhoIdentidade() {
  const [quem, setQuem] = useState<{ nome: string; perfil: string } | null>(null);
  const [aberto, setAberto] = useState(false);
  const router = useRouter();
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
  const escolas = (ficha?.ficha?.escolas ?? []).map((e) => e.nome).filter(Boolean);
  // Só o primeiro nome: o nome inteiro tomava a linha no celular.
  const primeiroNome = quem.nome.trim().split(/\s+/)[0] ?? quem.nome;
  const funcao = ROTULO_PERFIL[quem.perfil] ?? "Docente";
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
      <button
        type="button"
        aria-haspopup="dialog"
        aria-label={`${primeiroNome}: ver função e escola`}
        onClick={() => setAberto(true)}
        className="max-w-full truncate rounded px-1.5 py-0.5 hover:bg-[var(--muted)] hover:text-[var(--foreground)]"
      >
        {primeiroNome}
      </button>
      <ConfirmDialog
        open={aberto}
        title={quem.nome.trim()}
        confirmLabel="Ver meu resumo"
        cancelLabel="Fechar"
        onConfirm={() => {
          setAberto(false);
          router.push("/ficha");
        }}
        onCancel={() => setAberto(false)}
      >
        <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1.5 text-[13px]">
          <dt className="text-[var(--muted-foreground)]">Função</dt>
          <dd className="text-[var(--foreground)]">{funcao}</dd>
          {escolas.length ? (
            <>
              <dt className="text-[var(--muted-foreground)]">{escolas.length > 1 ? "Escolas" : "Escola"}</dt>
              <dd className="text-[var(--foreground)]">
                {escolas.map((e) => (
                  <span key={e} className="block">
                    {e}
                  </span>
                ))}
              </dd>
            </>
          ) : null}
        </dl>
      </ConfirmDialog>
    </div>
  );
}

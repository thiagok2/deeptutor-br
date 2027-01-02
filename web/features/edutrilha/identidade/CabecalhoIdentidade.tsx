"use client";

import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { fetchAuthStatus } from "@/lib/auth";
import { EduTrilhaMark } from "../brand/EduTrilhaMark";
import { CaminhoDeVolta } from "./CaminhoDeVolta";
import { acompanharLogo } from "./logoNoFim";
import { ROTULO_PERFIL, useFicha } from "./useFicha";

/**
 * Fork (EduTrilha): só o primeiro nome, discreto, no alto da página (fica visível com o menu
 * recolhido). Clicar abre um quadro com função e escola, e dali a página-resumo da ficha: a linha
 * "nome · função · escolas" ficava longa demais (pedido de 23/12). Só aparece para conta vinculada
 * ao EduTrilha; sem ficha o quadro mostra apenas nome e função. No celular não aparece: o logo já está na barra
 * do menu (pedido de 24/12).
 *
 * Devolve o logo e o nome soltos (fragmento): no computador eles entram na mesma linha da barra "Chat / título"
 * (AppShell, .et-topo-linha no theme.css), o logo no meio e o nome na ponta direita. Com um nome de página grande, o
 * logo vai para o fim da linha (logoNoFim.ts, pedido de 02/01).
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
  const logoRef = useRef<HTMLSpanElement>(null);
  const temLogo = Boolean(quem?.nome);
  useEffect(() => (temLogo && logoRef.current ? acompanharLogo(logoRef.current) : undefined), [temLogo]);
  // O caminho de volta ao início vale para toda conta, inclusive o administrador sem ficha (pedido de 29/12).
  if (!quem || !quem.nome) return <CaminhoDeVolta />;
  const escolas = (ficha?.ficha?.escolas ?? []).map((e) => e.nome).filter(Boolean);
  // Só o primeiro nome: o nome inteiro tomava a linha no celular.
  const primeiroNome = quem.nome.trim().split(/\s+/)[0] ?? quem.nome;
  const funcao = ROTULO_PERFIL[quem.perfil] ?? "Docente";
  return (
    <>
      <CaminhoDeVolta />
      <span ref={logoRef} aria-hidden="true" className="et-topo-logo pointer-events-none select-none items-center gap-2 max-md:hidden">
        <EduTrilhaMark size={20} className="et-topo-logo-marca drop-shadow-sm" />
        <span className="et-topo-logo-nome text-[19px] font-black uppercase leading-none tracking-[0.22em] text-[#1e3a8a] dark:text-[#93b4ff]">
          EduTrilha
        </span>
      </span>
      <button
        type="button"
        aria-haspopup="dialog"
        aria-label={`${primeiroNome}: ver função e escola`}
        onClick={() => setAberto(true)}
        className="et-topo-nome max-w-[160px] shrink-0 truncate rounded px-1.5 py-0.5 text-[12.5px] text-[var(--muted-foreground)] hover:bg-[var(--muted)] hover:text-[var(--foreground)] max-md:hidden"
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
    </>
  );
}

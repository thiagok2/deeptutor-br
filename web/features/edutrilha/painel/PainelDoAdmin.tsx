"use client";

/**
 * fork (EduTrilha): o Painel do administrador (specs/20261226-2200-painel-do-administrador, D5).
 * Números do uso do Tutor e as ações que só o administrador tem. O que aparece vem de `itens.ts`.
 */

import { Eye, Shield } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { SORTEIOS, sortearVerComo } from "../acoesDoVerComo";
import { PAINEL_DA_PAGINA } from "../brand/painel";
import { ProtegeRotaDeAdmin } from "../SoAdmin";
import { ACOES, destinoDaAcao, WIDGETS, type Acao, type Contagens, type Widget } from "./itens";
import { UsoPorAno, type UsoPorAnoDados } from "./UsoPorAno";

export interface DadosDoPainel {
  numeros: Record<string, Contagens> & { uso_por_ano?: UsoPorAnoDados | null };
  parceiros_existentes: string[];
}

/** Os dados do Painel; `null` enquanto carrega, `false` se o servidor não respondeu. */
export function useDadosDoPainel(): DadosDoPainel | null | false {
  const [dados, setDados] = useState<DadosDoPainel | null | false>(null);
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl("/api/edutrilha/painel"), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as DadosDoPainel) : false;
        if (vivo) setDados(corpo);
      } catch {
        if (vivo) setDados(false);
      }
    })();
    return () => {
      vivo = false;
    };
  }, []);
  return dados;
}

function QuadroDoNumero({ widget, contagens, carregando }: { widget: Widget; contagens: Contagens | undefined; carregando: boolean }) {
  const Icone = widget.icone;
  const lido = contagens ?? null;
  const principal = lido ? widget.principal(lido) : null;
  const detalhe = lido && widget.detalhe ? widget.detalhe(lido) : "";
  return (
    <section
      aria-label={widget.rotulo}
      className="flex min-h-[132px] flex-col gap-1.5 rounded-2xl border border-[#dbe6fb] bg-gradient-to-br from-white to-[#eef4ff] px-5 py-4 text-[#1e3a8a] shadow-[0_8px_24px_-18px_rgba(30,58,138,0.35)] dark:border-[#1e3a8a]/40 dark:from-[#1e3a8a]/25 dark:to-[#1e3a8a]/10 dark:text-[#dbe6ff]"
    >
      <span className="flex items-center gap-2 text-[13px] font-medium text-[#3b5590] dark:text-[#bfd3ff]">
        <Icone size={17} strokeWidth={1.9} aria-hidden="true" />
        {widget.rotulo}
      </span>
      <span className="text-[38px] font-bold leading-tight tabular-nums text-[#1e3a8a] dark:text-white">
        {carregando ? "…" : principal === null || principal === undefined ? "—" : principal.toLocaleString("pt-BR")}
      </span>
      {detalhe ? <span className="text-[12px] leading-snug text-[var(--muted-foreground)]">{detalhe}</span> : null}
    </section>
  );
}

function CartaoDaAcao({ acao, destino }: { acao: Acao; destino: string | null }) {
  const Icone = acao.icone;
  const conteudo = (
    <>
      <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/40 dark:text-[#bfd3ff]">
        <Icone size={28} strokeWidth={1.8} aria-hidden="true" />
      </span>
      <span className="flex min-w-0 flex-col gap-1">
        <span className="text-[17px] font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">
          {acao.rotulo}
          {destino === null ? (
            <span className="ml-2 rounded-full bg-[var(--muted)] px-2 py-0.5 align-middle text-[11px] font-medium text-[var(--muted-foreground)]">
              em breve
            </span>
          ) : null}
        </span>
        <span className="text-[13.5px] leading-snug text-[var(--muted-foreground)]">{acao.explicacao}</span>
      </span>
    </>
  );
  const classe =
    "flex min-h-[120px] items-center gap-4 rounded-2xl border-2 border-[#2563eb]/15 bg-gradient-to-br from-white to-[#f1f6ff] px-6 py-5 text-left dark:from-[#1e3a8a]/30 dark:to-[#1e3a8a]/10";
  if (destino === null) {
    return (
      <div aria-disabled="true" className={`${classe} cursor-not-allowed opacity-60`}>
        {conteudo}
      </div>
    );
  }
  return (
    <Link href={destino} prefetch={false} className={`${classe} transition hover:-translate-y-0.5 hover:border-[#2563eb]/60 hover:shadow-[0_12px_30px_-14px_rgba(37,99,235,0.6)]`}>
      {conteudo}
    </Link>
  );
}


const BOTAO_PEQUENO =
  "inline-flex items-center gap-1.5 rounded-full border border-[#2563eb]/30 bg-[#eff4ff] px-3.5 py-2 text-[13px] font-medium text-[#1e3a8a] transition hover:bg-[#dbe6ff] dark:bg-[#1e3a8a]/20 dark:text-[#bfd3ff]";

export function PainelDoAdmin() {
  const dados = useDadosDoPainel();
  const [erro, setErro] = useState<string | null>(null);
  const carregando = dados === null;
  const numeros = dados ? dados.numeros : {};
  const existentes = dados ? dados.parceiros_existentes : [];
  return (
    <ProtegeRotaDeAdmin>
      <div className="h-full overflow-y-auto">
        <div className={`mx-auto max-w-7xl ${PAINEL_DA_PAGINA}`}>
          <h1 className="text-2xl font-bold text-[#1e3a8a] dark:text-[#bfd3ff]">Painel</h1>
          <p className="mt-1 text-[14px] text-[var(--muted-foreground)]">Como o EduTrilha Tutor está sendo usado e o que você pode fazer.</p>
          {dados === false ? (
            <p role="alert" className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">
              Os números não chegaram agora. As ações continuam disponíveis.
            </p>
          ) : null}
          <div className="mt-6 grid grid-cols-2 gap-4 lg:grid-cols-5">
            {WIDGETS.map((w) => (
              <QuadroDoNumero key={w.chave} widget={w} contagens={numeros[w.chave]} carregando={carregando} />
            ))}
          </div>
          <UsoPorAno uso={dados ? dados.numeros.uso_por_ano : null} carregando={carregando} />
          <div className="mt-8 grid grid-cols-1 gap-4 md:grid-cols-3">
            {ACOES.map((a) => (
              <CartaoDaAcao key={a.rotulo} acao={a} destino={carregando && a.parceiro ? null : destinoDaAcao(a, existentes)} />
            ))}
          </div>
          <div className="mt-6 flex flex-wrap items-center gap-2.5">
            {SORTEIOS.map(({ grupo, rotulo }) => (
              <button key={grupo} type="button" className={BOTAO_PEQUENO} onClick={() => void sortearVerComo(grupo).then(setErro)}>
                <Eye size={13} aria-hidden="true" />
                {rotulo}
              </button>
            ))}
            <Link href="/admin/users" prefetch={false} className={BOTAO_PEQUENO}>
              <Shield size={13} aria-hidden="true" />
              Administração
            </Link>
          </div>
          {erro ? (
            <p role="alert" className="mt-3 text-[12.5px] text-red-600">
              {erro}
            </p>
          ) : null}
        </div>
      </div>
    </ProtegeRotaDeAdmin>
  );
}

"use client";

/**
 * fork (EduTrilha): o Painel do administrador (specs/20261226-2200-painel-do-administrador, D5).
 * Números do uso do Tutor e as ações que só o administrador tem. O que aparece vem de `itens.ts`.
 */

import Link from "next/link";
import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { CabecalhoDaPagina } from "../brand/CabecalhoDaPagina";
import { PAINEL_DA_PAGINA } from "../brand/painel";
import {
  CARTAO_ATIVO,
  CARTAO_COMPACTO,
  CARTAO_FECHADO,
  DETALHE_DO_QUADRO,
  EXPLICACAO,
  ICONE_DO_CARTAO,
  LINK_QUE_COBRE,
  NUMERO_DO_QUADRO,
  QUADRO_CLICAVEL,
  QUADRO_DO_NUMERO,
  QUADRO_EM_DESTAQUE,
  ROTULO_DO_QUADRO,
  TITULO_DO_CARTAO,
  GRADE_DE_2,
  GRADE_DE_NUMEROS_6,
} from "../brand/tela";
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
    <section aria-label={widget.rotulo} className={`${QUADRO_DO_NUMERO} ${widget.destino ? QUADRO_CLICAVEL : ""} ${!widget.destaque ? "" : principal ? QUADRO_EM_DESTAQUE : "et-quadro-destaque"}`}>
      {widget.destino ? (
        <Link href={widget.destino} prefetch={false} aria-label={`Abrir ${widget.rotulo}`} className={LINK_QUE_COBRE} />
      ) : null}
      <span className={ROTULO_DO_QUADRO}>
        <Icone size={16} strokeWidth={1.9} className="shrink-0" aria-hidden="true" />
        {widget.rotulo}
      </span>
      <span className={NUMERO_DO_QUADRO}>
        {carregando ? "…" : principal === null || principal === undefined ? "—" : principal.toLocaleString("pt-BR")}
      </span>
      {detalhe ? <span className={DETALHE_DO_QUADRO}>{detalhe}</span> : null}
    </section>
  );
}

function CartaoDaAcao({ acao, destino }: { acao: Acao; destino: string | null }) {
  const Icone = acao.icone;
  const conteudo = (
    <>
      <span className={ICONE_DO_CARTAO}>
        <Icone size={20} strokeWidth={1.8} aria-hidden="true" />
      </span>
      <span className="flex min-w-0 flex-col gap-0.5">
        <span className={TITULO_DO_CARTAO}>
          {acao.rotulo}
          {destino === null ? (
            <span className="ml-2 rounded-full bg-[var(--muted)] px-2 py-0.5 align-middle text-[11px] font-medium text-[var(--muted-foreground)]">
              em breve
            </span>
          ) : null}
        </span>
        <span className={`${EXPLICACAO} line-clamp-2`}>{acao.explicacao}</span>
      </span>
    </>
  );
  if (destino === null) {
    return (
      <div aria-disabled="true" className={`${CARTAO_COMPACTO} ${CARTAO_FECHADO}`}>
        {conteudo}
      </div>
    );
  }
  return (
    <Link href={destino} prefetch={false} className={`${CARTAO_COMPACTO} ${CARTAO_ATIVO}`}>
      {conteudo}
    </Link>
  );
}


export function PainelDoAdmin() {
  const dados = useDadosDoPainel();
  const carregando = dados === null;
  const numeros = dados ? dados.numeros : {};
  const existentes = dados ? dados.parceiros_existentes : [];
  return (
    <ProtegeRotaDeAdmin>
      <div className="h-full overflow-y-auto">
        <div className={`mx-auto max-w-7xl ${PAINEL_DA_PAGINA}`}>
          <CabecalhoDaPagina titulo="Painel" />
          <p className={`mt-1 ${EXPLICACAO}`}>Como o EduTrilha Tutor está sendo usado e o que você pode fazer.</p>
          {dados === false ? (
            <p role="alert" className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">
              Os números não chegaram agora. As ações continuam disponíveis.
            </p>
          ) : null}
          <div className={`mt-4 lg:mt-5 ${GRADE_DE_NUMEROS_6}`}>
            {WIDGETS.map((w) => (
              <QuadroDoNumero key={w.chave} widget={w} contagens={numeros[w.fonte ?? w.chave]} carregando={carregando} />
            ))}
          </div>
          <UsoPorAno uso={dados ? dados.numeros.uso_por_ano : null} carregando={carregando} />
          <div className={`mt-5 ${GRADE_DE_2}`}>
            {ACOES.map((a) => (
              <CartaoDaAcao key={a.rotulo} acao={a} destino={carregando && a.parceiro ? null : destinoDaAcao(a, existentes)} />
            ))}
          </div>
        </div>
      </div>
    </ProtegeRotaDeAdmin>
  );
}

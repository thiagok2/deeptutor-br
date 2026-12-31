"use client";

/**
 * fork (EduTrilha): o Painel do gestor, da rede ou da escola (specs/20261226-2350-painel-do-gestor, D6).
 * Totais dos últimos 7 dias do alcance (rede ou escola) e do geral, e as ações que o perfil pode usar.
 * Só totais: a rota nunca manda nome nem número de uma pessoa.
 */

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Info, Landmark, School, X } from "lucide-react";
import { useEffect, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { CabecalhoDaPagina, Etiqueta } from "../brand/CabecalhoDaPagina";
import { Dica } from "../brand/Dica";
import { PAINEL_DA_PAGINA } from "../brand/painel";
import {
  CARTAO_ATIVO,
  CARTAO_COMPACTO,
  DETALHE_DO_QUADRO,
  EXPLICACAO,
  ICONE_DO_CARTAO,
  LINK_QUE_COBRE,
  NUMERO_DO_QUADRO,
  QUADRO_CLICAVEL,
  QUADRO_DO_NUMERO,
  ROTULO_DO_QUADRO,
  TITULO_DO_CARTAO,
  GRADE_DE_2,
  GRADE_DE_3,
  GRADE_DE_NUMEROS_4,
} from "../brand/tela";
import { definirModoDoGestor } from "../gestor/meuParceiro";
import { abrirNormas } from "../papel/Normas";
import { usePapel } from "../papel/usePapel";
import { TELA_DO_CHAT, TELA_DO_PAINEL_DO_PROFESSOR } from "./inicio";
import { UsoPorAno } from "./UsoPorAno";
import {
  acoesVisiveis,
  FERRAMENTAS_DO_GESTOR,
  TELA_DA_ACAO,
  ROTULO_DO_TODO,
  WIDGETS_DO_GESTOR,
  type AcaoDoGestor,
  type AcoesPermitidas,
  type AlcanceDoGestor,
  type TotaisDoUso,
  type WidgetDoGestor,
} from "./itens";

export interface DadosDoPainelDoGestor {
  dias: number;
  alcance: AlcanceDoGestor | null;
  geral: TotaisDoUso | null;
  acoes: AcoesPermitidas;
}

/** Os dados do Painel; `null` enquanto carrega, `false` se o servidor não respondeu (ou não é gestor). */
export function useDadosDoPainelDoGestor(): DadosDoPainelDoGestor | null | false {
  const [dados, setDados] = useState<DadosDoPainelDoGestor | null | false>(null);
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl("/api/edutrilha/painel/gestor"), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as DadosDoPainelDoGestor) : false;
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

/** O número na tela: "…" carregando, "—" sem dado, "≈" na frente quando alguma conta não pôde ser lida. */
export function mostrar(totais: TotaisDoUso | null | undefined, widget: WidgetDoGestor, carregando: boolean): string {
  if (carregando) return "…";
  if (!totais) return "—";
  const v = totais[widget.chave];
  if (typeof v !== "number") return "—";
  return `${totais.parcial ? "≈ " : ""}${widget.formato(v)}`;
}

function QuadroDoGestor({
  widget,
  alcance,
  geral,
  carregando,
  onInfo,
  destino,
}: {
  widget: WidgetDoGestor;
  alcance: TotaisDoUso | null | undefined;
  geral: TotaisDoUso | null | undefined;
  carregando: boolean;
  onInfo: () => void;
  /** A tela de quem usou (Equipe e cota), quando o gestor pode abri-la. */
  destino?: string;
}) {
  const Icone = widget.icone;
  return (
    <section aria-label={widget.rotulo} className={`${QUADRO_DO_NUMERO} ${destino ? QUADRO_CLICAVEL : ""}`}>
      {destino ? <Link href={destino} prefetch={false} aria-label={`Abrir ${widget.rotulo} na Equipe e cota`} className={LINK_QUE_COBRE} /> : null}
      <span className={`${ROTULO_DO_QUADRO} pr-8`}>
        <Icone size={16} strokeWidth={1.9} aria-hidden="true" />
        {widget.rotulo}
      </span>
      <button
        type="button"
        onClick={onInfo}
        aria-label={`O que é ${widget.rotulo}`}
        className="absolute right-2 top-2 z-10 rounded-full p-1.5 text-[#64748b] transition hover:bg-[#2563eb]/10 hover:text-[#1e3a8a] dark:text-[#bfd3ff]"
      >
        <Info size={16} strokeWidth={2} aria-hidden="true" />
      </button>
      <span className={NUMERO_DO_QUADRO}>{mostrar(alcance, widget, carregando)}</span>
      <span className={DETALHE_DO_QUADRO}>
        {ROTULO_DO_TODO}: {mostrar(geral, widget, carregando)}
      </span>
    </section>
  );
}

/** O modal do botão de informação: o que o número conta, o recorte e a comparação com todo o Tutor. */
function DetalheDoQuadro({
  widget,
  alcance,
  geral,
  dias,
  onFechar,
}: {
  widget: WidgetDoGestor;
  alcance: AlcanceDoGestor | null | undefined;
  geral: TotaisDoUso | null | undefined;
  dias: number;
  onFechar: () => void;
}) {
  useEffect(() => {
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") onFechar();
    };
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [onFechar]);
  const onde = alcance?.nome ? (alcance.tipo === "escola" ? `a escola ${alcance.nome}` : alcance.nome) : "sua rede";
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[var(--overlay)] px-4"
      role="dialog"
      aria-modal="true"
      aria-label={widget.rotulo}
      onClick={onFechar}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-md rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-xl"
      >
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">{widget.rotulo}</h2>
          <button
            type="button"
            onClick={onFechar}
            aria-label="Fechar"
            className="rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--background)] hover:text-[var(--foreground)]"
          >
            <X size={18} />
          </button>
        </div>
        <p className="text-[14px] leading-relaxed text-[var(--foreground)]">{widget.explicacao}</p>
        <dl className="mt-4 grid grid-cols-[1fr_auto] gap-x-4 gap-y-2 rounded-xl bg-[var(--background)] p-4 text-[14px]">
          <dt className="text-[var(--muted-foreground)]">{onde}</dt>
          <dd className="text-right font-semibold tabular-nums">{mostrar(alcance, widget, false)}</dd>
          <dt className="text-[var(--muted-foreground)]">Todo o Tutor (todas as redes)</dt>
          <dd className="text-right font-semibold tabular-nums">{mostrar(geral, widget, false)}</dd>
        </dl>
        <p className="mt-3 text-[12.5px] leading-snug text-[var(--muted-foreground)]">
          Últimos {dias} dias. &ldquo;Todo o Tutor&rdquo; soma todas as contas de professores e gestores, de todas as redes,
          para você comparar. Só totais: nenhum nome aparece aqui.
          {alcance?.parcial || geral?.parcial ? " O sinal ≈ indica que o uso de alguma conta não pôde ser lido agora." : ""}
        </p>
      </div>
    </div>
  );
}

/**
 * O cartão de uma ação, compacto (spec 20261231-1253, D5): ícone, título e uma linha. Os exemplos e a frase inteira do
 * aviso ficam na dica do "i", irmã do botão (botão dentro de botão não é HTML válido); o aviso curto fica à vista.
 */
function CartaoDoGestor({ acao, onClick }: { acao: AcaoDoGestor; onClick: () => void }) {
  const Icone = acao.icone;
  const temDica = Boolean(acao.exemplos?.length || acao.aviso);
  return (
    <div className="relative h-full">
      <button type="button" onClick={onClick} className={`${CARTAO_COMPACTO} ${CARTAO_ATIVO} ${temDica ? "pr-10" : ""}`}>
        <span className={ICONE_DO_CARTAO}>
          <Icone size={20} strokeWidth={1.8} aria-hidden="true" />
        </span>
        <span className="flex min-w-0 flex-col gap-0.5">
          <span className={TITULO_DO_CARTAO}>{acao.rotulo}</span>
          <span className={`${EXPLICACAO} line-clamp-2`}>{acao.explicacao}</span>
          {acao.avisoCurto ? (
            <span role="note" className="text-[12px] font-medium text-amber-700 dark:text-amber-300">
              {acao.avisoCurto}
            </span>
          ) : null}
        </span>
      </button>
      {temDica ? (
        <Dica rotulo={`Mais sobre ${acao.rotulo}`} className="absolute right-2 top-2">
          {acao.aviso ? <p className="mb-2 font-medium text-amber-700 dark:text-amber-300">{acao.aviso}</p> : null}
          {acao.exemplos?.length ? (
            <>
              <p className="mb-1 font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">Exemplos</p>
              <ul aria-label={`Exemplos de ${acao.rotulo}`} className="list-disc space-y-0.5 pl-4">
                {acao.exemplos.map((e) => (
                  <li key={e} className="first-letter:uppercase">
                    {e}
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </Dica>
      ) : null}
    </div>
  );
}

function nomeDoAlcance(alcance: AlcanceDoGestor | null | undefined): string {
  if (!alcance?.nome) return "Sua rede";
  return alcance.tipo === "escola" ? `Escola: ${alcance.nome}` : alcance.nome;
}

function linhaDoAlcance(alcance: AlcanceDoGestor | null | undefined): string {
  if (!alcance) return "";
  const partes = [`${alcance.professores.toLocaleString("pt-BR")} professores com conta`];
  if (typeof alcance.turmas === "number") partes.push(`${alcance.turmas.toLocaleString("pt-BR")} turmas`);
  partes.push(`${alcance.cadastrados.toLocaleString("pt-BR")} contas no total`);
  return partes.join(" · ");
}

export function PainelDoGestor() {
  const router = useRouter();
  const dados = useDadosDoPainelDoGestor();
  const carregando = dados === null;
  const alcance = dados ? dados.alcance : null;
  const geral = dados ? dados.geral : null;
  const dias = dados ? dados.dias : 7;
  const [detalhe, setDetalhe] = useState<WidgetDoGestor | null>(null);
  const IconeDoAlcance = alcance?.tipo === "escola" ? School : Landmark;
  const acoes = acoesVisiveis(dados ? dados.acoes : null);
  const papel = usePapel();

  // No modo professor, o painel do gestor é o do professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D6).
  useEffect(() => {
    if (!papel.carregando && papel.modoProfessor) router.replace(TELA_DO_PAINEL_DO_PROFESSOR);
  }, [papel.carregando, papel.modoProfessor, router]);

  const agir = (acao: AcaoDoGestor) => {
    const tela = TELA_DA_ACAO[acao.chave];
    if (tela) return router.push(tela); // livros, leitura, escrita e equipe abrem a tela delas, sem trocar de modo
    if (acao.chave === "professor") {
      definirModoDoGestor("professor");
      return router.push(TELA_DO_PAINEL_DO_PROFESSOR); // trocar de modo leva ao início do novo modo (D6)
    }
    if (acao.chave === "normas") abrirNormas();
    else definirModoDoGestor("gestor");
    router.push(TELA_DO_CHAT);
  };

  return (
    <div className="h-full overflow-y-auto">
      <div className={`mx-auto max-w-6xl ${PAINEL_DA_PAGINA}`}>
        <CabecalhoDaPagina
          titulo="Painel"
          etiquetas={
            <>
              <Etiqueta destaque icone={<IconeDoAlcance size={14} strokeWidth={1.9} aria-hidden="true" />}>
                {nomeDoAlcance(alcance)}
              </Etiqueta>
              <Etiqueta>últimos {dias} dias</Etiqueta>
            </>
          }
        />
        {dados === false ? (
          <p role="alert" className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">
            Os números não chegaram agora. As conversas continuam disponíveis.
          </p>
        ) : null}
        {/* Ferramentas logo no começo do painel (pedido de 29/12, na conferência da spec 20261229-0144). */}
        <div data-testid="ferramentas-do-gestor" className={`mt-4 lg:mt-5 ${GRADE_DE_3}`}>
          {acoes.filter((a) => FERRAMENTAS_DO_GESTOR.has(a.chave)).map((a) => (
            <CartaoDoGestor key={a.chave} acao={a} onClick={() => agir(a)} />
          ))}
        </div>
        <div className={`mt-3 lg:mt-4 ${GRADE_DE_NUMEROS_4}`}>
          {WIDGETS_DO_GESTOR.map((w) => (
            <QuadroDoGestor
              key={w.chave}
              widget={w}
              alcance={alcance}
              geral={geral}
              carregando={carregando}
              onInfo={() => setDetalhe(w)}
              destino={dados && dados.acoes?.equipe ? TELA_DA_ACAO.equipe : undefined}
            />
          ))}
        </div>
        {linhaDoAlcance(alcance) ? (
          <p className="mt-2 text-[12.5px] text-[var(--muted-foreground)]">{linhaDoAlcance(alcance)}</p>
        ) : null}
        <UsoPorAno uso={alcance?.uso_por_ano} carregando={carregando} />
        <div className={`mt-5 ${GRADE_DE_2}`}>
          {acoes.filter((a) => !FERRAMENTAS_DO_GESTOR.has(a.chave)).map((a) => (
            <CartaoDoGestor key={a.chave} acao={a} onClick={() => agir(a)} />
          ))}
        </div>
      </div>
      {detalhe ? (
        <DetalheDoQuadro widget={detalhe} alcance={alcance} geral={geral} dias={dias} onFechar={() => setDetalhe(null)} />
      ) : null}
    </div>
  );
}

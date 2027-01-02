"use client";

/**
 * fork (EduTrilha): o Painel do gestor, da rede ou da escola (specs/20261226-2350-painel-do-gestor, D6).
 * Totais dos últimos 7 dias do alcance (rede ou escola) e do geral, e as ações que o perfil pode usar.
 * Só totais: a rota nunca manda nome nem número de uma pessoa.
 */

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ChartNoAxesColumn, Info, Landmark, ListChecks, School, UserCheck, X } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";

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
  GRADE_DE_NUMEROS_5,
} from "../brand/tela";
import { definirModoDoGestor } from "../gestor/meuParceiro";
import { abrirNormas } from "../papel/Normas";
import { usePapel } from "../papel/usePapel";
import { TELA_DO_CHAT, TELA_DO_PAINEL_DO_PROFESSOR } from "./inicio";
import { AprendizagemDaRede } from "./AprendizagemDaRede";
import { UsoPorAno } from "./UsoPorAno";
import {
  acoesVisiveis,
  FERRAMENTAS_DO_GESTOR,
  TELA_DA_ACAO,
  ROTULO_DO_TODO,
  WIDGET_DAS_PESSOAS,
  WIDGETS_DO_USO,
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
  /** Questões disponíveis no banco do Tutor (servidor antigo não manda). */
  questoes?: { total: number; portugues: number; matematica: number } | null;
  acoes: AcoesPermitidas;
}

const TITULO_DO_USO = "Uso do Tutor";
const TITULO_DAS_QUESTOES = "Questões disponíveis";
/** O quadro em destaque: fundo azul suave e borda mais forte que os vizinhos. */
const DESTAQUE = "et-quadro-destaque !border-[#2563eb]/45 !bg-none !bg-[#dbe7fd] dark:!bg-[#1e3a8a]/40";
const EXPLICACAO_DAS_QUESTOES =
  "Questões de Língua Portuguesa e Matemática prontas no Tutor. Os professores usam nos quizzes, nas folhas de atividades e na prática dos alunos. O total é o mesmo para todas as redes.";
const inteiro = (v: number) => v.toLocaleString("pt-BR");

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

/** O quadro de um ou mais números de uso, com o botão de informação e o link para a Equipe e cota. */
function QuadroDoUso({
  titulo,
  icone: Icone,
  onInfo,
  destino,
  className = "",
  children,
}: {
  titulo: string;
  icone: LucideIcon;
  onInfo: () => void;
  /** A tela de quem usou (Equipe e cota), quando o gestor pode abri-la. */
  destino?: string;
  className?: string;
  children: ReactNode;
}) {
  return (
    <section aria-label={titulo} className={`${QUADRO_DO_NUMERO} ${destino ? QUADRO_CLICAVEL : ""} ${className}`}>
      {destino ? <Link href={destino} prefetch={false} aria-label={`Abrir ${titulo} na Equipe e cota`} className={LINK_QUE_COBRE} /> : null}
      <span className={`${ROTULO_DO_QUADRO} pr-8`}>
        <Icone size={16} strokeWidth={1.9} aria-hidden="true" />
        {titulo}
      </span>
      <button
        type="button"
        onClick={onInfo}
        aria-label={`O que é ${titulo}`}
        className="absolute right-2 top-2 z-10 rounded-full p-1.5 text-[#64748b] transition hover:bg-[#2563eb]/10 hover:text-[#1e3a8a] dark:text-[#bfd3ff]"
      >
        <Info size={16} strokeWidth={2} aria-hidden="true" />
      </button>
      {children}
    </section>
  );
}

/** O segundo quadro: na rede, as escolas usando; na escola, os professores ativos. `null` sem o dado. */
export function quemUsa(alcance: AlcanceDoGestor | null): { titulo: string; usando: number; total: number; detalhe: string; explicacao: string } | null {
  if (!alcance) return null;
  if (alcance.tipo === "escola") {
    if (typeof alcance.professores_ativos !== "number") return null;
    return {
      titulo: "Professores ativos",
      usando: alcance.professores_ativos,
      total: alcance.professores,
      detalhe: "com conta no Tutor",
      explicacao: "Professores da escola que fizeram ao menos uma pergunta ao Tutor no período, sobre os que têm conta.",
    };
  }
  if (typeof alcance.escolas_usando !== "number" || typeof alcance.escolas !== "number") return null;
  const faltam = alcance.escolas - alcance.escolas_usando;
  return {
    titulo: "Escolas usando",
    usando: alcance.escolas_usando,
    total: alcance.escolas,
    detalhe: faltam > 0 ? `${faltam} ainda sem uso no período` : "todas usaram no período",
    explicacao:
      "Escolas com turma no EduTrilha em que ao menos um professor ou gestor escolar fez uma pergunta ao Tutor no período. O uso do gestor da rede não conta.",
  };
}

/** O modal do botão de informação: o que cada número conta, o recorte e a comparação com todo o Tutor. */
function DetalheDoQuadro({
  titulo,
  widgets,
  texto,
  semPeriodo = false,
  alcance,
  geral,
  dias,
  onFechar,
}: {
  titulo: string;
  widgets: WidgetDoGestor[];
  /** Explicação de um quadro sem comparação com o geral (escolas usando, professores ativos). */
  texto?: string;
  /** O número é o de hoje, não o do período (questões disponíveis). */
  semPeriodo?: boolean;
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
      aria-label={titulo}
      onClick={onFechar}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="max-h-[85vh] w-full max-w-md overflow-y-auto rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-xl"
      >
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-lg font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">{titulo}</h2>
          <button
            type="button"
            onClick={onFechar}
            aria-label="Fechar"
            className="rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--background)] hover:text-[var(--foreground)]"
          >
            <X size={18} />
          </button>
        </div>
        {texto ? <p className="text-[14px] leading-relaxed text-[var(--foreground)]">{texto}</p> : null}
        {widgets.map((w) => (
          <div key={w.chave} className="mb-4 last-of-type:mb-0">
            {widgets.length > 1 ? <h3 className="text-[14px] font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">{w.rotulo}</h3> : null}
            <p className="text-[14px] leading-relaxed text-[var(--foreground)]">{w.explicacao}</p>
            <dl className="mt-2 grid grid-cols-[1fr_auto] gap-x-4 gap-y-1.5 rounded-xl bg-[var(--background)] p-3 text-[14px]">
              <dt className="text-[var(--muted-foreground)]">{onde}</dt>
              <dd className="text-right font-semibold tabular-nums">{mostrar(alcance, w, false)}</dd>
              <dt className="text-[var(--muted-foreground)]">Todo o Tutor (todas as redes)</dt>
              <dd className="text-right font-semibold tabular-nums">{mostrar(geral, w, false)}</dd>
            </dl>
          </div>
        ))}
        <p className="mt-3 text-[12.5px] leading-snug text-[var(--muted-foreground)]">
          {semPeriodo ? "Total de hoje." : `Últimos ${dias} dias.`}{" "}
          {widgets.length
            ? "“Todo o Tutor” soma todas as contas de professores e gestores, de todas as redes, para você comparar. "
            : ""}
          Só totais: nenhum nome aparece aqui.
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
  const [detalhe, setDetalhe] = useState<"pessoas" | "quem" | "uso" | "questoes" | null>(null);
  const IconeDoAlcance = alcance?.tipo === "escola" ? School : Landmark;
  const acoes = acoesVisiveis(dados ? dados.acoes : null);
  const papel = usePapel();
  const quem = quemUsa(alcance);
  // Só o gestor da rede (pedido de 02/01); sem o número, o quadro não aparece.
  const questoes = dados && dados.questoes?.total && alcance?.tipo === "rede" ? dados.questoes : null;
  const equipe = dados && dados.acoes?.equipe ? TELA_DA_ACAO.equipe : undefined;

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
        <div className={`mt-3 lg:mt-4 ${questoes ? GRADE_DE_NUMEROS_5 : GRADE_DE_NUMEROS_4}`}>
          {questoes ? (
            <QuadroDoUso titulo={TITULO_DAS_QUESTOES} icone={ListChecks} onInfo={() => setDetalhe("questoes")} className={DESTAQUE}>
              <span className={NUMERO_DO_QUADRO}>{inteiro(questoes.total)}</span>
              <span className={DETALHE_DO_QUADRO}>
                <span className="whitespace-nowrap">{inteiro(questoes.portugues)} de Português ·</span>{" "}
                <span className="whitespace-nowrap">{inteiro(questoes.matematica)} de Matemática</span>
              </span>
            </QuadroDoUso>
          ) : null}
          <QuadroDoUso titulo={WIDGET_DAS_PESSOAS.rotulo} icone={WIDGET_DAS_PESSOAS.icone} onInfo={() => setDetalhe("pessoas")} destino={equipe}>
            <span className={NUMERO_DO_QUADRO}>{mostrar(alcance, WIDGET_DAS_PESSOAS, carregando)}</span>
            <span className={DETALHE_DO_QUADRO}>
              {ROTULO_DO_TODO}: {mostrar(geral, WIDGET_DAS_PESSOAS, carregando)}
            </span>
          </QuadroDoUso>
          {quem ? (
            <QuadroDoUso titulo={quem.titulo} icone={alcance?.tipo === "escola" ? UserCheck : School} onInfo={() => setDetalhe("quem")} destino={equipe}>
              <span className={NUMERO_DO_QUADRO}>
                {quem.usando} de {quem.total}
              </span>
              <span className={DETALHE_DO_QUADRO}>{quem.detalhe}</span>
            </QuadroDoUso>
          ) : null}
          <QuadroDoUso
            titulo={TITULO_DO_USO}
            icone={ChartNoAxesColumn}
            onInfo={() => setDetalhe("uso")}
            destino={equipe}
            className="col-span-2"
          >
            <dl className="grid grid-cols-3 gap-3">
              {WIDGETS_DO_USO.map((w) => (
                <div key={w.chave} className="flex min-w-0 flex-col-reverse justify-end">
                  <dt className={DETALHE_DO_QUADRO}>{w.rotulo.toLowerCase()}</dt>
                  <dd className={NUMERO_DO_QUADRO}>{mostrar(alcance, w, carregando)}</dd>
                </div>
              ))}
            </dl>
          </QuadroDoUso>
        </div>
        {linhaDoAlcance(alcance) ? (
          <p className="mt-2 text-[12.5px] text-[var(--muted-foreground)]">{linhaDoAlcance(alcance)}</p>
        ) : null}
        <AprendizagemDaRede dados={alcance?.aprendizagem} />
        <UsoPorAno uso={alcance?.uso_por_ano} carregando={carregando} />
        <div className={`mt-5 ${GRADE_DE_2}`}>
          {acoes.filter((a) => !FERRAMENTAS_DO_GESTOR.has(a.chave)).map((a) => (
            <CartaoDoGestor key={a.chave} acao={a} onClick={() => agir(a)} />
          ))}
        </div>
      </div>
      {detalhe ? (
        <DetalheDoQuadro
          titulo={detalhe === "pessoas" ? WIDGET_DAS_PESSOAS.rotulo : detalhe === "uso" ? TITULO_DO_USO : detalhe === "questoes" ? TITULO_DAS_QUESTOES : (quem?.titulo ?? "")}
          widgets={detalhe === "pessoas" ? [WIDGET_DAS_PESSOAS] : detalhe === "uso" ? WIDGETS_DO_USO : []}
          texto={detalhe === "quem" ? quem?.explicacao : detalhe === "questoes" ? EXPLICACAO_DAS_QUESTOES : undefined}
          semPeriodo={detalhe === "questoes"}
          alcance={alcance} geral={geral} dias={dias} onFechar={() => setDetalhe(null)} />
      ) : null}
    </div>
  );
}

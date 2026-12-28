"use client";

import Link from "next/link";
import { ChevronDown, ChevronRight, Info, Search } from "lucide-react";
import { useState } from "react";

import { CartaoDasNormas, NormasNaHome } from "../papel/Normas";
import { usePapel } from "../papel/usePapel";
import { BotaoVoltarAoInicio } from "../papel/VoltarAoInicio";
import { alternarComponente, alternarEscola, alternarEstacao, alternarTurma, useSelecao } from "./selecao";
import {
  anoPorExtenso,
  boasVindas,
  boasVindasDoComponente,
  COMPONENTES_SEM_ESTACAO,
  rotuloComponente,
  totalDeAlunos,
  type EstacaoDaTurma,
} from "./modelo";
import { useContextoDaTela, useResumoDaEstacao } from "./useContexto";
import { SugestaoDaQuinzena } from "../quinzena/SugestaoDaQuinzena";

const MAX_TURMAS_VISIVEIS = 6;
/** Acima disto, o passo da escola ganha uma busca (spec 20261226-1810, D6). */
const BUSCA_DE_ESCOLA_A_PARTIR = 12;

function PassoDaEscola({ escolas, contagem }: { escolas: { id: string; nome: string }[]; contagem: Map<string, number> }) {
  const [busca, setBusca] = useState("");
  const termo = busca.trim().toLocaleLowerCase("pt-BR");
  const lista = termo ? escolas.filter((e) => e.nome.toLocaleLowerCase("pt-BR").includes(termo)) : escolas;
  return (
    <div className="flex flex-col gap-2.5">
      <p className="text-[13px] font-semibold text-[#1e3a8a] dark:text-[#93b4ff]">Escolha a escola</p>
      {escolas.length > BUSCA_DE_ESCOLA_A_PARTIR ? (
        <label className="flex items-center gap-2 rounded-xl border border-[#1e3a8a]/25 bg-white px-3 py-2 text-[13px]">
          <Search size={14} aria-hidden="true" className="text-[var(--muted-foreground)]" />
          <input
            type="search"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            placeholder="Buscar escola"
            aria-label="Buscar escola"
            className="min-w-0 flex-1 bg-transparent outline-none"
          />
        </label>
      ) : null}
      <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
        {lista.map((e) => (
          <button key={e.id} type="button" onClick={() => alternarEscola(e.id)} className={`${cartao} ${comum} flex flex-col gap-0.5`}>
            <span className="text-[14.5px] font-semibold text-[var(--foreground)]">{e.nome}</span>
            <span className="text-[12.5px] text-[var(--muted-foreground)]">
              {contagem.get(e.id) ?? 0} {(contagem.get(e.id) ?? 0) === 1 ? "turma" : "turmas"}
            </span>
          </button>
        ))}
        {lista.length === 0 ? <p className="text-[12.5px] text-[var(--muted-foreground)]">Nenhuma escola com esse nome.</p> : null}
      </div>
    </div>
  );
}

const cartao =
  "rounded-2xl border px-4 py-3 text-left text-[13px] shadow-sm backdrop-blur-sm transition duration-150 hover:-translate-y-0.5 hover:shadow-md focus-visible:outline focus-visible:outline-2";
const comum = "border-[#1e3a8a]/30 bg-white shadow-sm hover:border-[#1e3a8a]/60";
/** O nível já escolhido: pílula clara, só com contorno (o destaque forte fica em "Iniciar conversa"); clicar volta
 *  para as opções daquele nível. */
const pilula =
  "inline-flex min-w-0 max-w-full items-center gap-1.5 rounded-full border border-[#1e3a8a]/35 bg-[#1e3a8a]/[0.05] py-1.5 pl-3.5 pr-2.5 text-[13.5px] font-semibold text-[#1e3a8a] transition hover:border-[#1e3a8a]/60 hover:bg-[#1e3a8a]/[0.09] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#1e3a8a] dark:text-[#93b4ff]";
/** Estação ainda por escolher: cartão médio, com o nome e quantos alunos. */
const opcao =
  "flex min-w-[128px] flex-col items-start rounded-xl border border-[#1e3a8a]/30 bg-white px-4 py-2.5 text-left shadow-sm transition hover:-translate-y-0.5 hover:border-[#1e3a8a]/60 hover:shadow-md focus-visible:outline focus-visible:outline-2";

/** Estações da turma por componente, na ordem em que aparecem (uma linha por componente). */
function porComponente(estacoes: EstacaoDaTurma[]): [string, EstacaoDaTurma[]][] {
  const grupos = new Map<string, EstacaoDaTurma[]>();
  for (const e of estacoes) grupos.set(e.componente, [...(grupos.get(e.componente) ?? []), e]);
  return [...grupos.entries()];
}

/**
 * Fork (EduTrilha): o contexto da conversa em níveis (spec contexto da conversa, R2 a R4; enxuto desde 24/12).
 * Sem turma: os cartões das turmas. Com turma: só ela, numa pílula, e as estações numa linha por componente.
 * Com estação: turma › estação numa linha, o botão "Iniciar conversa" e o resumo do grupo numa linha, com os
 * detalhes abrindo sob pedido. Clicar numa pílula volta àquele nível. Nada aqui chama o modelo. Sem turmas ou fora
 * do perfil Docente, não aparece nada.
 */
export function ContextoDaConversa({ aoIniciar }: { aoIniciar?: (pedido: string) => void } = {}) {
  const ctx = useContextoDaTela();
  const selecao = useSelecao();
  const [todas, setTodas] = useState(false);
  const [detalhes, setDetalhes] = useState(true);
  const resumo = useResumoDaEstacao(ctx.turma?.id, ctx.estacao?.componente, ctx.estacao?.faixa);
  const papel = usePapel();
  if (papel.emNormas) return <NormasNaHome />;
  // O link das normas vale para o docente e para o gestor no modo professor (no modo gestor, ele está na home do
  // gestor). Discreto e só no primeiro nível, antes de escolher a turma (spec 20261226-2350, D1; ajuste de 27/12).
  const normas = (papel.docente || papel.modoProfessor) && !ctx.turma ? <CartaoDasNormas /> : null;
  if (!ctx.ativo) return papel.docente || papel.modoProfessor ? <CartaoDasNormas className="mt-4" /> : null;

  const turma = ctx.turma;
  const estacao = ctx.estacao;
  const visiveis = todas ? ctx.turmas : ctx.turmas.slice(0, MAX_TURMAS_VISIVEIS);
  // Gestor com turmas em mais de uma escola: primeiro a escola (spec 20261226-1810, R2).
  const passoDaEscola = ctx.escolas.length > 0 && !ctx.escola && !turma;

  return (
    <section aria-label="Contexto da conversa" className="mt-5 flex flex-col gap-3">
      {ctx.escola ? (
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            aria-pressed="true"
            aria-label={`${ctx.escola.nome}: trocar a escola`}
            onClick={() => alternarEscola(ctx.escola!.id)}
            className={pilula}
          >
            <span className="truncate">{ctx.escola.nome}</span>
            <ChevronDown size={15} strokeWidth={2} aria-hidden="true" className="shrink-0 opacity-80" />
          </button>
        </div>
      ) : null}
      {passoDaEscola ? (
        <PassoDaEscola escolas={ctx.escolas} contagem={ctx.turmasPorEscola} />
      ) : !turma ? (
        // Nível 1: as turmas, em grade, na largura da caixa de texto.
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
          {visiveis.map((t) => {
            const alunos = totalDeAlunos(t);
            return (
              <div key={t.id} className={`${cartao} ${comum} relative flex flex-col gap-1 !py-5 !pl-5 !pr-10`}>
                <button type="button" aria-pressed={selecao.turmaId === t.id} onClick={() => alternarTurma(t.id)} className="text-left">
                  <span className="block text-[17px] font-semibold text-[var(--foreground)]">{t.nome}</span>
                  <span className="mt-1 block text-[13px] text-[var(--muted-foreground)]">
                    {[anoPorExtenso(t.ano), alunos ? `${alunos} alunos` : ""].filter(Boolean).join(" · ")}
                  </span>
                </button>
                <Link
                  href={`/turma/${t.id}`}
                  prefetch={false}
                  aria-label={`Detalhes da turma ${t.nome}`}
                  className="absolute right-1.5 top-1.5 flex h-6 w-6 items-center justify-center rounded-full opacity-60 transition hover:bg-black/10 hover:opacity-100 focus-visible:opacity-100"
                >
                  <Info size={14} strokeWidth={2} aria-hidden="true" />
                </Link>
              </div>
            );
          })}
          {ctx.turmas.length > MAX_TURMAS_VISIVEIS ? (
            <button type="button" onClick={() => setTodas((v) => !v)} className="col-span-full justify-self-center px-2 text-[12px] underline underline-offset-2">
              {todas ? "Mostrar menos" : `Ver todas (${ctx.turmas.length})`}
            </button>
          ) : null}
        </div>
      ) : (
        <>
          {/* A trilha do que foi escolhido: turma › estação, e o botão de começar na mesma linha. */}
          <div className="flex flex-wrap items-center gap-x-2 gap-y-2">
            <button
              type="button"
              aria-pressed="true"
              aria-label={`${turma.nome}: trocar a turma`}
              onClick={() => alternarTurma(turma.id)}
              className={pilula}
            >
              <span className="truncate">
                {[turma.nome, totalDeAlunos(turma) ? `${totalDeAlunos(turma)} alunos` : ""].filter(Boolean).join(" · ")}
              </span>
              <ChevronDown size={15} strokeWidth={2} aria-hidden="true" className="shrink-0 opacity-80" />
            </button>
            <Link
              href={`/turma/${turma.id}`}
              prefetch={false}
              aria-label={`Detalhes da turma ${turma.nome}`}
              className="-ml-1 flex h-7 w-7 items-center justify-center rounded-full text-[var(--muted-foreground)] transition hover:bg-black/5 hover:text-[var(--foreground)]"
            >
              <Info size={15} strokeWidth={2} aria-hidden="true" />
            </Link>
            {turma.pratica ? (
              <Link
                href={`/turma/${turma.id}?aba=pratica&ver=quizzes`}
                prefetch={false}
                className="rounded-full border border-[var(--border)] px-3 py-1 text-[13px] font-medium text-[var(--foreground)] transition hover:border-[var(--primary)] hover:text-[var(--primary)]"
              >
                🎯 Quizzes da turma
              </Link>
            ) : null}
            {estacao ? (
              <>
                <ChevronRight size={16} aria-hidden="true" className="text-[var(--muted-foreground)]" />
                <button
                  type="button"
                  aria-pressed="true"
                  aria-label={`${rotuloComponente(estacao.componente)} · ${estacao.nome}: trocar a estação`}
                  onClick={() => alternarEstacao(estacao.componente, estacao.faixa)}
                  className={pilula}
                >
                  <span className="truncate">
                    {rotuloComponente(estacao.componente)} · {estacao.nome} · {estacao.quantidade} alunos
                  </span>
                  <ChevronDown size={15} strokeWidth={2} aria-hidden="true" className="shrink-0 opacity-80" />
                </button>
                <button
                  type="button"
                  onClick={() => aoIniciar?.(boasVindas(turma, estacao))}
                  className="ml-auto rounded-xl bg-[#2563eb] px-4 py-2 text-[13.5px] font-semibold text-white shadow-sm transition hover:-translate-y-0.5 hover:bg-[#1d4ed8] hover:shadow-md focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563eb]"
                >
                  Iniciar conversa
                </button>
              </>
            ) : null}
            {ctx.componente ? (
              <>
                <ChevronRight size={16} aria-hidden="true" className="text-[var(--muted-foreground)]" />
                <button
                  type="button"
                  aria-pressed="true"
                  aria-label={`${rotuloComponente(ctx.componente)}: trocar o componente`}
                  onClick={() => alternarComponente(ctx.componente!)}
                  className={pilula}
                >
                  <span className="truncate">{rotuloComponente(ctx.componente)}</span>
                  <ChevronDown size={15} strokeWidth={2} aria-hidden="true" className="shrink-0 opacity-80" />
                </button>
                <button
                  type="button"
                  onClick={() => aoIniciar?.(boasVindasDoComponente(turma, ctx.componente!))}
                  className="ml-auto rounded-xl bg-[#2563eb] px-4 py-2 text-[13.5px] font-semibold text-white shadow-sm transition hover:-translate-y-0.5 hover:bg-[#1d4ed8] hover:shadow-md focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563eb]"
                >
                  Iniciar conversa
                </button>
              </>
            ) : null}
          </div>

          {!ctx.componente && ctx.estacoes.length === 0 ? (
            // Turma sem estação (anos leves e de conteúdo, spec 20261227-1700 D3): escolhe-se só o componente.
            <div className="flex flex-wrap items-center gap-2.5">
              <span className="w-[150px] shrink-0 text-[13.5px] font-semibold text-[#1e3a8a] max-sm:w-full">Componente</span>
              {COMPONENTES_SEM_ESTACAO.map((c) => (
                <button
                  key={c}
                  type="button"
                  aria-pressed="false"
                  onClick={() => alternarComponente(c)}
                  className={opcao}
                >
                  <span className="text-[14.5px] font-semibold text-[var(--foreground)]">{rotuloComponente(c)}</span>
                </button>
              ))}
            </div>
          ) : null}

          {ctx.componente && (turma.tipo === "leve" || turma.tipo === "conteudo") ? (
            // Ano leve ou de conteúdo: a sugestão da quinzena (spec 20261227-1700, D6).
            <SugestaoDaQuinzena
              turmaId={turma.id}
              nomeDaTurma={turma.nome}
              componente={ctx.componente}
              aoConversar={aoIniciar}
            />
          ) : null}

          {!estacao && ctx.estacoes.length > 0 ? (
            // Nível 2: as estações da turma, uma linha por componente.
            <div className="flex flex-col gap-3">
              {porComponente(ctx.estacoes).map(([componente, lista]) => (
                <div key={componente} className="flex flex-wrap items-center gap-2.5">
                  <span className="w-[150px] shrink-0 text-[13.5px] font-semibold text-[#1e3a8a] max-sm:w-full">
                    {rotuloComponente(componente)}
                  </span>
                  {lista.map((e) => (
                    <button
                      key={`${e.componente}-${e.faixa}`}
                      type="button"
                      aria-pressed="false"
                      aria-label={`${rotuloComponente(e.componente)} · ${e.nome} · ${e.quantidade} alunos`}
                      // Escolher só mostra os dados da estação; a conversa começa no botão "Iniciar conversa".
                      onClick={() => alternarEstacao(e.componente, e.faixa)}
                      className={opcao}
                    >
                      <span className="text-[14.5px] font-semibold text-[var(--foreground)]">{e.nome}</span>
                      <span className="text-[12.5px] tabular-nums text-[var(--muted-foreground)]">{e.quantidade} alunos</span>
                    </button>
                  ))}
                </div>
              ))}
            </div>
          ) : null}

          {estacao ? (
            // Nível 3: o quadro da estação, aberto de início com os descritores; a seta à direita recolhe para uma
            // linha só com os códigos (pedido de 24/12).
            <div
              aria-label={`Dados da estação ${estacao.nome}`}
              className="rounded-2xl border border-[#1e3a8a]/20 bg-white/90 px-5 py-3.5 text-[14px] leading-[1.6] text-[var(--muted-foreground)] shadow-md backdrop-blur-sm"
            >
              <div className="flex items-start gap-3">
                <p className="min-w-0 flex-1">
                  {resumo?.sem_resultado ? `${resumo.sem_resultado} sem resultado nesta rodada · ` : ""}
                  {estacao.proxima ? `próxima estação: ${estacao.proxima}` : "estação mais avançada"}
                  {resumo?.descritores?.length ? (
                    <>
                      {" · "}
                      <span className="font-semibold text-[#1e3a8a]">Onde o grupo mais erra{detalhes ? "" : ":"}</span>
                      {detalhes
                        ? null
                        : ` ${resumo.descritores
                            .slice(0, 5)
                            .map((d) => `${d.codigo} ${d.acerto_pct}%`)
                            .join(" · ")}`}
                    </>
                  ) : resumo === null ? (
                    " · carregando os dados da estação…"
                  ) : null}
                </p>
                {resumo?.descritores?.length ? (
                  <button
                    type="button"
                    aria-expanded={detalhes}
                    aria-label={detalhes ? "esconder detalhes" : "ver detalhes"}
                    onClick={() => setDetalhes((v) => !v)}
                    className="-mr-1.5 -mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-[#1e3a8a] transition hover:bg-[#1e3a8a]/10 focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#1e3a8a]"
                  >
                    <ChevronDown
                      size={18}
                      strokeWidth={2}
                      aria-hidden="true"
                      className={`transition-transform ${detalhes ? "rotate-180" : ""}`}
                    />
                  </button>
                ) : null}
              </div>
              {detalhes && resumo?.descritores?.length ? (
                <ul className="mt-2 list-disc space-y-1 border-t border-[#1e3a8a]/10 pl-5 pt-2.5 text-[var(--foreground)]/85">
                  {resumo.descritores.slice(0, 5).map((d) => (
                    <li key={d.codigo}>
                      <span className="font-semibold text-[#1e3a8a]">{d.codigo}</span>
                      {d.descricao ? `: ${d.descricao}` : ""}
                      <span className="text-[var(--muted-foreground)]"> · acerto do grupo {d.acerto_pct}%</span>
                    </li>
                  ))}
                </ul>
              ) : null}
            </div>
          ) : null}
        </>
      )}
      {normas}
      {ctx.gestor ? <BotaoVoltarAoInicio /> : null}
      {ctx.reserva ? (
        <p className="text-[11px] text-[var(--muted-foreground)]">
          Usando os dados guardados da última vez; o EduTrilha não respondeu agora.
        </p>
      ) : null}
    </section>
  );
}

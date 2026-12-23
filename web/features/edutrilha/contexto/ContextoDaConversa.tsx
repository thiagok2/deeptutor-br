"use client";

import Link from "next/link";
import { Info } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { alternarEstacao, alternarTurma, useSelecao } from "./selecao";
import { anoPorExtenso, boasVindas, rotuloComponente, totalDeAlunos } from "./modelo";
import { useContextoDaTela, useResumoDaEstacao } from "./useContexto";

const MAX_TURMAS_VISIVEIS = 6;

const cartao =
  "rounded-2xl border px-4 py-3 text-left text-[13px] shadow-sm backdrop-blur-sm transition duration-150 hover:-translate-y-0.5 hover:shadow-md focus-visible:outline focus-visible:outline-2";
const marcado =
  "border-[#1e3a8a] bg-[#1e3a8a] text-white shadow-md ring-2 ring-[#1e3a8a]/20 [&_*]:!text-white";
const comum = "border-[#1e3a8a]/30 bg-white shadow-sm hover:border-[#1e3a8a]/60";
const titulo = "text-[12px] font-bold uppercase tracking-wide text-[#1e3a8a]";

/**
 * Fork (EduTrilha): turmas no topo e, depois de escolher uma, só as estações dela logo abaixo
 * (spec contexto da conversa, R2 a R4). Nada aqui chama o modelo. Sem turmas ou fora do perfil
 * Docente, não aparece nada.
 */
export function ContextoDaConversa({ aoIniciar }: { aoIniciar?: (pedido: string) => void } = {}) {
  const ctx = useContextoDaTela();
  const selecao = useSelecao();
  const [todas, setTodas] = useState(false);
  const resumo = useResumoDaEstacao(ctx.turma?.id, ctx.estacao?.componente, ctx.estacao?.faixa);
  const estacoesRef = useRef<HTMLDivElement>(null);
  const turmaId = ctx.turma?.id;
  // Ao escolher a turma, as estações têm de aparecer na hora, sem a professora precisar rolar.
  useEffect(() => {
    if (turmaId) estacoesRef.current?.scrollIntoView?.({ block: "nearest", behavior: "smooth" });
  }, [turmaId, ctx.estacoes.length]);
  if (!ctx.ativo) return null;

  const visiveis = todas ? ctx.turmas : ctx.turmas.slice(0, MAX_TURMAS_VISIVEIS);
  return (
    <section aria-label="Contexto da conversa" className="mt-5 flex flex-col gap-3">
      <div>
        {/* Turmas na largura da caixa de texto, em grade, maiores que as estações (pedido de 23/12). */}
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
          {visiveis.map((turma) => {
            const ativa = selecao.turmaId === turma.id;
            const alunos = totalDeAlunos(turma);
            return (
              <div key={turma.id} className={`${cartao} ${ativa ? marcado : comum} relative flex flex-col gap-1 !py-4 !pl-5 !pr-10`}>
                <button type="button" aria-pressed={ativa} onClick={() => alternarTurma(turma.id)} className="text-left">
                  <span className="block text-[15px] font-semibold text-[var(--foreground)]">{turma.nome}</span>
                  <span className="mt-0.5 block text-[12.5px] text-[var(--muted-foreground)]">
                    {[anoPorExtenso(turma.ano), alunos ? `${alunos} alunos` : ""].filter(Boolean).join(" · ")}
                  </span>
                </button>
                <Link
                  href={`/turma/${turma.id}`}
                  prefetch={false}
                  aria-label={`Detalhes da turma ${turma.nome}`}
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
      </div>

      {ctx.turma && ctx.estacoes.length > 0 ? (
        <div ref={estacoesRef}>
          <div className="flex flex-wrap justify-center gap-2">
            {ctx.estacoes.map((e) => {
              const ativa = ctx.estacao?.componente === e.componente && ctx.estacao.faixa === e.faixa;
              return (
                <button
                  key={`${e.componente}-${e.faixa}`}
                  type="button"
                  aria-pressed={ativa}
                  onClick={() => {
                    // Escolher só mostra os dados da estação; a conversa começa no botão "Iniciar conversa".
                    alternarEstacao(e.componente, e.faixa);
                  }}
                  className={`${cartao} ${ativa ? marcado : comum}`}
                >
                  <span className="block font-medium text-[var(--foreground)]">{e.nome}</span>
                  <span className="block text-[12px] text-[var(--muted-foreground)]">
                    {rotuloComponente(e.componente)} · {e.quantidade} alunos
                  </span>
                  <span className="block text-[12px] text-[var(--muted-foreground)]">
                    {e.proxima ? `próxima: ${e.proxima}` : "estação mais avançada"}
                  </span>
                </button>
              );
            })}
          </div>
          {ctx.estacao ? (
            <div
              aria-label={`Dados da estação ${ctx.estacao.nome}`}
              className="mt-3 rounded-2xl border border-[#1e3a8a]/20 bg-white/85 p-4 shadow-md backdrop-blur-sm"
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <p className={titulo}>
                    {rotuloComponente(ctx.estacao.componente)} · {ctx.estacao.nome}
                  </p>
                  <p className="mt-1 text-[13px] text-[var(--foreground)]">
                    {ctx.estacao.quantidade} alunos
                    {resumo?.sem_resultado ? ` (${resumo.sem_resultado} sem resultado nesta rodada)` : ""}
                    {" · "}
                    {ctx.estacao.proxima ? `próxima estação: ${ctx.estacao.proxima}` : "estação mais avançada"}
                  </p>
                </div>
                {ctx.turma ? (
                  <button
                    type="button"
                    onClick={() => ctx.turma && ctx.estacao && aoIniciar?.(boasVindas(ctx.turma, ctx.estacao))}
                    className="rounded-xl bg-[#1e3a8a] px-5 py-2.5 text-[14px] font-semibold text-white shadow-md transition hover:-translate-y-0.5 hover:bg-[#1e40af] hover:shadow-lg focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#1e3a8a]"
                  >
                    Iniciar conversa
                  </button>
                ) : null}
              </div>
              {resumo?.descritores?.length ? (
                <div className="mt-3">
                  <p className="text-[12px] font-semibold text-[#1e3a8a]">Onde o grupo mais erra</p>
                  <ul className="mt-1 list-disc pl-5 text-[12.5px] text-[var(--muted-foreground)]">
                    {resumo.descritores.slice(0, 5).map((d) => (
                      <li key={d.codigo}>
                        {d.codigo}
                        {d.descricao ? `: ${d.descricao}` : ""} · acerto do grupo {d.acerto_pct}%
                      </li>
                    ))}
                  </ul>
                </div>
              ) : resumo === null ? (
                <p className="mt-3 text-[12px] text-[var(--muted-foreground)]">Carregando os dados da estação…</p>
              ) : null}
            </div>
          ) : null}
        </div>
      ) : null}
      {ctx.reserva ? (
        <p className="text-[11px] text-[var(--muted-foreground)]">
          Usando os dados guardados da última vez; o EduTrilha não respondeu agora.
        </p>
      ) : null}
    </section>
  );
}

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
export function ContextoDaConversa({ aoEscolherEstacao }: { aoEscolherEstacao?: (pedido: string) => void } = {}) {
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
        <p className={`mb-2 ${titulo}`}>Sobre qual turma vamos conversar?</p>
        <div className="flex flex-wrap gap-2">
          {visiveis.map((turma) => {
            const ativa = selecao.turmaId === turma.id;
            const alunos = totalDeAlunos(turma);
            return (
              <div key={turma.id} className={`${cartao} ${ativa ? marcado : comum} relative flex flex-col gap-1 pr-9`}>
                <button type="button" aria-pressed={ativa} onClick={() => alternarTurma(turma.id)} className="text-left">
                  <span className="block font-medium text-[var(--foreground)]">{turma.nome}</span>
                  <span className="block text-[12px] text-[var(--muted-foreground)]">
                    {[anoPorExtenso(turma.ano), alunos ? `${alunos} alunos` : ""].filter(Boolean).join(" · ")}
                  </span>
                </button>
                <Link
                  href={`/turma/${turma.id}`}
                  prefetch={false}
                  aria-label={`Detalhes da turma ${turma.nome}`}
                  title="Ver detalhes da turma"
                  className="absolute right-1.5 top-1.5 flex h-6 w-6 items-center justify-center rounded-full opacity-60 transition hover:bg-black/10 hover:opacity-100 focus-visible:opacity-100"
                >
                  <Info size={14} strokeWidth={2} aria-hidden="true" />
                </Link>
              </div>
            );
          })}
          {ctx.turmas.length > MAX_TURMAS_VISIVEIS ? (
            <button type="button" onClick={() => setTodas((v) => !v)} className="px-2 text-[12px] underline underline-offset-2">
              {todas ? "Mostrar menos" : `Ver todas (${ctx.turmas.length})`}
            </button>
          ) : null}
        </div>
      </div>

      {ctx.turma && ctx.estacoes.length > 0 ? (
        <div ref={estacoesRef}>
          <p className={`mb-2 ${titulo}`}>Quer focar em uma estação de {ctx.turma.nome}? (opcional)</p>
          <div className="flex flex-wrap gap-2">
            {ctx.estacoes.map((e) => {
              const ativa = ctx.estacao?.componente === e.componente && ctx.estacao.faixa === e.faixa;
              return (
                <button
                  key={`${e.componente}-${e.faixa}`}
                  type="button"
                  aria-pressed={ativa}
                  onClick={() => {
                    alternarEstacao(e.componente, e.faixa);
                    if (!ativa && ctx.turma) aoEscolherEstacao?.(boasVindas(ctx.turma, e));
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
          {resumo?.descritores?.length ? (
            <ul className="mt-3 list-disc rounded-xl border border-[#1e3a8a]/10 bg-white/60 py-2 pl-7 pr-3 text-[12px] text-[var(--muted-foreground)]">
              {resumo.descritores.slice(0, 3).map((d) => (
                <li key={d.codigo}>
                  {d.codigo}
                  {d.descricao ? `: ${d.descricao}` : ""} · acerto do grupo {d.acerto_pct}%
                </li>
              ))}
            </ul>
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

"use client";

import { CarregandoPagina } from "@/features/edutrilha/brand/CarregandoPagina";
import { PAINEL_DA_PAGINA } from "@/features/edutrilha/brand/painel";
import Link from "next/link";
import { Fragment, useEffect, useState } from "react";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { apiFetch, apiUrl } from "@/lib/api";

export interface PaginaDaTurma {
  disponivel: boolean;
  turma?: { id: string; nome: string; etapa: string; ano: string; turno: string; demonstracao: boolean; escola: string; rede: string };
  periodo_letivo?: { ano: number | null; escopo: string; periodos: { numero: number | null; rotulo: string; inicio: string | null; fim: string | null; atual: boolean }[] } | null;
  total_alunos?: number;
  estacoes?: {
    componente: string; componente_nome: string; faixa: string; nome: string; quantidade: number; proxima: string | null;
    objetivos: { nivel: number | null; descricao: string }[];
    alunos: { nome: string; proficiencia: number | null; nivel: number | null }[];
  }[];
  alunos?: { codigo: string; nome: string; tem_pei: boolean; estacoes: { componente: string; faixa: string; estacao: string; proficiencia: number | null; nivel: number | null }[] }[];
}

const ETAPA: Record<string, string> = {
  EDUCACAO_INFANTIL: "Educação Infantil", FUNDAMENTAL_I: "Ensino Fundamental I", FUNDAMENTAL_II: "Ensino Fundamental II",
  ENSINO_FUNDAMENTAL: "Ensino Fundamental", MEDIO: "Ensino Médio",
};
const COMPONENTE: Record<string, string> = { LP: "Língua Portuguesa", MT: "Matemática" };

/** PEI inteiro do aluno, para o professor da turma. Só nesta tela: não vai ao modelo e não fica guardado aqui. */
function PeiDoAluno({ turmaId, codigo, nome }: { turmaId: string; codigo: string; nome: string }) {
  const [estado, setEstado] = useState<{ texto: string; atualizado: string } | "carregando" | "vazio" | "erro">("carregando");
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl(`/api/edutrilha/contexto/turma/${encodeURIComponent(turmaId)}/pei/${encodeURIComponent(codigo)}`), { skipAuthRedirect: true });
        if (!r.ok) return vivo && setEstado("erro");
        const d = (await r.json()) as { existe: boolean; texto?: string; atualizado_em?: string };
        if (vivo) setEstado(d.existe && d.texto ? { texto: d.texto, atualizado: d.atualizado_em ?? "" } : "vazio");
      } catch {
        if (vivo) setEstado("erro");
      }
    })();
    return () => {
      vivo = false;
    };
  }, [turmaId, codigo]);
  if (estado === "carregando") return <p className="text-[13px] text-[var(--muted-foreground)]">Abrindo o PEI…</p>;
  if (estado === "erro") return <p className="text-[13px]">Não consegui abrir o PEI agora. Tente de novo em instantes.</p>;
  if (estado === "vazio") return <p className="text-[13px]">{nome} ainda não tem PEI registrado no EduTrilha.</p>;
  return (
    <div>
      <p className="mb-2 text-[12px] text-[var(--muted-foreground)]">
        PEI de {nome}{estado.atualizado ? ` · atualizado em ${estado.atualizado}` : ""} · conteúdo do EduTrilha, só para você
      </p>
      <MarkdownRenderer content={estado.texto} variant="prose" className="text-[var(--foreground)]" />
    </div>
  );
}

/** "2026-04-21" → "21/04". */
const dia = (iso: string | null) => (iso ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}` : "");

/** `undefined` = carregando; `null` = não deu para abrir. */
function usePaginaDaTurma(id: string): PaginaDaTurma | null | undefined {
  const [dados, setDados] = useState<{ id: string; pagina: PaginaDaTurma | null } | undefined>(undefined);
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl(`/api/edutrilha/contexto/turma/${encodeURIComponent(id)}`), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as PaginaDaTurma) : null;
        if (vivo) setDados({ id, pagina: corpo && corpo.disponivel ? corpo : null });
      } catch {
        if (vivo) setDados({ id, pagina: null });
      }
    })();
    return () => {
      vivo = false;
    };
  }, [id]);
  return dados?.id === id ? dados.pagina : undefined;
}

/**
 * Página da turma (spec contexto da conversa, R8): detalhes, escola, período letivo, estações com o
 * texto oficial de cada uma e os alunos pelo nome. Os nomes ficam só nesta tela; nada vai ao modelo.
 */
export function TurmaPage({ turmaId }: { turmaId: string }) {
  const pagina = usePaginaDaTurma(turmaId);
  const [peiAberto, setPeiAberto] = useState<string | null>(null);
  const voltar = (
    <Link href="/" className="text-[12.5px] text-[var(--muted-foreground)] underline">
      ← Voltar à conversa
    </Link>
  );
  if (pagina === undefined) return <CarregandoPagina />;
  if (pagina === null || !pagina.turma)
    return (
      <div className="h-full overflow-y-auto"><div className="mx-auto max-w-2xl px-6 py-10 text-[13px]">
        {voltar}
        <p className="mt-3">Não consegui abrir esta turma agora, ou ela não é uma das suas turmas.</p>
      </div></div>
    );
  const t = pagina.turma;
  const detalhes = [ETAPA[t.etapa] ?? t.etapa, t.ano, t.turno].filter(Boolean).join(" · ");
  return (
    <div className="h-full overflow-y-auto">
    <div className={`mx-auto max-w-3xl text-[13.5px] ${PAINEL_DA_PAGINA}`}>
      {voltar}
      <h1 className="mt-3 font-serif text-[28px] font-medium text-[#1e3a8a]">
        {t.nome}
        {t.demonstracao ? <span className="ml-2 align-middle text-[12px] font-normal text-[var(--muted-foreground)]">(demonstração)</span> : null}
      </h1>
      <p className="text-[var(--muted-foreground)]">{detalhes}</p>

      <section className="mt-5 grid gap-3 sm:grid-cols-2" aria-label="Escola e período letivo">
        <div className="rounded-lg border border-[var(--border)] p-3">
          <div className="text-[12px] text-[var(--muted-foreground)]">Escola</div>
          <div className="font-medium">{t.escola || "—"}</div>
          {t.rede ? <div className="text-[12px] text-[var(--muted-foreground)]">{t.rede}</div> : null}
        </div>
        {pagina.periodo_letivo ? (
          <div className="rounded-lg border border-[var(--border)] p-3">
            <div className="text-[12px] text-[var(--muted-foreground)]">Período letivo {pagina.periodo_letivo.ano ?? ""}</div>
            <ul className="mt-0.5">
              {pagina.periodo_letivo.periodos.map((p) => (
                <li key={`${p.numero}-${p.rotulo}`} className={p.atual ? "font-medium" : "text-[var(--muted-foreground)]"}>
                  {p.rotulo} · {dia(p.inicio)} a {dia(p.fim)}
                  {p.atual ? " · agora" : ""}
                </li>
              ))}
            </ul>
          </div>
        ) : null}
      </section>

      <h2 className="mt-8 text-[15px] font-medium">Estações</h2>
      {pagina.estacoes?.length ? (
        <ul className="mt-2 flex flex-col gap-3">
          {pagina.estacoes.map((e) => (
            <li key={`${e.componente}-${e.faixa}`} className="rounded-lg border border-[var(--border)] p-3">
              <div className="font-medium">
                {e.componente_nome || COMPONENTE[e.componente] || e.componente} · {e.nome}
                <span className="ml-2 font-normal text-[var(--muted-foreground)]">
                  {e.quantidade} {e.quantidade === 1 ? "aluno" : "alunos"}
                  {e.proxima ? ` · próxima: ${e.proxima}` : " · estação mais avançada"}
                </span>
              </div>
              {e.objetivos.length ? (
                <details className="mt-1.5">
                  <summary className="cursor-pointer text-[12.5px] text-[var(--muted-foreground)]">O que os estudantes desta estação provavelmente já fazem</summary>
                  {e.objetivos.map((o) => (
                    <div key={o.nivel ?? o.descricao} className="mt-2">
                      {e.objetivos.length > 1 && o.nivel !== null ? <div className="text-[12px] font-medium">Nível {o.nivel}</div> : null}
                      <p className="whitespace-pre-line text-[12.5px] text-[var(--muted-foreground)]">{o.descricao}</p>
                    </div>
                  ))}
                </details>
              ) : null}
              {e.alunos.length ? (
                <ul className="mt-2 flex flex-wrap gap-1.5">
                  {e.alunos.map((a, i) => (
                    <li key={`${a.nome}-${i}`} className="rounded-full bg-[var(--muted)] px-2 py-0.5 text-[12px]">
                      {a.nome}
                      {a.proficiencia !== null ? ` · ${Math.round(a.proficiencia)}` : ""}
                    </li>
                  ))}
                </ul>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-2 text-[var(--muted-foreground)]">Esta turma ainda não tem estações (sem resultado nesta rodada).</p>
      )}

      <h2 className="mt-8 text-[15px] font-medium">Alunos ({pagina.total_alunos ?? 0})</h2>
      {pagina.alunos?.length ? (
        <table className="mt-2 w-full text-left text-[13px]">
          <thead className="text-[12px] text-[var(--muted-foreground)]">
            <tr>
              <th className="py-1 pr-3 font-normal">Aluno</th>
              <th className="py-1 pr-3 font-normal">Estação atual</th>
              <th className="py-1 font-normal">PEI</th>
            </tr>
          </thead>
          <tbody>
            {pagina.alunos.map((a, i) => (
              <Fragment key={`${a.codigo}-${i}`}>
                <tr className="border-t border-[var(--border)]">
                  <td className="py-1 pr-3">{a.nome}</td>
                  <td className="py-1 pr-3 text-[var(--muted-foreground)]">
                    {a.estacoes.length
                      ? a.estacoes
                          .map((x) => `${COMPONENTE[x.componente] ?? x.componente}: ${x.estacao || "sem resultado"}${x.proficiencia !== null ? ` (${Math.round(x.proficiencia)})` : ""}`)
                          .join(" · ")
                      : "sem resultado nesta rodada"}
                  </td>
                  <td className="py-1">
                    {a.tem_pei ? (
                      <button
                        type="button"
                        onClick={() => setPeiAberto(peiAberto === a.codigo ? null : a.codigo)}
                        aria-expanded={peiAberto === a.codigo}
                        className="rounded-md border border-[var(--primary)] px-2.5 py-1 text-[12.5px] font-semibold text-[var(--primary)] transition hover:bg-[var(--primary)]/10"
                      >
                        {peiAberto === a.codigo ? "Fechar PEI" : "Abrir PEI"}
                      </button>
                    ) : (
                      <span className="text-[12px] text-[var(--muted-foreground)]">sem PEI</span>
                    )}
                  </td>
                </tr>
                {peiAberto === a.codigo && (
                  <tr>
                    <td colSpan={3} className="border-t border-[var(--border)] bg-[var(--muted)]/30 px-4 py-3">
                      <PeiDoAluno turmaId={turmaId} codigo={a.codigo} nome={a.nome} />
                    </td>
                  </tr>
                )}
              </Fragment>
            ))}
          </tbody>
        </table>
      ) : (
        <p className="mt-2 text-[var(--muted-foreground)]">Não encontrei alunos para esta turma.</p>
      )}
    </div>
    </div>
  );
}

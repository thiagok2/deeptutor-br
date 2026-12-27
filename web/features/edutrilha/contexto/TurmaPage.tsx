"use client";

import { CarregandoPagina } from "@/features/edutrilha/brand/CarregandoPagina";
import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { Fragment, useEffect, useRef, useState } from "react";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";
import { apiFetch, apiUrl } from "@/lib/api";
import { DescritoresDaTurma } from "@/features/edutrilha/pratica/Descritor";
import { PraticaDaTurma } from "@/features/edutrilha/pratica/PraticaDaTurma";
import { professor } from "@/features/edutrilha/pratica/api";
import {
  Acompanhamento,
  type VerDoAcompanhamento,
  verValido,
} from "@/features/edutrilha/pratica/acompanhamento/Acompanhamento";

export interface PaginaDaTurma {
  disponivel: boolean;
  turma?: { id: string; nome: string; etapa: string; ano: string; pratica?: boolean; tipo?: "prova" | "leve" | "conteudo" | null; turno: string; demonstracao: boolean; escola: string; rede: string };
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

/** Cor de cada componente: a faixa lateral dos cartões e o rótulo na tabela (como o EduTrilha web). */
const COR_DO_COMPONENTE: Record<string, { faixa: string; rotulo: string; fundo: string }> = {
  LP: { faixa: "bg-violet-500", rotulo: "text-violet-700", fundo: "bg-violet-50" },
  MT: { faixa: "bg-sky-500", rotulo: "text-sky-700", fundo: "bg-sky-50" },
};
const corDoComponente = (c: string) => COR_DO_COMPONENTE[c] ?? { faixa: "bg-slate-400", rotulo: "text-slate-700", fundo: "bg-slate-50" };

/** Cor da estação (padrão de desempenho do Saeb), sempre com o nome escrito: a cor só reforça. */
function corDaEstacao(nome: string): string {
  const n = nome.toLowerCase();
  if (n.startsWith("insuf")) return "border-rose-200 bg-rose-50 text-rose-800";
  if (n.startsWith("bás") || n.startsWith("bas")) return "border-amber-200 bg-amber-50 text-amber-800";
  if (n.startsWith("prof")) return "border-blue-200 bg-blue-50 text-blue-800";
  if (n.startsWith("avan")) return "border-emerald-200 bg-emerald-50 text-emerald-800";
  return "border-slate-200 bg-slate-50 text-slate-700";
}

/** Cartão branco do EduTrilha web, com título em faixa e linha de cor embaixo. */
const CARTAO = "rounded-xl border border-slate-200/90 bg-white shadow-[0_1px_2px_rgba(15,23,42,0.05)]";
function TituloDoCartao({ children, extra }: { children: React.ReactNode; extra?: React.ReactNode }) {
  return (
    <div className="flex flex-wrap items-baseline justify-between gap-2 border-b-2 border-[#2563eb]/15 px-5 py-3">
      <h2 className="text-[15px] font-semibold tracking-tight text-slate-900">{children}</h2>
      {extra ? <span className="text-[12.5px] text-slate-500">{extra}</span> : null}
    </div>
  );
}

/** Um número da faixa do alto (como o "Tile" do EduTrilha web). */
function Numero({ rotulo, valor, contexto }: { rotulo: string; valor: React.ReactNode; contexto?: React.ReactNode }) {
  return (
    <div className="min-w-0 px-4 py-3">
      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">{rotulo}</p>
      <p className="mt-1 truncate text-[20px] font-bold leading-tight tracking-tight text-slate-900">{valor}</p>
      {contexto ? <p className="mt-0.5 truncate text-[12px] text-slate-500">{contexto}</p> : null}
    </div>
  );
}

/**
 * Página da turma (spec contexto da conversa, R8): detalhes, escola, período letivo, estações com o
 * texto oficial de cada uma e os alunos pelo nome. Os nomes ficam só nesta tela; nada vai ao modelo.
 * Visual de 27/12: mais largura, painel opaco sobre o fundo da marca e divisões em cor, perto do EduTrilha web.
 */
export function TurmaPage({ turmaId }: { turmaId: string }) {
  const pagina = usePaginaDaTurma(turmaId);
  const params = useSearchParams();
  const router = useRouter();
  const caminho = usePathname();
  const novoQuiz = params?.get("novo_quiz") === "1";
  // Abas no endereço (spec 20261227-1608, D1): `?aba=pratica&ver=quizzes`; `novo_quiz=1` abre a prática nos quizzes.
  const aba: Aba = novoQuiz || params?.get("aba") === "pratica" ? "pratica" : "turma";
  const ver = novoQuiz ? "quizzes" : verValido(params?.get("ver"));
  const temPratica = Boolean(pagina?.turma?.pratica);
  const chip = useChipDaPratica(turmaId, temPratica);
  const irPara = (nova: Aba, novaVer: VerDoAcompanhamento = ver) => {
    const q = new URLSearchParams();
    if (nova === "pratica") {
      q.set("aba", "pratica");
      if (novaVer !== "geral") q.set("ver", novaVer);
    }
    const texto = q.toString();
    router.replace(texto ? `${caminho}?${texto}` : caminho, { scroll: false });
  };
  const [peiAberto, setPeiAberto] = useState<string | null>(null);
  const voltar = (
    <Link href="/" className="inline-flex items-center gap-1 text-slate-500 hover:text-[#1d4ed8]">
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
  const atual = pagina.periodo_letivo?.periodos.find((p) => p.atual);
  const estacoes = pagina.estacoes ?? [];
  const componentes = [...new Set(estacoes.map((e) => e.componente))];
  const componentesDosAlunos = [
    ...new Set((pagina.alunos ?? []).flatMap((a) => a.estacoes.map((x) => x.componente))),
  ].sort();

  // "Estações e alunos": escola e período, estações e alunos, como antes das abas.
  const conteudoDaTurma = (
    <>
          <section
            aria-label="Escola e período letivo"
            className={`${CARTAO} grid grid-cols-1 divide-y divide-slate-200/80 sm:grid-cols-2 sm:divide-x sm:divide-y-0 lg:grid-cols-4`}
          >
            <Numero rotulo="Alunos" valor={pagina.total_alunos ?? 0} contexto={`${estacoes.length} estações`} />
            <div className="min-w-0 px-4 py-3 lg:col-span-1">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">Escola</p>
              <p className="mt-1 truncate text-[15px] font-semibold text-slate-900">{t.escola || "—"}</p>
              {t.rede ? <p className="mt-0.5 truncate text-[12px] text-slate-500">{t.rede}</p> : null}
            </div>
            {pagina.periodo_letivo ? (
              <div className="min-w-0 px-4 py-3 sm:col-span-2">
                <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                  Período letivo {pagina.periodo_letivo.ano ?? ""}
                </p>
                <ul className="mt-1 grid grid-cols-1 gap-x-4 gap-y-0.5 sm:grid-cols-2">
                  {pagina.periodo_letivo.periodos.map((p) => (
                    <li
                      key={`${p.numero}-${p.rotulo}`}
                      className={p.atual ? "font-semibold text-[#1d4ed8]" : "text-slate-500"}
                    >
                      {p.rotulo} · {dia(p.inicio)} a {dia(p.fim)}
                      {p.atual ? " · agora" : ""}
                    </li>
                  ))}
                </ul>
              </div>
            ) : (
              <Numero rotulo="Período atual" valor={atual?.rotulo ?? "—"} />
            )}
          </section>

          <section aria-label="Estações" className={CARTAO}>
            <TituloDoCartao extra="pelo último resultado da avaliação">Estações</TituloDoCartao>
            {estacoes.length ? (
              <div className={`grid gap-4 p-4 ${componentes.length > 1 ? "lg:grid-cols-2" : ""}`}>
                {componentes.map((c) => {
                  const cor = corDoComponente(c);
                  const doComponente = estacoes.filter((e) => e.componente === c);
                  return (
                    <div key={c} className="min-w-0">
                      <h3 className={`mb-2 flex items-center gap-2 text-[13px] font-semibold uppercase tracking-wider ${cor.rotulo}`}>
                        <span className={`h-3 w-3 rounded-sm ${cor.faixa}`} aria-hidden="true" />
                        {doComponente[0]?.componente_nome || COMPONENTE[c] || c}
                      </h3>
                      <ul className="flex flex-col gap-3">
                        {doComponente.map((e) => (
                          <li key={`${e.componente}-${e.faixa}`} className="relative overflow-hidden rounded-lg border border-slate-200 bg-white pl-4 pr-3 py-3">
                            <span className={`absolute inset-y-0 left-0 w-1.5 ${cor.faixa}`} aria-hidden="true" />
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="sr-only">{e.componente_nome || COMPONENTE[e.componente] || e.componente} · {e.nome}</span>
                              <span aria-hidden="true" className={`rounded-full border px-2.5 py-0.5 text-[12.5px] font-semibold ${corDaEstacao(e.nome)}`}>
                                {e.nome}
                              </span>
                              <span className="text-[12.5px] text-slate-500">
                                {e.quantidade} {e.quantidade === 1 ? "aluno" : "alunos"}
                                {e.proxima ? ` · próxima: ${e.proxima}` : " · estação mais avançada"}
                              </span>
                            </div>
                            {e.objetivos.length ? (
                              <details className="mt-2">
                                <summary className="cursor-pointer text-[12.5px] font-medium text-[#1d4ed8]">
                                  O que os estudantes desta estação provavelmente já fazem
                                </summary>
                                {e.objetivos.map((o) => (
                                  <div key={o.nivel ?? o.descricao} className="mt-2">
                                    {e.objetivos.length > 1 && o.nivel !== null ? <div className="text-[12px] font-semibold">Nível {o.nivel}</div> : null}
                                    <p className="whitespace-pre-line text-[12.5px] text-slate-600">{o.descricao}</p>
                                  </div>
                                ))}
                              </details>
                            ) : null}
                            {e.alunos.length ? (
                              <ul className="mt-2 flex flex-wrap gap-1.5">
                                {e.alunos.map((a, i) => (
                                  <li key={`${a.nome}-${i}`} className={`rounded-md px-2 py-0.5 text-[12px] text-slate-700 ${cor.fundo}`}>
                                    {a.nome}
                                    {a.proficiencia !== null ? <span className="text-slate-500"> · {Math.round(a.proficiencia)}</span> : ""}
                                  </li>
                                ))}
                              </ul>
                            ) : null}
                          </li>
                        ))}
                      </ul>
                    </div>
                  );
                })}
              </div>
            ) : (
              <p className="px-5 py-4 text-slate-500">Esta turma ainda não tem estações (sem resultado nesta rodada).</p>
            )}
          </section>

          <section aria-label="Alunos" className={CARTAO}>
            <TituloDoCartao>Alunos ({pagina.total_alunos ?? 0})</TituloDoCartao>
            {pagina.alunos?.length ? (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-[13px]">
                  <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
                    <tr>
                      <th className="px-5 py-2.5 font-semibold">Aluno</th>
                      {componentesDosAlunos.length ? (
                        componentesDosAlunos.map((c) => (
                          <th key={c} className={`px-3 py-2.5 font-semibold ${corDoComponente(c).rotulo}`}>
                            {COMPONENTE[c] ?? c}
                          </th>
                        ))
                      ) : (
                        <th className="px-3 py-2.5 font-semibold">Estação atual</th>
                      )}
                      <th className="px-5 py-2.5 text-right font-semibold">PEI</th>
                    </tr>
                  </thead>
                  <tbody>
                    {pagina.alunos.map((a, i) => (
                      <Fragment key={`${a.codigo}-${i}`}>
                        <tr className="border-t border-slate-200 odd:bg-white even:bg-slate-50/60 hover:bg-blue-50/40">
                          <td className="px-5 py-2 font-medium text-slate-900">
                            <Link href={`/turma/${encodeURIComponent(turmaId)}/aluno/${encodeURIComponent(a.codigo)}`} className="hover:text-[#1d4ed8] hover:underline">
                              {a.nome}
                            </Link>
                          </td>
                          {a.estacoes.length === 0 ? (
                            <td colSpan={Math.max(1, componentesDosAlunos.length)} className="px-3 py-2 text-slate-500">
                              sem resultado nesta rodada
                            </td>
                          ) : (
                            componentesDosAlunos.map((c) => {
                              const x = a.estacoes.find((y) => y.componente === c);
                              return (
                                <td key={c} className="px-3 py-2">
                                  {x?.estacao ? (
                                    <span className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[12px] font-medium ${corDaEstacao(x.estacao)}`}>
                                      {x.estacao}
                                      {x.proficiencia !== null ? <span className="font-normal opacity-75">{Math.round(x.proficiencia)}</span> : null}
                                    </span>
                                  ) : (
                                    <span className="text-[12px] text-slate-400">sem resultado</span>
                                  )}
                                </td>
                              );
                            })
                          )}
                          <td className="px-5 py-2 text-right">
                            {a.tem_pei ? (
                              <button
                                type="button"
                                onClick={() => setPeiAberto(peiAberto === a.codigo ? null : a.codigo)}
                                aria-expanded={peiAberto === a.codigo}
                                className="rounded-lg border border-[#2563eb] px-2.5 py-1 text-[12.5px] font-semibold text-[#2563eb] transition hover:bg-[#2563eb]/10"
                              >
                                {peiAberto === a.codigo ? "Fechar PEI" : "Abrir PEI"}
                              </button>
                            ) : (
                              <span className="text-[12px] text-slate-400">sem PEI</span>
                            )}
                          </td>
                        </tr>
                        {peiAberto === a.codigo && (
                          <tr>
                            <td colSpan={2 + Math.max(1, componentesDosAlunos.length)} className="border-t border-slate-200 bg-blue-50/40 px-5 py-3">
                              <PeiDoAluno turmaId={turmaId} codigo={a.codigo} nome={a.nome} />
                            </td>
                          </tr>
                        )}
                      </Fragment>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="px-5 py-4 text-slate-500">Não encontrei alunos para esta turma.</p>
            )}
          </section>
    </>
  );

  return (
    <div className="h-full overflow-y-auto px-3 py-4 sm:px-5 sm:py-6">
      {/* relative z-10: acima das ondas da marca (BrandBackdrop, z-[5]); o painel é sólido e quase as esconde. */}
      <div className="relative z-10 mx-auto w-full max-w-[1280px] rounded-2xl border border-slate-200 bg-[#f2f4f8] text-[13.5px] text-slate-800 shadow-[0_18px_50px_-20px_rgba(30,58,138,0.45)]">
        <div className="h-1.5 rounded-t-2xl bg-gradient-to-r from-[#1e3a8a] via-[#2563eb] to-[#60a5fa]" />
        <div className="space-y-5 p-4 sm:p-6">
          <nav className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[13px]" aria-label="Caminho">
            {voltar}
            <span aria-hidden="true" className="text-slate-300">/</span>
            <span className="font-medium text-slate-700">{t.nome}</span>
          </nav>

          <header className="flex flex-wrap items-end justify-between gap-3">
            <div className="min-w-0">
              <h1 className="flex flex-wrap items-center gap-2 text-[26px] font-bold tracking-tight text-slate-900">
                {t.nome}
                {t.demonstracao ? (
                  <span className="rounded-full border border-amber-200 bg-amber-50 px-2 py-0.5 text-[11.5px] font-medium text-amber-800">
                    demonstração
                  </span>
                ) : null}
              </h1>
              <p className="text-slate-500">{detalhes}</p>
            </div>
            <Link
              href="/banco-de-questoes"
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-[13px] font-medium text-slate-700 hover:border-slate-400 hover:bg-slate-50"
            >
              Banco de questões
            </Link>
          </header>

          {temPratica ? (
            <>
              <AbasDaTurma aba={aba} chip={chip} aoTrocar={(nova) => irPara(nova)} />
              {aba === "turma" ? (
                <div role="tabpanel" id="painel-turma" aria-labelledby="aba-turma" className="space-y-5">
                  {conteudoDaTurma}
                </div>
              ) : (
                <DescritoresDaTurma.Provider value={turmaId}>
                <div role="tabpanel" id="painel-pratica" aria-labelledby="aba-pratica" className="space-y-5">
                  <PraticaDaTurma turmaId={turmaId} />
                  <Acompanhamento
                    turmaId={turmaId}
                    ver={ver}
                    aoTrocar={(v) => irPara("pratica", v)}
                    abrirNovoQuiz={novoQuiz}
                    estacoes={(pagina.alunos ?? []).map((a) => ({ codigo: a.codigo, estacoes: a.estacoes }))}
                  />
                </div>
                </DescritoresDaTurma.Provider>
              )}
            </>
          ) : (
            conteudoDaTurma
          )}
        </div>
      </div>
    </div>
  );
}

type Aba = "turma" | "pratica";

/** O chip da aba "Prática no Tutor": "N quizzes abertos", ou "pronta", ou nada (R1.3). Uma busca ao abrir a página. */
function useChipDaPratica(turmaId: string, ativa: boolean): string | null {
  const [chip, setChip] = useState<string | null>(null);
  useEffect(() => {
    if (!ativa) return;
    let vivo = true;
    professor
      .resumo(turmaId)
      .then((r) => {
        if (!vivo) return;
        if (r.quizzes_abertos > 0) setChip(r.quizzes_abertos === 1 ? "1 quiz aberto" : `${r.quizzes_abertos} quizzes abertos`);
        else setChip(r.pronta ? "pronta" : null);
      })
      .catch(() => vivo && setChip(null));
    return () => {
      vivo = false;
    };
  }, [turmaId, ativa]);
  return chip;
}

const ABAS_DA_TURMA: { id: Aba; rotulo: string }[] = [
  { id: "turma", rotulo: "Estações e alunos" },
  { id: "pratica", rotulo: "Prática no Tutor" },
];

/** As duas abas da página da turma, com as setas ←/→ (spec 20261227-1608, D1). */
function AbasDaTurma({ aba, chip, aoTrocar }: { aba: Aba; chip: string | null; aoTrocar: (aba: Aba) => void }) {
  const botoes = useRef<(HTMLButtonElement | null)[]>([]);
  function teclas(e: React.KeyboardEvent, i: number) {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    e.preventDefault();
    const proxima = (i + (e.key === "ArrowRight" ? 1 : -1) + ABAS_DA_TURMA.length) % ABAS_DA_TURMA.length;
    aoTrocar(ABAS_DA_TURMA[proxima].id);
    botoes.current[proxima]?.focus();
  }
  return (
    <div role="tablist" aria-label="Partes da turma" className="flex flex-wrap gap-1 border-b border-slate-300">
      {ABAS_DA_TURMA.map((a, i) => {
        const ativa = aba === a.id;
        return (
          <button
            key={a.id}
            ref={(el) => {
              botoes.current[i] = el;
            }}
            id={`aba-${a.id}`}
            type="button"
            role="tab"
            aria-selected={ativa}
            aria-controls={`painel-${a.id}`}
            tabIndex={ativa ? 0 : -1}
            onClick={() => aoTrocar(a.id)}
            onKeyDown={(e) => teclas(e, i)}
            className={`-mb-px flex items-center gap-2 rounded-t-xl border-b-[3px] px-4 py-2.5 text-[15px] ${
              ativa ? "border-[#2563eb] bg-white font-semibold text-[#1d4ed8]" : "border-transparent text-slate-600 hover:text-slate-900"
            }`}
          >
            {a.rotulo}
            {a.id === "pratica" && chip ? (
              <span className="rounded-full border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-[11.5px] font-medium text-emerald-800">
                {chip}
              </span>
            ) : null}
          </button>
        );
      })}
    </div>
  );
}

"use client";

/**
 * fork (EduTrilha): o EduTrilha na página do aluno (spec 20261227-1532, R1 e D1). "No EduTrilha": estação, nível,
 * proficiência e acertos da última avaliação, com a evolução. "Avaliação × prática": por descritor, o acerto na
 * última avaliação ao lado do acerto na prática, com o sinal onde o professor deve olhar.
 */

import type { EduTrilhaDoAluno, PaginaDoAluno } from "../api";
import { Descritor } from "../Descritor";
import { COMPONENTE_NOME, pct } from "./visual";

/** Cor da estação (padrão de desempenho do Saeb), sempre com o nome escrito: a cor só reforça. */
export function corDaEstacao(nome: string): string {
  const n = (nome || "").toLowerCase();
  if (n.startsWith("insuf")) return "border-rose-200 bg-rose-50 text-rose-800";
  if (n.startsWith("bás") || n.startsWith("bas")) return "border-amber-200 bg-amber-50 text-amber-800";
  if (n.startsWith("prof")) return "border-blue-200 bg-blue-50 text-blue-800";
  if (n.startsWith("avan")) return "border-emerald-200 bg-emerald-50 text-emerald-800";
  return "border-slate-200 bg-slate-50 text-slate-700";
}

function data(iso: string | null): string {
  return iso ? new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "numeric" }) : "";
}

function LinhaDaProficiencia({ pontos }: { pontos: EduTrilhaDoAluno["componentes"][number]["evolucao"] }) {
  const validos = pontos.filter((p) => p.proficiencia !== null) as (typeof pontos[number] & { proficiencia: number })[];
  if (validos.length < 2) return null;
  const L = 520;
  const A = 130;
  const min = Math.min(...validos.map((p) => p.proficiencia)) - 15;
  const max = Math.max(...validos.map((p) => p.proficiencia)) + 15;
  const passo = (L - 80) / (validos.length - 1);
  const xy = validos.map((p, i) => ({ ...p, x: 40 + i * passo, y: 24 + (A - 60) * (1 - (p.proficiencia - min) / (max - min)) }));
  return (
    <svg viewBox={`0 0 ${L} ${A}`} className="mt-2 h-auto w-full" role="img" aria-label="Evolução da proficiência">
      <polyline points={xy.map((p) => `${p.x},${p.y}`).join(" ")} fill="none" stroke="#2563eb" strokeWidth="2.5" />
      {xy.map((p, i) => (
        <g key={i}>
          <circle cx={p.x} cy={p.y} r="4.5" fill="#2563eb" />
          <text x={p.x} y={p.y - 9} fontSize="11" fontWeight="600" textAnchor="middle" fill="#1e3a8a">
            {p.proficiencia.toLocaleString("pt-BR")}
          </text>
          <text x={p.x} y={A - 18} fontSize="10" textAnchor="middle" fill="#64748b">
            {p.avaliacao}
          </text>
          <text x={p.x} y={A - 5} fontSize="10" textAnchor="middle" fill="#334155">
            {p.nome_da_faixa}
          </text>
        </g>
      ))}
    </svg>
  );
}

export function NoEduTrilha({ edutrilha }: { edutrilha: EduTrilhaDoAluno | null | undefined }) {
  return (
    <section aria-label="No EduTrilha" className="rounded-xl border border-slate-200/90 border-l-4 border-l-emerald-500 bg-white p-4 shadow-[0_1px_2px_rgba(15,23,42,0.05)]">
      <h2 className="text-[15px] font-semibold text-slate-900">No EduTrilha</h2>
      {edutrilha === null ? (
        <p className="mt-2 text-[13px] text-slate-500">Não consegui ler as avaliações do EduTrilha agora. O resto da página continua valendo.</p>
      ) : !edutrilha || edutrilha.componentes.length === 0 ? (
        <p className="mt-2 text-[13px] text-slate-500">Este aluno ainda não tem avaliação no EduTrilha.</p>
      ) : (
        <div className="mt-3 grid gap-4 lg:grid-cols-2">
          {edutrilha.componentes.map((c) => {
            const u = c.ultima;
            return (
              <div key={c.componente} className="rounded-lg border border-slate-200 p-3" aria-label={`EduTrilha em ${COMPONENTE_NOME[c.componente] ?? c.componente}`}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-[12px] font-semibold uppercase tracking-wider text-slate-500">{COMPONENTE_NOME[c.componente] ?? c.componente}</span>
                  {u.demonstracao ? (
                    <span className="rounded-full border border-violet-200 bg-violet-50 px-2 py-0.5 text-[11px] font-semibold text-violet-800">demonstração</span>
                  ) : null}
                </div>
                <div className="mt-2 flex flex-wrap items-center gap-3">
                  <span className={`rounded-full border px-3 py-1 text-[15px] font-bold ${corDaEstacao(u.nome_da_faixa)}`}>{u.nome_da_faixa || "—"}</span>
                  {u.nivel !== null ? <span className="text-[13px] text-slate-600">nível {u.nivel}</span> : null}
                  {u.proficiencia !== null ? (
                    <span className="text-[13px] text-slate-600">
                      proficiência <strong className="text-slate-900">{u.proficiencia.toLocaleString("pt-BR")}</strong>
                    </span>
                  ) : null}
                  {u.acertos !== null && u.itens ? (
                    <span className="text-[13px] text-slate-600">
                      <strong className="text-slate-900">
                        {u.acertos} de {u.itens}
                      </strong>{" "}
                      acertos
                    </span>
                  ) : null}
                </div>
                <p className="mt-1 text-[12px] text-slate-500">
                  {u.avaliacao}
                  {u.publicada_em ? ` · publicada em ${data(u.publicada_em)}` : ""}
                </p>
                <LinhaDaProficiencia pontos={c.evolucao} />
              </div>
            );
          })}
        </div>
      )}
    </section>
  );
}

type Linha = {
  descritor: string;
  avaliacao: { itens: number; acertos: number } | null;
  pratica: { certas: number; feitas: number; acerto: number | null } | null;
  sinal: string | null;
};

/** As linhas da tabela: a união das duas fontes, com o sinal e a ordem (sinal, erradas na avaliação, resto). */
export function linhasAvaliacaoXPratica(
  componente: string,
  edutrilha: EduTrilhaDoAluno | null | undefined,
  pratica: PaginaDoAluno["por_descritor"],
): Linha[] {
  const daAvaliacao = edutrilha?.componentes.find((c) => c.componente === componente)?.por_descritor ?? {};
  const daPratica = new Map(pratica.filter((d) => d.componente === componente).map((d) => [d.descritor, d]));
  const codigos = new Set([...Object.keys(daAvaliacao), ...daPratica.keys()]);
  const linhas: Linha[] = [...codigos].map((d) => {
    const a = daAvaliacao[d] ?? null;
    const p = daPratica.get(d);
    const pr = p ? { certas: p.certas, feitas: p.feitas, acerto: p.acerto } : null;
    const errou = a !== null && a.acertos < a.itens;
    let sinal: string | null = null;
    if (errou && (!pr || pr.feitas === 0)) sinal = "Errou na avaliação e ainda não praticou";
    else if (errou && pr && pr.acerto !== null && pr.acerto < 50) sinal = "Errou na avaliação e acerta pouco na prática";
    return { descritor: d, avaliacao: a, pratica: pr, sinal };
  });
  const peso = (l: Linha) => (l.sinal ? 0 : l.avaliacao && l.avaliacao.acertos < l.avaliacao.itens ? 1 : 2);
  return linhas.sort((x, y) => peso(x) - peso(y) || x.descritor.length - y.descritor.length || x.descritor.localeCompare(y.descritor));
}

export function AvaliacaoXPratica({
  edutrilha,
  pratica,
  rotuloDaPratica,
  nomeDaAvaliacao,
}: {
  edutrilha: EduTrilhaDoAluno | null | undefined;
  pratica: PaginaDoAluno["por_descritor"];
  rotuloDaPratica: string;
  nomeDaAvaliacao: (componente: string) => string;
}) {
  const componentes = [...new Set([...(edutrilha?.componentes.map((c) => c.componente) ?? []), ...pratica.map((d) => d.componente)])].sort();
  if (componentes.length === 0) return <p className="p-4 text-slate-500">Sem avaliação no EduTrilha e sem prática no período.</p>;
  return (
    <div className="grid gap-4 p-4 xl:grid-cols-2">
      {componentes.map((c) => {
        const linhas = linhasAvaliacaoXPratica(c, edutrilha, pratica);
        return (
          <div key={c}>
            <div className="mb-1 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">{COMPONENTE_NOME[c] ?? c}</div>
            <table className="w-full text-left text-[13px]">
              <thead className="bg-slate-50 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-2 py-1.5">Descritor</th>
                  <th className="px-2 py-1.5">Na avaliação</th>
                  <th className="px-2 py-1.5">Na prática ({rotuloDaPratica})</th>
                  <th className="px-2 py-1.5">
                    <span className="sr-only">Atenção</span>
                  </th>
                </tr>
              </thead>
              <tbody>
                {linhas.map((l) => (
                  <tr key={l.descritor} data-sinal={l.sinal ? "sim" : "nao"} className={`border-t border-slate-200 ${l.sinal ? "bg-amber-50/60" : ""}`}>
                    <td className="px-2 py-1.5">
                      <Descritor
                        codigo={l.descritor}
                        componente={c}
                        contexto={{ rotulo: `Na prática (${rotuloDaPratica})`, certas: l.pratica?.certas ?? 0, feitas: l.pratica?.feitas ?? 0 }}
                        avaliacao={l.avaliacao ? { rotulo: `No EduTrilha (${nomeDaAvaliacao(c)})`, certas: l.avaliacao.acertos, feitas: l.avaliacao.itens } : undefined}
                      />
                    </td>
                    <td className={`px-2 py-1.5 tabular-nums ${l.avaliacao && l.avaliacao.acertos < l.avaliacao.itens ? "text-rose-700" : "text-slate-700"}`}>
                      {l.avaliacao ? `${l.avaliacao.acertos} de ${l.avaliacao.itens}` : <span className="text-slate-300">—</span>}
                    </td>
                    <td className="px-2 py-1.5 tabular-nums text-slate-700">
                      {l.pratica && l.pratica.feitas ? (
                        <>
                          {l.pratica.certas} de {l.pratica.feitas} <span className="text-slate-400">({pct(l.pratica.acerto)})</span>
                        </>
                      ) : (
                        <span className="text-slate-400">não praticou</span>
                      )}
                    </td>
                    <td className="px-2 py-1.5">
                      {l.sinal ? (
                        <span title={l.sinal} aria-label={l.sinal} className="text-amber-600">
                          ⚠
                        </span>
                      ) : null}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        );
      })}
    </div>
  );
}

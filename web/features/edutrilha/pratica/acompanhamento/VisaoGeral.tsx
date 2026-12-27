"use client";

/** fork (EduTrilha): visão geral do desempenho da turma na prática (spec 20261227-0954, R5). Sem IA: só soma. */

import Link from "next/link";
import { useEffect, useState } from "react";

import { acompanhamento, type Acompanhamento } from "../api";
import { BarraDeAcerto, COMPONENTE_NOME, diaMes, FaixaDeNumeros, LinhaDaEvolucao, Numero, pct, rotuloDoPeriodo, SeloDeAcerto } from "./visual";
import { Descritor } from "../Descritor";

/** As estações atuais dos alunos, da página da turma: para somar o acerto por estação. */
export interface EstacaoDoAluno {
  codigo: string;
  estacoes: { componente: string; estacao: string }[];
}

export function VisaoGeral({ turmaId, periodo, estacoes }: { turmaId: string; periodo: string; estacoes: EstacaoDoAluno[] }) {
  const [dados, setDados] = useState<{ chave: string; v: Acompanhamento } | "erro" | null>(null);
  const chave = `${turmaId}:${periodo}`;
  useEffect(() => {
    let vivo = true;
    acompanhamento
      .visaoGeral(turmaId, periodo)
      .then((v) => {
        // Resposta sem as listas (servidor antigo ou erro): trata como vazia em vez de quebrar a página da turma.
        if (!vivo) return;
        if (!v || !Array.isArray(v.resumo) || !Array.isArray(v.alunos)) return setDados("erro");
        setDados({ chave, v: { ...v, por_descritor: v.por_descritor ?? [], por_semana: v.por_semana ?? [] } });
      })
      .catch(() => vivo && setDados("erro"));
    return () => {
      vivo = false;
    };
  }, [turmaId, periodo, chave]);

  if (dados === "erro") return <p className="p-5">Não consegui abrir o acompanhamento agora.</p>;
  if (!dados || dados.chave !== chave) return <p className="p-5 text-slate-500">Somando as respostas…</p>;
  const v = dados.v;
  const respostas = v.resumo.reduce((a, r) => a + r.respostas, 0);
  const componentes = [...new Set([...v.resumo.map((r) => r.componente), ...v.por_descritor.map((d) => d.componente)])].sort();

  // Acerto por estação: junta aluno → estação (da página da turma) com o acerto do aluno no componente.
  const estacaoDe = new Map(estacoes.map((a) => [a.codigo, a.estacoes]));
  const porEstacao = new Map<string, { componente: string; estacao: string; feitas: number; certas: number }>();
  for (const a of v.alunos) {
    for (const [comp, ac] of Object.entries(a.componentes)) {
      const est = estacaoDe.get(a.codigo)?.find((x) => x.componente === comp)?.estacao || "Sem estação";
      const k = `${comp}:${est}`;
      const atual = porEstacao.get(k) ?? { componente: comp, estacao: est, feitas: 0, certas: 0 };
      atual.feitas += ac.feitas;
      atual.certas += ac.certas;
      porEstacao.set(k, atual);
    }
  }
  const ordemDaEstacao = ["Insuficiente", "Básico", "Proficiente", "Avançado", "Sem estação"];
  const estacoesSomadas = [...porEstacao.values()].sort(
    (a, b) => a.componente.localeCompare(b.componente) || ordemDaEstacao.indexOf(a.estacao) - ordemDaEstacao.indexOf(b.estacao),
  );

  if (respostas === 0)
    return (
      <div className="p-5">
        <p className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-6 text-center text-slate-600">
          Nenhum aluno respondeu questões neste período. Quando a turma praticar, os números aparecem aqui.
        </p>
      </div>
    );

  return (
    <div className="space-y-5 p-4 sm:p-5">
      <FaixaDeNumeros>
        <Numero rotulo="Praticaram" valor={`${v.praticaram} de ${v.total_alunos}`} contexto={`${v.total_alunos - v.praticaram} sem praticar`} />
        <Numero rotulo="Respostas" valor={respostas} />
        {["LP", "MT"].map((c) => {
          const r = v.resumo.find((x) => x.componente === c);
          return (
            <Numero
              key={c}
              rotulo={`Acerto · ${COMPONENTE_NOME[c]}`}
              valor={<span className={r ? "" : "text-slate-400"}>{pct(r?.acerto)}</span>}
              contexto={r ? `${r.certas} de ${r.feitas} na primeira tentativa` : "sem respostas"}
            />
          );
        })}
      </FaixaDeNumeros>

      <div className="grid gap-5 lg:grid-cols-2">
        <div>
          <h3 className="mb-2 text-[13px] font-semibold text-slate-900">Acerto por descritor (do mais fraco ao mais forte)</h3>
          {componentes.map((c) => (
            <div key={c} className="mb-3">
              <div className="mb-1 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">{COMPONENTE_NOME[c] ?? c}</div>
              <ul className="space-y-1.5">
                {v.por_descritor
                  .filter((d) => d.componente === c)
                  .map((d) => (
                    <BarraDeAcerto
                      key={d.descritor}
                      rotulo={<Descritor codigo={d.descritor} componente={c} contexto={{ rotulo: `Na turma (${rotuloDoPeriodo(periodo)})`, certas: d.certas, feitas: d.feitas }} />}
                      acerto={d.acerto}
                      certas={d.certas}
                      feitas={d.feitas}
                    />
                  ))}
              </ul>
            </div>
          ))}
        </div>
        <div className="space-y-5">
          <div>
            <h3 className="mb-2 text-[13px] font-semibold text-slate-900">Acerto por estação</h3>
            <ul className="space-y-1.5">
              {estacoesSomadas.map((e) => (
                <BarraDeAcerto
                  key={`${e.componente}-${e.estacao}`}
                  rotulo={`${e.componente} · ${e.estacao}`}
                  acerto={e.feitas ? Math.round((100 * e.certas) / e.feitas) : null}
                  certas={e.certas}
                  feitas={e.feitas}
                />
              ))}
            </ul>
          </div>
          <div>
            <h3 className="mb-2 text-[13px] font-semibold text-slate-900">Evolução por semana (prática livre)</h3>
            {componentes.map((c) => (
              <div key={c}>
                <div className="text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">{COMPONENTE_NOME[c] ?? c}</div>
                <LinhaDaEvolucao
                  pontos={v.por_semana.filter((s) => s.componente === c).map((s) => ({ rotulo: diaMes(s.semana), acerto: s.acerto }))}
                />
              </div>
            ))}
          </div>
        </div>
      </div>

      <div>
        <h3 className="mb-2 text-[13px] font-semibold text-slate-900">Alunos</h3>
        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="w-full text-left text-[13px]">
            <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-2">Aluno</th>
                <th className="px-3 py-2">Última prática</th>
                <th className="px-3 py-2 text-right">Respostas</th>
                <th className="px-3 py-2">Língua Portuguesa</th>
                <th className="px-3 py-2">Matemática</th>
              </tr>
            </thead>
            <tbody>
              {[...v.alunos]
                .sort((a, b) => Number(b.praticou) - Number(a.praticou) || a.nome.localeCompare(b.nome))
                .map((a) => (
                  <tr key={a.codigo} className={`border-t border-slate-200 ${a.praticou ? "" : "bg-slate-50/70 text-slate-500"}`}>
                    <td className="px-4 py-1.5">
                      <Link href={`/turma/${encodeURIComponent(turmaId)}/aluno/${encodeURIComponent(a.codigo)}`} className="font-medium text-[#1d4ed8] hover:underline">
                        {a.nome}
                      </Link>
                    </td>
                    <td className="px-3 py-1.5">{a.praticou ? diaMes(a.ultima) : "não praticou"}</td>
                    <td className="px-3 py-1.5 text-right tabular-nums">{a.respostas}</td>
                    {["LP", "MT"].map((c) => (
                      <td key={c} className="px-3 py-1.5">
                        {a.componentes[c] ? (
                          <span className="flex items-center gap-1.5">
                            <SeloDeAcerto acerto={a.componentes[c].acerto} />
                            <span className="text-[12px] text-slate-400">
                              {a.componentes[c].certas}/{a.componentes[c].feitas}
                            </span>
                          </span>
                        ) : (
                          <span className="text-slate-300">—</span>
                        )}
                      </td>
                    ))}
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

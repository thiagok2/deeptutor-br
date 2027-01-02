"use client";

/**
 * fork (EduTrilha): a trajetória de um aluno na prática, para o professor (spec 20261227-0954, R6). Nome só nesta
 * tela; nada vai ao modelo. Histórico por quiz (nota em ordem de data) e prática livre por semana, para ver melhoria.
 */

import { TITULO_DA_FOLHA_CLARA } from "@/features/edutrilha/brand/tela";
import { useEffect, useState } from "react";

import { acompanhamento, type PaginaDoAluno as Dados } from "../api";
import {
  BarraDeAcerto,
  Caminho,
  Cartao,
  COMPONENTE_NOME,
  diaMes,
  FaixaDeNumeros,
  LinhaDaEvolucao,
  Numero,
  PainelSolido,
  pct,
  rotuloDoPeriodo,
  SeletorDePeriodo,
} from "./visual";
import { Descritor, DescritoresDaTurma } from "../Descritor";
import { AvaliacaoXPratica, NoEduTrilha } from "./NoEduTrilha";

function PaginaDoAlunoDaTurma({ turmaId, codigo }: { turmaId: string; codigo: string }) {
  const [periodo, setPeriodo] = useState("tudo");
  const [pagina, setPagina] = useState(1);
  const [dados, setDados] = useState<{ chave: string; v: Dados } | "erro" | null>(null);
  const chave = `${turmaId}:${codigo}:${periodo}:${pagina}`;

  useEffect(() => {
    let vivo = true;
    acompanhamento
      .aluno(turmaId, codigo, periodo, pagina)
      .then((v) => vivo && setDados({ chave, v }))
      .catch(() => vivo && setDados("erro"));
    return () => {
      vivo = false;
    };
  }, [turmaId, codigo, periodo, pagina, chave]);

  const voltarTurma = { rotulo: "Turma", href: `/turma/${encodeURIComponent(turmaId)}` };
  if (dados === "erro")
    return (
      <PainelSolido>
        <Caminho passos={[{ rotulo: "← Voltar à conversa", href: "/" }, voltarTurma]} />
        <p>Não consegui abrir este aluno agora, ou ele não é desta turma.</p>
      </PainelSolido>
    );
  if (!dados || dados.chave !== chave)
    return (
      <PainelSolido>
        <p className="text-slate-500">Somando as respostas…</p>
      </PainelSolido>
    );
  const v = dados.v;
  const paginas = Math.max(1, Math.ceil(v.respostas.total / v.respostas.por_pagina));
  const componentes = [...new Set(v.por_descritor.map((d) => d.componente))].sort();
  const doAluno = (componente: string, descritor: string) => {
    const d = v.por_descritor.find((x) => x.componente === componente && x.descritor === descritor);
    return { rotulo: `${v.aluno.nome} (${rotuloDoPeriodo(periodo)})`, certas: d?.certas ?? 0, feitas: d?.feitas ?? 0 };
  };

  return (
    <PainelSolido>
      <Caminho passos={[{ rotulo: "← Voltar à conversa", href: "/" }, { ...voltarTurma, rotulo: v.turma.nome || "Turma" }, { rotulo: v.aluno.nome }]} />
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className={TITULO_DA_FOLHA_CLARA}>{v.aluno.nome}</h1>
          <p className="text-slate-500">Prática no Tutor · {v.turma.nome}</p>
        </div>
        <SeletorDePeriodo valor={periodo} onChange={(p) => (setPagina(1), setPeriodo(p))} />
      </header>

      <NoEduTrilha edutrilha={v.edutrilha} />

      <FaixaDeNumeros>
        <Numero rotulo="Respostas" valor={v.resumo.respostas} contexto={`última em ${diaMes(v.resumo.ultima)}`} />
        <Numero rotulo="Acerto na primeira" valor={pct(v.resumo.acerto)} contexto={`${v.resumo.certas} de ${v.resumo.feitas} questões`} />
        {["LP", "MT"].map((c) => {
          const r = v.resumo.componentes.find((x) => x.componente === c);
          return <Numero key={c} rotulo={COMPONENTE_NOME[c]} valor={pct(r?.acerto)} contexto={r ? `${r.certas} de ${r.feitas}` : "sem respostas"} />;
        })}
      </FaixaDeNumeros>

      <div className="grid gap-5 lg:grid-cols-2">
        <Cartao titulo="Por quiz" extra="nota em cada quiz, em ordem de data" rotulo="Por quiz">
          <div className="p-4">
            {v.quizzes.length ? (
              <ul className="space-y-1.5">
                {v.quizzes.map((q) => (
                  <BarraDeAcerto
                    key={q.id}
                    rotulo={`${diaMes(q.abre_em)} · ${q.nome}`}
                    acerto={q.nota}
                    certas={q.certas}
                    feitas={q.questoes}
                    dica={q.respondidas < q.questoes ? `respondeu ${q.respondidas} de ${q.questoes}` : undefined}
                  />
                ))}
              </ul>
            ) : (
              <p className="text-slate-500">A turma ainda não teve quiz.</p>
            )}
          </div>
        </Cartao>
        <Cartao titulo="Prática livre por semana" rotulo="Prática livre por semana">
          <div className="p-4">
            {componentes.length ? (
              componentes.map((c) => (
                <div key={c}>
                  <div className="text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">{COMPONENTE_NOME[c] ?? c}</div>
                  <LinhaDaEvolucao pontos={v.por_semana.filter((s) => s.componente === c).map((s) => ({ rotulo: diaMes(s.semana), acerto: s.acerto }))} />
                </div>
              ))
            ) : (
              <p className="text-slate-500">Sem prática livre no período.</p>
            )}
          </div>
        </Cartao>
      </div>

      <Cartao titulo="Avaliação × prática por descritor" extra="⚠ errou na avaliação e não praticou, ou acerta pouco na prática" rotulo="Avaliação × prática por descritor">
        <AvaliacaoXPratica
          edutrilha={v.edutrilha}
          pratica={v.por_descritor}
          rotuloDaPratica={rotuloDoPeriodo(periodo)}
          nomeDaAvaliacao={(c) => v.edutrilha?.componentes.find((x) => x.componente === c)?.ultima.avaliacao ?? "última avaliação"}
        />
      </Cartao>

      <Cartao titulo={`Tudo o que respondeu (${v.respostas.total})`} extra={paginas > 1 ? `página ${v.respostas.pagina} de ${paginas}` : undefined} rotulo="Respostas">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-[13px]">
            <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-2">Quando</th>
                <th className="px-3 py-2">Questão</th>
                <th className="px-3 py-2">Marcou</th>
                <th className="px-3 py-2">Certa</th>
                <th className="px-3 py-2">Origem</th>
              </tr>
            </thead>
            <tbody>
              {v.respostas.respostas.map((r, i) => (
                <tr key={`${r.id}-${r.quando}-${i}`} className="border-t border-slate-200">
                  <td className="whitespace-nowrap px-4 py-1.5 text-slate-500">
                    {new Date(r.quando).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}
                  </td>
                  <td className="max-w-[26rem] px-3 py-1.5">
                    <span className="font-mono text-[11.5px] font-semibold text-slate-700">{r.id}</span>{" "}
                    <Descritor codigo={r.descritor} componente={r.componente} contexto={doAluno(r.componente, r.descritor)} />
                    <span className="line-clamp-1 block text-slate-700">{r.enunciado}</span>
                  </td>
                  <td className="px-3 py-1.5">
                    <span className={`rounded-full border px-2 py-0.5 text-[12px] font-semibold ${r.acertou ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-rose-200 bg-rose-50 text-rose-800"}`}>
                      {r.alternativa} {r.acertou ? "✓" : "✗"}
                    </span>
                  </td>
                  <td className="px-3 py-1.5 font-semibold text-emerald-700">{r.gabarito ?? "—"}</td>
                  <td className="px-3 py-1.5 text-slate-600">
                    {r.quiz ? `Quiz: ${r.quiz}` : "Prática livre"}
                    {!r.primeira && !r.quiz ? <span className="text-slate-400"> · refeita</span> : null}
                  </td>
                </tr>
              ))}
              {v.respostas.respostas.length === 0 ? (
                <tr>
                  <td colSpan={5} className="px-4 py-6 text-center text-slate-500">
                    Este aluno ainda não respondeu questões.
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
        {paginas > 1 ? (
          <div className="flex justify-between border-t border-slate-100 px-4 py-2 text-[13px]">
            <button type="button" disabled={pagina <= 1} onClick={() => setPagina((p) => p - 1)} className="text-[#1d4ed8] disabled:text-slate-300">
              ← Mais novas
            </button>
            <button type="button" disabled={pagina >= paginas} onClick={() => setPagina((p) => p + 1)} className="text-[#1d4ed8] disabled:text-slate-300">
              Mais antigas →
            </button>
          </div>
        ) : null}
      </Cartao>
    </PainelSolido>
  );
}

/** As siglas da página usam o ano da turma (spec 20261227-1700, tarefa 19). */
export function PaginaDoAluno({ turmaId, codigo }: { turmaId: string; codigo: string }) {
  return (
    <DescritoresDaTurma.Provider value={turmaId}>
      <PaginaDoAlunoDaTurma turmaId={turmaId} codigo={codigo} />
    </DescritoresDaTurma.Provider>
  );
}

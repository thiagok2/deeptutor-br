"use client";

/**
 * fork (EduTrilha): a visão de um quiz para o professor (spec 20261227-0954, R3): participação, notas, por questão,
 * por descritor e cada aluno, com as alternativas que marcou. Também trocar/sortear (antes da 1ª resposta),
 * encerrar, reabrir e apagar.
 */

import { TITULO_DA_FOLHA_CLARA } from "@/features/edutrilha/brand/tela";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { COMPONENTES, ErroDaPratica, quizProfessor, type VisaoDoQuiz } from "../api";
import { QuestaoAberta } from "../banco/QuestaoAberta";
import { CONQUISTAS } from "../jogo/mensagens";
import { BarraDeAcerto, Caminho, Cartao, FaixaDeNumeros, Numero, PainelSolido, pct, SeloDeAcerto } from "./visual";
import { Descritor, DescritoresDaTurma } from "../Descritor";
import { LinkDoQuiz } from "./LinkDoQuiz";

const SITUACAO: Record<string, string> = { terminou: "Terminou", em_andamento: "Em andamento", nao_comecou: "Não começou" };
const botao = "rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-[12.5px] text-slate-700 hover:bg-slate-50 disabled:opacity-50";

function PaginaDoQuizDaTurma({ turmaId, quizId }: { turmaId: string; quizId: string }) {
  const router = useRouter();
  const [v, setV] = useState<VisaoDoQuiz | "erro" | null>(null);
  const [aberta, setAberta] = useState<string | null>(null);
  const [aluno, setAluno] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  const carregar = useCallback(async () => {
    try {
      setV(await quizProfessor.visao(quizId));
    } catch {
      setV("erro");
    }
  }, [quizId]);
  useEffect(() => {
    let vivo = true;
    quizProfessor
      .visao(quizId)
      .then((r) => vivo && setV(r))
      .catch(() => vivo && setV("erro"));
    return () => {
      vivo = false;
    };
  }, [quizId]);

  async function acao(fazer: () => Promise<unknown>, depois?: () => void) {
    setAviso(null);
    try {
      await fazer();
      if (depois) depois();
      else await carregar();
    } catch (x) {
      setAviso(x instanceof ErroDaPratica ? x.message : "Não consegui agora.");
    }
  }

  const turmaHref = `/turma/${encodeURIComponent(turmaId)}`;
  if (v === "erro")
    return (
      <PainelSolido>
        <Caminho passos={[{ rotulo: "← Turma", href: turmaHref }]} />
        <p>Não consegui abrir este quiz agora.</p>
      </PainelSolido>
    );
  if (!v)
    return (
      <PainelSolido>
        <p className="text-slate-500">Somando as respostas…</p>
      </PainelSolido>
    );
  const q = v.quiz;
  const doAluno = v.alunos.find((a) => a.codigo === aluno) ?? null;
  const usoAberto = v.questoes.find((x) => x.id === aberta) ?? null;
  const doDescritor = (descritor: string) => {
    const d = v.por_descritor.find((x) => x.descritor === descritor);
    return { rotulo: "Neste quiz", certas: d?.certas ?? 0, feitas: d?.feitas ?? 0 };
  };

  return (
    <PainelSolido>
      <Caminho passos={[{ rotulo: "← Voltar à conversa", href: "/" }, { rotulo: v.turma.nome || "Turma", href: turmaHref }, { rotulo: q.nome }]} />
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className={TITULO_DA_FOLHA_CLARA}>{q.nome}</h1>
          <p className="text-slate-500">
            {COMPONENTES[q.componente]} · {q.questoes} questões · {q.estado === "encerrado" ? "encerrado" : `prazo ${new Date(q.fecha_em).toLocaleString("pt-BR", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" })}`}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {q.estado !== "encerrado" ? <LinkDoQuiz turmaId={turmaId} quizId={q.id} nome={q.nome} /> : null}
          {v.pode_mudar ? (
            <button type="button" className={botao} onClick={() => acao(() => quizProfessor.sortear(q.id))}>
              Sortear de novo
            </button>
          ) : null}
          {q.modo_jogo ? (
            <a href={`${turmaHref}/quiz/${encodeURIComponent(q.id)}/podio`} className={`${botao} font-semibold text-[#1d4ed8]`}>
              🏆 Ranking em tela cheia
            </a>
          ) : null}
          {q.estado === "encerrado" ? (
            <button
              type="button"
              className={botao}
              onClick={() => acao(() => quizProfessor.reabrir(q.id, new Date(Date.now() + 7 * 86400000).toISOString()))}
            >
              Reabrir por 7 dias
            </button>
          ) : (
            <button type="button" className={botao} onClick={() => acao(() => quizProfessor.encerrar(q.id))}>
              Encerrar agora
            </button>
          )}
          {v.pode_mudar ? (
            <button type="button" className={`${botao} text-rose-700`} onClick={() => acao(() => quizProfessor.apagar(q.id), () => router.push(turmaHref))}>
              Apagar
            </button>
          ) : null}
        </div>
      </header>
      {q.modo_jogo ? (
        <label className="flex items-start gap-2 text-[13px] text-slate-700">
          <input
            type="checkbox"
            checked={Boolean(q.ranking_para_alunos)}
            onChange={(e) => {
              const ligar = e.target.checked;
              void acao(() => quizProfessor.ranking(q.id, ligar));
            }}
            className="mt-0.5"
          />
          <span>
            Os alunos veem o <strong>ranking (top 5)</strong> quando o quiz fechar
            {q.ranking_para_alunos ? (q.estado === "encerrado" ? " · já estão vendo" : " · aparece quando fechar") : ""}
          </span>
        </label>
      ) : null}
      {aviso ? (
        <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-rose-800">
          {aviso}
        </p>
      ) : null}

      <FaixaDeNumeros>
        <Numero rotulo="Terminaram" valor={`${v.numeros.terminaram} de ${v.numeros.alunos}`} />
        <Numero rotulo="Em andamento" valor={v.numeros.em_andamento} />
        <Numero rotulo="Não começaram" valor={v.numeros.nao_comecaram} />
        <Numero rotulo="Média (quem terminou)" valor={pct(v.numeros.media)} />
      </FaixaDeNumeros>

      <div className="grid gap-5 lg:grid-cols-2">
        <Cartao titulo="Distribuição das notas" rotulo="Distribuição das notas">
          <ul className="space-y-1.5 p-4">
            {v.distribuicao.map((d) => {
              const parte = v.numeros.terminaram ? Math.round((100 * d.alunos) / v.numeros.terminaram) : 0;
              return (
                <li key={d.faixa} className="grid grid-cols-[6rem_1fr_4rem] items-center gap-3">
                  <span className="text-[12.5px] font-medium text-slate-700">{d.faixa}</span>
                  <span className="h-2.5 overflow-hidden rounded-full bg-slate-100" aria-hidden="true">
                    <span className="block h-full rounded-full bg-[#2563eb]" style={{ width: `${parte}%` }} />
                  </span>
                  <span className="text-right text-[12.5px] tabular-nums text-slate-700">
                    {d.alunos} {d.alunos === 1 ? "aluno" : "alunos"}
                  </span>
                </li>
              );
            })}
          </ul>
        </Cartao>
        <Cartao titulo="Acerto por descritor" rotulo="Acerto por descritor">
          <ul className="space-y-1.5 p-4">
            {v.por_descritor.map((d) => (
              <BarraDeAcerto
                key={d.descritor}
                rotulo={<Descritor codigo={d.descritor} componente={q.componente} contexto={doDescritor(d.descritor)} />}
                acerto={d.acerto}
                certas={d.certas}
                feitas={d.feitas}
              />
            ))}
          </ul>
        </Cartao>
      </div>

      <Cartao titulo="Questões do quiz" extra={v.pode_mudar ? "ninguém respondeu ainda: dá para trocar" : undefined} rotulo="Questões do quiz">
        <div className="grid items-start gap-4 p-4 lg:grid-cols-[minmax(0,6fr)_minmax(0,5fr)]">
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-left text-[13px]">
              <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-3 py-2">#</th>
                  <th className="px-3 py-2">Questão</th>
                  <th className="px-3 py-2">Acerto</th>
                  <th className="px-3 py-2">Mais marcada errada</th>
                  {v.pode_mudar ? <th className="px-3 py-2" /> : null}
                </tr>
              </thead>
              <tbody>
                {v.questoes.map((x) => (
                  <tr key={x.id} className={`border-t border-slate-200 ${aberta === x.id ? "bg-blue-50/70" : "hover:bg-slate-50"}`}>
                    <td className="px-3 py-1.5 tabular-nums text-slate-500">{x.posicao}</td>
                    <td className="max-w-[22rem] px-3 py-1.5">
                      <Descritor codigo={x.descritor} componente={q.componente} contexto={doDescritor(x.descritor)} />
                      <button type="button" className="block text-left" onClick={() => setAberta(x.id)}>
                        <span className="line-clamp-1 block text-slate-700">{x.enunciado}</span>
                      </button>
                    </td>
                    <td className="px-3 py-1.5">
                      {x.vezes ? <SeloDeAcerto acerto={x.acerto} /> : <span className="text-slate-400">—</span>}
                      {x.vezes ? <span className="ml-1 text-[11.5px] text-slate-400">{x.certas}/{x.vezes}</span> : null}
                    </td>
                    <td className="px-3 py-1.5">{x.distrator ? `${x.distrator} (${x.alternativas[x.distrator]})` : "—"}</td>
                    {v.pode_mudar ? (
                      <td className="px-3 py-1.5">
                        <button type="button" className={botao} onClick={() => acao(() => quizProfessor.trocar(q.id, x.posicao))}>
                          Trocar
                        </button>
                      </td>
                    ) : null}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white lg:sticky lg:top-4">
            {aberta ? (
              <QuestaoAberta id={aberta} uso={usoAberto && usoAberto.vezes ? usoAberto : null} rotuloDoUso="Neste quiz" />
            ) : (
              <p className="p-6 text-center text-slate-500">Clique numa questão para ver quantos marcaram cada alternativa, o gabarito e a resolução.</p>
            )}
          </div>
        </div>
      </Cartao>

      <Cartao titulo="Alunos" extra="clique num aluno para ver o que marcou" rotulo="Alunos do quiz">
        <div className="grid items-start gap-4 p-4 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-left text-[13px]">
              <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-3 py-2">Aluno</th>
                  <th className="px-3 py-2">Situação</th>
                  <th className="px-3 py-2">Nota</th>
                  {q.modo_jogo ? (
                    <>
                      <th className="px-3 py-2">Pontos</th>
                      <th className="px-3 py-2" title="Maior sequência de acertos">Seq.</th>
                      <th className="px-3 py-2">Conquistas</th>
                    </>
                  ) : null}
                </tr>
              </thead>
              <tbody>
                {v.alunos.map((a) => (
                  <tr
                    key={a.codigo}
                    className={`cursor-pointer border-t border-slate-200 ${aluno === a.codigo ? "bg-blue-50/70" : a.situacao === "nao_comecou" ? "text-slate-400" : "hover:bg-slate-50"}`}
                    onClick={() => setAluno(a.codigo)}
                  >
                    <td className="px-3 py-1.5 font-medium">
                      <button type="button" onClick={() => setAluno(a.codigo)} className="text-left">
                        {a.nome}
                      </button>
                    </td>
                    <td className="px-3 py-1.5">
                      {SITUACAO[a.situacao]}
                      {a.situacao === "em_andamento" ? <span className="text-slate-500"> · {a.respondidas}/{q.questoes}</span> : null}
                    </td>
                    <td className="px-3 py-1.5">{a.nota !== null ? <SeloDeAcerto acerto={a.nota} /> : <span className="text-slate-300">—</span>}</td>
                    {q.modo_jogo ? (
                      <>
                        <td className="px-3 py-1.5 font-semibold tabular-nums text-[#1d4ed8]">{a.respondidas ? a.pontos ?? 0 : "—"}</td>
                        <td className="px-3 py-1.5 tabular-nums">{a.respondidas ? a.maior_sequencia ?? 0 : "—"}</td>
                        <td className="px-3 py-1.5 text-[15px]">
                          {(a.conquistas ?? []).map((c) => (
                            <span key={c} title={CONQUISTAS[c]?.nome ?? c} aria-label={CONQUISTAS[c]?.nome ?? c} className="mr-0.5">
                              {CONQUISTAS[c]?.icone ?? "⭐"}
                            </span>
                          ))}
                        </td>
                      </>
                    ) : null}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white">
            {doAluno ? (
              <div className="p-4">
                <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2">
                  <h3 className="text-[14px] font-semibold text-slate-900">{doAluno.nome}</h3>
                  <a href={`${turmaHref}/aluno/${encodeURIComponent(doAluno.codigo)}`} className="text-[12.5px] text-[#1d4ed8] hover:underline">
                    página do aluno →
                  </a>
                </div>
                <p className="mb-2 text-[12.5px] text-slate-500">
                  {doAluno.certas} certas de {doAluno.respondidas} respondidas ({q.questoes} no quiz)
                </p>
                <ol className="space-y-1.5">
                  {v.questoes.map((x) => {
                    const r = doAluno.respostas[x.id];
                    return (
                      <li key={x.id} className="flex items-start gap-2 rounded-lg border border-slate-200 px-3 py-1.5">
                        <span className="w-5 text-right tabular-nums text-slate-400">{x.posicao}</span>
                        <span className="min-w-0 flex-1">
                          <Descritor codigo={x.descritor} componente={q.componente} contexto={doDescritor(x.descritor)} />
                          <button type="button" onClick={() => setAberta(x.id)} className="block text-left">
                            <span className="line-clamp-1 block text-[12.5px] text-slate-700">{x.enunciado}</span>
                          </button>
                        </span>
                        {r ? (
                          <span className={`rounded-full border px-2 py-0.5 text-[12px] font-semibold ${r.acertou ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-rose-200 bg-rose-50 text-rose-800"}`}>
                            {r.alternativa} {r.acertou ? "✓" : `✗ (certa: ${x.gabarito})`}
                          </span>
                        ) : (
                          <span className="text-[12px] text-slate-400">não respondeu</span>
                        )}
                      </li>
                    );
                  })}
                </ol>
              </div>
            ) : (
              <p className="p-6 text-center text-slate-500">Escolha um aluno para ver cada questão que marcou.</p>
            )}
          </div>
        </div>
      </Cartao>
    </PainelSolido>
  );
}

/** As siglas da página usam o ano da turma (spec 20261227-1700, tarefa 19). */
export function PaginaDoQuiz({ turmaId, quizId }: { turmaId: string; quizId: string }) {
  return (
    <DescritoresDaTurma.Provider value={turmaId}>
      <PaginaDoQuizDaTurma turmaId={turmaId} quizId={quizId} />
    </DescritoresDaTurma.Provider>
  );
}

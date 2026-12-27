"use client";

/**
 * fork (EduTrilha): os quizzes da turma (spec 20261227-0954, R1 e R3.5): lista, comparação e criação. A criação
 * sorteia (primeiro o que a turma ainda não fez) ou usa as questões marcadas no banco de questões.
 */

import Link from "next/link";
import { Fragment, useCallback, useEffect, useState } from "react";

import { CHAVE_DAS_MARCADAS } from "../banco/BancoDeQuestoes";
import { COMPONENTES, ErroDaPratica, professor, quizProfessor, type QuizDaTurma, type QuizNaTela } from "../api";
import { BarraDeAcerto, diaMes, SeloDeAcerto } from "./visual";
import { SiglaDoDescritor } from "../SiglaDoDescritor";

const campo = "rounded-lg border border-slate-300 bg-white px-2 py-1 text-[13px]";
const ESTADO: Record<string, { rotulo: string; cor: string }> = {
  aberto: { rotulo: "Aberto", cor: "border-emerald-200 bg-emerald-50 text-emerald-800" },
  agendado: { rotulo: "Agendado", cor: "border-blue-200 bg-blue-50 text-blue-800" },
  encerrado: { rotulo: "Encerrado", cor: "border-slate-200 bg-slate-100 text-slate-600" },
};

/** "AAAA-MM-DDTHH:MM" local, para o campo datetime-local. */
function local(d: Date): string {
  const z = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}T${z(d.getHours())}:${z(d.getMinutes())}`;
}

/** "AAAA-MM-DD" local, para o campo date. */
function diaLocal(d: Date): string {
  return local(d).slice(0, 10);
}

export type OpcaoDePrazo = "dia" | "semana" | "data";

/** O prazo do quiz pela opção escolhida (spec 20261227-1532, D7): +24 h, +7 dias, ou 23h59 do dia escolhido. */
export function calcularPrazo(abre: Date, opcao: OpcaoDePrazo, dia: string): Date | null {
  if (opcao === "dia") return new Date(abre.getTime() + 86400000);
  if (opcao === "semana") return new Date(abre.getTime() + 7 * 86400000);
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(dia);
  if (!m) return null;
  return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]), 23, 59, 0, 0);
}

function fraseDoPrazo(d: Date): string {
  const dia = d.toLocaleDateString("pt-BR", { weekday: "short", day: "2-digit", month: "2-digit" });
  const hora = d.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }).replace(":", "h");
  return `Fecha em ${dia}, às ${hora}`;
}

function NovoQuiz({ turmaId, marcadas, aoCriar, aoCancelar }: { turmaId: string; marcadas: string[]; aoCriar: (q: QuizNaTela) => void; aoCancelar: () => void }) {
  const agora = new Date();
  const [nome, setNome] = useState("");
  const [componente, setComponente] = useState(marcadas[0]?.includes("LP") ? "LP" : "MT");
  const [descritores, setDescritores] = useState<string[]>([]);
  const [opcoes, setOpcoes] = useState<{ codigo: string; descricao: string; questoes: number }[]>([]);
  const [quantidade, setQuantidade] = useState(10);
  const [modoJogo, setModoJogo] = useState(true);
  const [rankingParaAlunos, setRankingParaAlunos] = useState(false);
  const [abre, setAbre] = useState(local(agora));
  const [opcaoPrazo, setOpcaoPrazo] = useState<OpcaoDePrazo>("dia");
  const [diaDoPrazo, setDiaDoPrazo] = useState(diaLocal(new Date(agora.getTime() + 86400000)));
  const prazo = calcularPrazo(new Date(abre), opcaoPrazo, diaDoPrazo);
  const prazoValido = prazo !== null && prazo.getTime() > new Date(abre).getTime();
  const [erro, setErro] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);

  useEffect(() => {
    professor
      .descritores(componente, turmaId)
      .then((r) => setOpcoes(r.descritores))
      .catch(() => setOpcoes([]));
    setDescritores([]);
  }, [componente, turmaId]);

  async function criar(e: React.FormEvent) {
    e.preventDefault();
    setErro(null);
    setOcupado(true);
    try {
      const r = await quizProfessor.criar(turmaId, {
        nome,
        componente,
        descritores,
        quantidade,
        abre_em: new Date(abre).toISOString(),
        fecha_em: (prazo as Date).toISOString(),
        questoes: marcadas.length ? marcadas : undefined,
        modo_jogo: modoJogo,
        ranking_para_alunos: modoJogo && rankingParaAlunos,
      });
      aoCriar(r.quiz);
    } catch (x) {
      setErro(x instanceof ErroDaPratica ? x.message : "Não consegui criar o quiz agora.");
    } finally {
      setOcupado(false);
    }
  }

  return (
    <form onSubmit={criar} className="space-y-3 rounded-lg border-2 border-[#2563eb]/30 bg-blue-50/40 p-4" aria-label="Novo quiz">
      <h3 className="text-[14px] font-semibold text-slate-900">Novo quiz</h3>
      {marcadas.length ? (
        <p className="text-[12.5px] text-slate-600">
          Com as {marcadas.length} questões marcadas no banco de questões ({marcadas.join(", ")}).
        </p>
      ) : null}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <label className="flex flex-col gap-1 text-[12.5px] font-medium text-slate-700 sm:col-span-2">
          Nome
          <input required maxLength={80} value={nome} onChange={(e) => setNome(e.target.value)} className={campo} placeholder="Ex.: Porcentagem — semana 1" />
        </label>
        <label className="flex flex-col gap-1 text-[12.5px] font-medium text-slate-700">
          Componente
          <select value={componente} onChange={(e) => setComponente(e.target.value)} className={campo} disabled={marcadas.length > 0}>
            {Object.entries(COMPONENTES).map(([s, n]) => (
              <option key={s} value={s}>
                {n}
              </option>
            ))}
          </select>
        </label>
        {!marcadas.length ? (
          <label className="flex flex-col gap-1 text-[12.5px] font-medium text-slate-700">
            Questões
            <input type="number" min={5} max={30} value={quantidade} onChange={(e) => setQuantidade(Number(e.target.value))} className={campo} />
          </label>
        ) : null}
        <label className="flex flex-col gap-1 text-[12.5px] font-medium text-slate-700">
          Abre em
          <input type="datetime-local" value={abre} onChange={(e) => setAbre(e.target.value)} className={campo} />
        </label>
        <fieldset className="flex flex-col gap-1 text-[12.5px] font-medium text-slate-700">
          <legend>Prazo</legend>
          <div role="radiogroup" aria-label="Prazo" className="flex flex-wrap gap-1.5">
            {(
              [
                ["dia", "1 dia"],
                ["semana", "1 semana"],
                ["data", "Outra data"],
              ] as const
            ).map(([valor, rotulo]) => (
              <button
                key={valor}
                type="button"
                role="radio"
                aria-checked={opcaoPrazo === valor}
                onClick={() => setOpcaoPrazo(valor)}
                className={`rounded-full border px-3 py-1 text-[12.5px] ${
                  opcaoPrazo === valor ? "border-[#2563eb] bg-[#2563eb] text-white" : "border-slate-300 bg-white text-slate-700 hover:border-slate-400"
                }`}
              >
                {rotulo}
              </button>
            ))}
          </div>
          {opcaoPrazo === "data" ? (
            <input
              type="date"
              aria-label="Dia do prazo"
              value={diaDoPrazo}
              min={abre.slice(0, 10)}
              onChange={(e) => setDiaDoPrazo(e.target.value)}
              className={campo}
            />
          ) : null}
          <span className={`text-[12px] font-normal ${prazoValido ? "text-slate-500" : "text-rose-700"}`} aria-live="polite">
            {prazoValido ? fraseDoPrazo(prazo as Date) : "O prazo tem de ser depois da abertura."}
          </span>
        </fieldset>
      </div>
      <label className="flex items-start gap-2 text-[13px] text-slate-700">
        <input type="checkbox" checked={modoJogo} onChange={(e) => setModoJogo(e.target.checked)} className="mt-0.5" />
        <span>
          <strong>Modo jogo</strong>: pontos, sequência de acertos, intervalos animados e a posição de cada aluno na turma
          (sem nomes para os alunos).
        </span>
      </label>
      {modoJogo ? (
        <label className="-mt-1 ml-6 flex items-start gap-2 text-[13px] text-slate-700">
          <input
            type="checkbox"
            checked={rankingParaAlunos}
            onChange={(e) => setRankingParaAlunos(e.target.checked)}
            className="mt-0.5"
          />
          <span>
            Os alunos veem o <strong>ranking (top 5)</strong> quando o quiz fechar, com o primeiro nome e a inicial do
            sobrenome. Dá para mudar depois.
          </span>
        </label>
      ) : null}
      {!marcadas.length ? (
        <fieldset>
          <legend className="text-[12.5px] font-medium text-slate-700">Assuntos (nenhum marcado = todos do componente)</legend>
          <div className="mt-1 flex max-h-40 flex-wrap gap-1.5 overflow-y-auto">
            {opcoes.map((d) => {
              const marcado = descritores.includes(d.codigo);
              return (
                <button
                  key={d.codigo}
                  type="button"
                  aria-pressed={marcado}
                  title={d.descricao}
                  onClick={() => setDescritores((ds) => (marcado ? ds.filter((x) => x !== d.codigo) : [...ds, d.codigo]))}
                  className={`rounded-full border px-2.5 py-0.5 text-[12px] ${marcado ? "border-[#2563eb] bg-[#2563eb] text-white" : "border-slate-300 bg-white text-slate-700 hover:border-slate-400"}`}
                >
                  {d.codigo} ({d.questoes})
                </button>
              );
            })}
          </div>
        </fieldset>
      ) : null}
      {erro ? (
        <p role="alert" className="text-[13px] text-red-700">
          {erro}
        </p>
      ) : null}
      <div className="flex gap-2">
        <button type="submit" disabled={ocupado || !prazoValido} className="rounded-lg bg-[#2563eb] px-3 py-1.5 text-[13px] font-semibold text-white hover:bg-[#1d4ed8] disabled:opacity-60">
          {marcadas.length ? "Criar quiz" : "Sortear e criar quiz"}
        </button>
        <button type="button" onClick={aoCancelar} className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-[13px] text-slate-700">
          Cancelar
        </button>
      </div>
    </form>
  );
}

export function Quizzes({ turmaId, abrirNovo = false }: { turmaId: string; abrirNovo?: boolean }) {
  const [lista, setLista] = useState<{ quizzes: (QuizDaTurma & { estado: string })[]; total_alunos: number } | "erro" | null>(null);
  const [novo, setNovo] = useState(abrirNovo);
  const [marcadas, setMarcadas] = useState<string[]>(() => {
    if (!abrirNovo || typeof sessionStorage === "undefined") return [];
    try {
      const ids = JSON.parse(sessionStorage.getItem(CHAVE_DAS_MARCADAS) || "[]");
      return Array.isArray(ids) ? ids.filter((x) => typeof x === "string").slice(0, 30) : [];
    } catch {
      return [];
    }
  });

  const carregar = useCallback(async () => {
    try {
      setLista(await quizProfessor.lista(turmaId));
    } catch {
      setLista("erro");
    }
  }, [turmaId]);
  useEffect(() => {
    let vivo = true;
    quizProfessor
      .lista(turmaId)
      .then((r) => vivo && setLista(r))
      .catch(() => vivo && setLista("erro"));
    return () => {
      vivo = false;
    };
  }, [turmaId]);

  if (lista === "erro") return <p className="p-5">Não consegui abrir os quizzes agora.</p>;
  if (!lista) return <p className="p-5 text-slate-500">Carregando os quizzes…</p>;
  const comparaveis = [...lista.quizzes].reverse().filter((q) => q.terminaram > 0);

  return (
    <div className="space-y-4 p-4 sm:p-5">
      {novo ? (
        <NovoQuiz
          turmaId={turmaId}
          marcadas={marcadas}
          aoCancelar={() => setNovo(false)}
          aoCriar={() => {
            sessionStorage.removeItem(CHAVE_DAS_MARCADAS);
            setMarcadas([]);
            setNovo(false);
            void carregar();
          }}
        />
      ) : (
        <button type="button" onClick={() => setNovo(true)} className="rounded-lg bg-[#2563eb] px-3 py-1.5 text-[13px] font-semibold text-white hover:bg-[#1d4ed8]">
          Novo quiz
        </button>
      )}

      {lista.quizzes.length === 0 ? (
        <p className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-6 text-center text-slate-600">
          Esta turma ainda não tem quiz. Um quiz é um conjunto fixo de questões, com prazo, que a turma inteira faz: serve para comparar e
          ver a melhoria.
        </p>
      ) : (
        <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
          <table className="w-full text-left text-[13px]">
            <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-2">Quiz</th>
                <th className="px-3 py-2">Situação</th>
                <th className="px-3 py-2">Prazo</th>
                <th className="px-3 py-2">Participação</th>
                <th className="px-3 py-2">Média</th>
              </tr>
            </thead>
            <tbody>
              {lista.quizzes.map((q) => (
                <tr key={q.id} className="border-t border-slate-200 hover:bg-slate-50">
                  <td className="px-4 py-2">
                    <Link href={`/turma/${encodeURIComponent(turmaId)}/quiz/${encodeURIComponent(q.id)}`} className="font-medium text-[#1d4ed8] hover:underline">
                      {q.nome}
                    </Link>
                    <div className="text-[12px] text-slate-500">
                      {COMPONENTES[q.componente]} · {q.questoes} questões
                      {q.descritores.length ? " · " : null}
                      {q.descritores.map((d, i) => (
                        <Fragment key={d}>
                          {i ? ", " : null}
                          <SiglaDoDescritor codigo={d} componente={q.componente} />
                        </Fragment>
                      ))}
                    </div>
                  </td>
                  <td className="px-3 py-2">
                    <span className={`rounded-full border px-2 py-0.5 text-[12px] font-semibold ${ESTADO[q.estado]?.cor}`}>{ESTADO[q.estado]?.rotulo ?? q.estado}</span>
                  </td>
                  <td className="px-3 py-2">{diaMes(q.fecha_em)}</td>
                  <td className="px-3 py-2 tabular-nums">
                    {q.terminaram} de {lista.total_alunos} terminaram
                    {q.comecaram > q.terminaram ? <span className="text-slate-500"> · {q.comecaram - q.terminaram} em andamento</span> : null}
                  </td>
                  <td className="px-3 py-2">
                    <SeloDeAcerto acerto={q.media} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {comparaveis.length > 1 ? (
        <div>
          <h3 className="mb-2 text-[13px] font-semibold text-slate-900">Comparação (média de quem terminou, em ordem de data)</h3>
          <ul className="space-y-1.5">
            {comparaveis.map((q) => (
              <BarraDeAcerto key={q.id} rotulo={`${diaMes(q.abre_em)} · ${q.nome}`} acerto={q.media} certas={q.terminaram} feitas={lista.total_alunos} dica="alunos que terminaram / alunos da turma" />
            ))}
          </ul>
          <p className="mt-1 text-[11.5px] text-slate-500">À direita: alunos que terminaram / alunos da turma.</p>
        </div>
      ) : null}
    </div>
  );
}

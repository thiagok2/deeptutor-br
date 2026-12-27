"use client";

/** fork (EduTrilha): quais questões a turma mais erra e mais acerta (spec 20261227-0954, R4). Sem IA: só soma. */

import { useEffect, useState } from "react";

import { acompanhamento, COMPONENTES, type UsoDaQuestao } from "../api";
import { QuestaoAberta } from "../banco/QuestaoAberta";
import { rotuloDoPeriodo, SeloDeAcerto } from "./visual";
import { Descritor } from "../Descritor";

const campo = "rounded-lg border border-slate-300 bg-white px-2 py-1 text-[13px]";

export function VisaoDasQuestoes({
  turmaId,
  periodo,
  quizzes = [],
}: {
  turmaId: string;
  periodo: string;
  quizzes?: { id: string; nome: string }[];
}) {
  const [componente, setComponente] = useState("");
  const [ordem, setOrdem] = useState("mais_erradas");
  const [origem, setOrigem] = useState("todas");
  const [lista, setLista] = useState<{ chave: string; questoes: UsoDaQuestao[] } | "erro" | null>(null);
  const [aberta, setAberta] = useState<UsoDaQuestao | null>(null);
  const chave = [turmaId, periodo, componente, ordem, origem].join(":");
  /** O acerto do descritor somando as questões da lista (para o detalhe do descritor). */
  const doDescritor = (comp: string, descritor: string) => {
    const dele = lista && lista !== "erro" ? lista.questoes.filter((x) => x.componente === comp && x.descritor === descritor) : [];
    return {
      rotulo: `Na turma (${rotuloDoPeriodo(periodo)})`,
      certas: dele.reduce((t, x) => t + x.certas, 0),
      feitas: dele.reduce((t, x) => t + x.feitas, 0),
    };
  };

  useEffect(() => {
    let vivo = true;
    acompanhamento
      .questoes(turmaId, { periodo, componente, ordem, origem })
      .then((r) => vivo && setLista({ chave, questoes: r.questoes }))
      .catch(() => vivo && setLista("erro"));
    return () => {
      vivo = false;
    };
  }, [turmaId, periodo, componente, ordem, origem, chave]);

  return (
    <div className="space-y-3 p-4 sm:p-5">
      <div className="flex flex-wrap items-center gap-2">
        <select aria-label="Ordem" value={ordem} onChange={(e) => setOrdem(e.target.value)} className={campo}>
          <option value="mais_erradas">Mais erradas primeiro</option>
          <option value="mais_acertadas">Mais acertadas primeiro</option>
          <option value="mais_vezes">As que mais caíram</option>
        </select>
        <select aria-label="Componente da questão" value={componente} onChange={(e) => setComponente(e.target.value)} className={campo}>
          <option value="">Todos os componentes</option>
          {Object.entries(COMPONENTES).map(([s, n]) => (
            <option key={s} value={s}>
              {n}
            </option>
          ))}
        </select>
        <select aria-label="Origem" value={origem} onChange={(e) => setOrigem(e.target.value)} className={campo}>
          <option value="todas">Prática livre e quizzes</option>
          <option value="livre">Só a prática livre</option>
          <option value="quiz">Só os quizzes</option>
          {quizzes.map((qz) => (
            <option key={qz.id} value={qz.id}>
              Quiz: {qz.nome}
            </option>
          ))}
        </select>
      </div>

      {lista === "erro" ? (
        <p>Não consegui somar as questões agora.</p>
      ) : !lista || lista.chave !== chave ? (
        <p className="text-slate-500">Somando…</p>
      ) : lista.questoes.length === 0 ? (
        <p className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-6 text-center text-slate-600">Nenhuma questão respondida com esses filtros.</p>
      ) : (
        <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,6fr)_minmax(0,5fr)]">
          <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
            <table className="w-full text-left text-[13px]">
              <thead className="bg-slate-50 text-[11.5px] font-semibold uppercase tracking-wider text-slate-500">
                <tr>
                  <th className="px-3 py-2">Questão</th>
                  <th className="px-3 py-2 text-right">Caiu</th>
                  <th className="px-3 py-2 text-right">Alunos</th>
                  <th className="px-3 py-2">Acerto</th>
                  <th className="px-3 py-2">Mais marcada errada</th>
                </tr>
              </thead>
              <tbody>
                {lista.questoes.map((qz) => (
                  <tr
                    key={qz.id}
                    className={`cursor-pointer border-t border-slate-200 ${aberta?.id === qz.id ? "bg-blue-50/70" : "hover:bg-slate-50"}`}
                    onClick={() => setAberta(qz)}
                  >
                    <td className="max-w-[22rem] px-3 py-1.5">
                      <span className="font-mono text-[11.5px] font-semibold text-slate-700">{qz.id}</span>{" "}
                      <Descritor codigo={qz.descritor} componente={qz.componente} contexto={doDescritor(qz.componente, qz.descritor)} />
                      <button type="button" className="block text-left" onClick={() => setAberta(qz)}>
                        <span className="line-clamp-1 block text-slate-700">{qz.enunciado}</span>
                      </button>
                    </td>
                    <td className="px-3 py-1.5 text-right tabular-nums">{qz.vezes}</td>
                    <td className="px-3 py-1.5 text-right tabular-nums">{qz.alunos}</td>
                    <td className="px-3 py-1.5">
                      <SeloDeAcerto acerto={qz.acerto} />
                      {qz.poucas ? <span className="ml-1 text-[11px] text-amber-700">poucas respostas</span> : null}
                    </td>
                    <td className="px-3 py-1.5">{qz.distrator ? `${qz.distrator} (${qz.alternativas[qz.distrator]})` : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="rounded-lg border border-slate-200 bg-white lg:sticky lg:top-4">
            {aberta ? (
              <QuestaoAberta id={aberta.id} uso={aberta} rotuloDoUso="Nesta turma, no período" />
            ) : (
              <p className="p-6 text-center text-slate-500">Clique numa questão para ver as alternativas marcadas, o gabarito e a resolução.</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

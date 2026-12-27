"use client";

/**
 * fork (EduTrilha): uma questão inteira para o professor (spec 20261227-0954, R4.3, R7.2): texto-base, figura,
 * alternativas com quantos marcaram cada uma, gabarito e resolução. Usada no banco de questões, na visão das questões
 * e no quiz. Só professor: o aluno nunca chega a esta tela.
 */

import { useEffect, useState } from "react";

import MarkdownRenderer from "@/components/common/MarkdownRenderer";

import { acompanhamento, ORIGEM_DA_QUESTAO, type QuestaoCompleta, type UsoDaQuestao } from "../api";
import { pct, SeloDeAcerto } from "../acompanhamento/visual";
import { SiglaDoDescritor } from "../SiglaDoDescritor";

function Texto({ conteudo }: { conteudo: string }) {
  return <MarkdownRenderer content={conteudo} variant="prose" className="text-[14px] leading-relaxed text-slate-800" />;
}

export function QuestaoAberta({
  id,
  uso: usoDado,
  rotuloDoUso = "Nas suas turmas",
  acoes,
}: {
  id: string;
  /** Estatística já calculada (ex.: da turma ou do quiz). Sem ela, vale o uso nas turmas do alcance. */
  uso?: UsoDaQuestao | null;
  rotuloDoUso?: string;
  acoes?: (q: QuestaoCompleta) => React.ReactNode;
}) {
  const [dados, setDados] = useState<{ id: string; questao: QuestaoCompleta; uso: UsoDaQuestao | null } | "erro" | null>(null);
  useEffect(() => {
    let vivo = true;
    acompanhamento
      .questao(id)
      .then((r) => vivo && setDados({ id, ...r }))
      .catch(() => vivo && setDados("erro"));
    return () => {
      vivo = false;
    };
  }, [id]);
  if (dados === "erro") return <p className="p-4 text-[13px]">Não consegui abrir esta questão agora.</p>;
  if (!dados || dados.id !== id) return <p className="p-4 text-[13px] text-slate-500">Abrindo a questão…</p>;
  const { questao } = dados;
  const uso = usoDado === undefined ? dados.uso : usoDado;
  const total = uso ? Object.values(uso.alternativas).reduce((a, b) => a + b, 0) : 0;

  return (
    <article aria-label={`Questão ${questao.id}`} className="space-y-3 p-4">
      <div className="flex flex-wrap items-center gap-1.5 text-[12px]">
        <span className="rounded-md bg-slate-900 px-2 py-0.5 font-mono font-semibold text-white">{questao.id}</span>
        <span className="rounded-full border border-blue-200 bg-blue-50 px-2 py-0.5 font-semibold text-blue-800">
          <SiglaDoDescritor codigo={questao.descritor} componente={questao.componente} />
        </span>
        {questao.nivel !== null ? <span className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-slate-700">Nível {questao.nivel}</span> : null}
        <span className="rounded-full border border-slate-200 bg-slate-50 px-2 py-0.5 text-slate-600">{ORIGEM_DA_QUESTAO[questao.origem] ?? questao.origem}</span>
        <span className="text-slate-500">{questao.ano}</span>
      </div>

      {questao.texto_base ? (
        <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
          <Texto conteudo={questao.texto_base} />
        </div>
      ) : null}
      {questao.figura ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={questao.figura} alt={questao.figura_descricao || "Figura da questão"} className="mx-auto max-h-72 max-w-full" />
      ) : null}
      <div className="font-medium">
        <Texto conteudo={questao.enunciado} />
      </div>

      <ul className="space-y-1.5" aria-label="Alternativas">
        {questao.alternativas.map((a) => {
          const certa = a.letra === questao.gabarito;
          const n = uso?.alternativas[a.letra] ?? 0;
          const parte = total ? Math.round((100 * n) / total) : 0;
          return (
            <li
              key={a.letra}
              className={`relative overflow-hidden rounded-lg border px-3 py-2 ${certa ? "border-emerald-300 bg-emerald-50/60" : "border-slate-200 bg-white"}`}
            >
              {uso && total ? (
                <span
                  aria-hidden="true"
                  className={`absolute inset-y-0 left-0 ${certa ? "bg-emerald-200/50" : uso.distrator === a.letra ? "bg-rose-200/50" : "bg-slate-200/50"}`}
                  style={{ width: `${parte}%` }}
                />
              ) : null}
              <span className="relative flex items-start gap-2">
                <span className={`font-semibold ${certa ? "text-emerald-700" : "text-slate-600"}`}>{a.letra})</span>
                <span className="flex-1">{a.texto}</span>
                {certa ? <span className="text-[12px] font-semibold text-emerald-700">gabarito</span> : null}
                {uso && total ? (
                  <span className="text-[12px] tabular-nums text-slate-600">
                    {n} ({parte}%)
                  </span>
                ) : null}
              </span>
            </li>
          );
        })}
      </ul>

      <div className="rounded-lg border-l-4 border-l-[#2563eb] bg-blue-50/50 px-3 py-2">
        <div className="text-[12px] font-semibold uppercase tracking-wider text-[#1d4ed8]">Resolução</div>
        {questao.resolucao ? <Texto conteudo={questao.resolucao} /> : <p className="text-[13px] text-slate-500">Esta questão ainda não tem resolução.</p>}
      </div>

      <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-[13px]">
        <div className="text-[12px] font-semibold uppercase tracking-wider text-slate-500">{rotuloDoUso}</div>
        {uso ? (
          <p className="mt-1">
            Caiu <strong>{uso.vezes}</strong> {uso.vezes === 1 ? "vez" : "vezes"} para <strong>{uso.alunos}</strong>{" "}
            {uso.alunos === 1 ? "aluno" : "alunos"} · acerto <SeloDeAcerto acerto={uso.acerto} />
            {uso.distrator ? (
              <>
                {" "}
                · mais marcada entre as erradas: <strong>{uso.distrator}</strong>
              </>
            ) : null}
            {uso.poucas ? <span className="ml-1 text-amber-700">(poucas respostas: {pct(uso.acerto)} pode enganar)</span> : null}
          </p>
        ) : (
          <p className="mt-1 text-slate-500">Ainda não caiu para nenhum aluno.</p>
        )}
      </div>

      {acoes ? <div className="flex flex-wrap gap-2">{acoes(questao)}</div> : null}
    </article>
  );
}

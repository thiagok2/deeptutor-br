"use client";

/**
 * fork (EduTrilha): o ranking do quiz em tela cheia, para o professor projetar na sala (spec 20261227-1343, R7.3, e
 * spec 20261227-1532, D10). Só do professor; é ele quem decide se mostra os nomes à turma. 3º, 2º e 1º entram em
 * sequência; embaixo, a lista completa, que rola sozinha quando não cabe.
 */

import { useEffect, useRef, useState } from "react";

import { quizProfessor, type LugarNoRanking, type PodioDoQuiz } from "../api";
import { Confete } from "../jogo/Confete";
import { EstilosDoJogo } from "../jogo/Estilos";
import { Ilustracao } from "../jogo/Ilustracoes";
import { NumeroAnimado } from "../jogo/NumeroAnimado";
import { useMovimentoReduzido } from "../jogo/useMovimento";

const ALTURA: Record<number, string> = { 1: "h-44", 2: "h-32", 3: "h-24" };
const COR: Record<number, string> = { 1: "from-amber-300 to-amber-500", 2: "from-slate-200 to-slate-400", 3: "from-orange-300 to-orange-500" };
const ENTRADA: Record<number, number> = { 3: 0.3, 2: 1.1, 1: 1.9 };

export function Podio({ turmaId, quizId }: { turmaId: string; quizId: string }) {
  const [p, setP] = useState<PodioDoQuiz | "erro" | null>(null);
  useEffect(() => {
    let vivo = true;
    quizProfessor
      .podio(quizId)
      .then((r) => vivo && setP(r))
      .catch(() => vivo && setP("erro"));
    return () => {
      vivo = false;
    };
  }, [quizId]);
  const voltar = `/turma/${encodeURIComponent(turmaId)}/quiz/${encodeURIComponent(quizId)}`;

  return (
    <main className="relative z-10 flex h-full flex-col items-center overflow-y-auto bg-gradient-to-b from-[#f7faff] via-[#eef4ff] to-[#dbe7fd] px-4 py-8 text-[#1e3a8a]">
      <EstilosDoJogo />
      <a href={voltar} className="self-start text-[13px] text-[#475569] hover:underline">
        ← Voltar ao quiz
      </a>
      {p === null ? (
        <p className="mt-20 text-[#475569]">Contando os pontos…</p>
      ) : p === "erro" ? (
        <p className="mt-20">Não consegui abrir o ranking agora.</p>
      ) : (
        <>
          <Confete pecas={70} />
          <p className="mt-2 text-[14px] uppercase tracking-[0.2em] text-[#475569]">{p.turma.nome}</p>
          <h1 className="mt-1 text-center text-[34px] font-extrabold">{p.quiz.nome}</h1>
          <Ilustracao momento="fim" className="mt-2" />
          {p.podio.length === 0 ? (
            <p className="mt-10 text-[18px]">Ninguém jogou ainda.</p>
          ) : (
            <ol className="mt-6 flex w-full max-w-3xl items-end justify-center gap-3" aria-label="Pódio">
              {[2, 1, 3]
                .map((lugar) => p.podio.find((x) => x.lugar === lugar))
                .filter((x): x is PodioDoQuiz["podio"][number] => Boolean(x))
                .map((x) => (
                  <li key={x.lugar} className="flex w-1/3 flex-col items-center et-sobe" style={{ animationDelay: `${ENTRADA[x.lugar]}s` }}>
                    <span className="text-center text-[20px] font-bold leading-tight sm:text-[26px]">{x.nome}</span>
                    <span className="mt-1 text-[18px] font-semibold text-amber-600">
                      <NumeroAnimado ate={x.pontos} duracao={1500} /> pts
                    </span>
                    <span className="text-[13px] text-[#475569]">
                      {x.certas} acertos · sequência {x.maior_sequencia}
                    </span>
                    <div className={`mt-2 flex w-full items-start justify-center rounded-t-xl bg-gradient-to-b pt-3 text-[40px] font-black text-white/90 ${ALTURA[x.lugar]} ${COR[x.lugar]}`}>
                      {x.lugar}º
                    </div>
                  </li>
                ))}
            </ol>
          )}
          <p className="mt-6 text-[14px] text-[#475569]">
            {p.jogaram} {p.jogaram === 1 ? "aluno jogou" : "alunos jogaram"} · {p.terminaram} terminaram
          </p>
          {p.ranking && p.ranking.length > 3 ? <ListaDoRanking lista={p.ranking} /> : null}
        </>
      )}
    </main>
  );
}

/** A lista completa (do 1º ao último). Se não couber, rola devagar e volta ao topo, menos com movimento reduzido. */
function ListaDoRanking({ lista }: { lista: LugarNoRanking[] }) {
  const caixa = useRef<HTMLOListElement>(null);
  const reduzido = useMovimentoReduzido();
  useEffect(() => {
    const el = caixa.current;
    if (!el || reduzido) return;
    let pausa = 60; // ~3 s parado no topo e no fim
    const id = window.setInterval(() => {
      if (el.scrollHeight <= el.clientHeight + 2) return;
      if (pausa > 0) {
        pausa -= 1;
        return;
      }
      if (el.scrollTop + el.clientHeight >= el.scrollHeight - 1) {
        el.scrollTop = 0;
        pausa = 60;
      } else el.scrollTop += 1;
    }, 50);
    return () => window.clearInterval(id);
  }, [reduzido, lista]);
  return (
    <section aria-label="Ranking completo" className="mt-6 w-full max-w-2xl">
      <h2 className="mb-2 text-center text-[15px] font-semibold uppercase tracking-[0.15em] text-[#475569]">Ranking</h2>
      <ol ref={caixa} className="max-h-[40vh] overflow-y-auto rounded-2xl border border-[#dbe6fb] bg-white/80 p-2">
        {lista.map((a) => (
          <li
            key={a.lugar}
            className={`flex items-center gap-3 rounded-lg px-3 py-2 text-[18px] ${a.lugar <= 3 ? "font-bold" : ""}`}
          >
            <span className="w-10 text-right tabular-nums text-amber-600">{a.lugar}º</span>
            <span className="flex-1 truncate">{a.nome}</span>
            <span className="tabular-nums">{a.pontos} pts</span>
            <span className="hidden w-24 text-right text-[14px] text-[#475569] sm:inline">{a.certas} acertos</span>
          </li>
        ))}
      </ol>
    </section>
  );
}

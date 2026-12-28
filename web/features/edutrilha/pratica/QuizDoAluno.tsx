"use client";

/**
 * fork (EduTrilha): o quiz do professor na tela do aluno (spec 20261227-0954, R2 e D6). Uma resposta por questão;
 * o gabarito e a resolução aparecem logo depois de confirmar. No fim, o resultado com cada questão.
 * Com modo jogo (spec 20261227-1343): trilha, reação animada, intervalos com a posição na turma e celebração.
 */

import { useCallback, useEffect, useRef, useState } from "react";

import {
  COMPONENTES,
  ErroDaPratica,
  quizAluno,
  type QuestaoPublica,
  type QuizDoAluno as Quiz,
  type Resultado,
  type ResultadoDoQuiz,
} from "./api";
import { CartaoDaQuestao, Texto } from "./CartaoDaQuestao";
import { Celebracao } from "./jogo/Celebracao";
import { SiglaDoDescritor } from "./SiglaDoDescritor";
import { EstilosDoJogo } from "./jogo/Estilos";
import { Ilustracao } from "./jogo/Ilustracoes";
import { Intervalo } from "./jogo/Intervalo";
import { temIntervalo } from "./jogo/mensagens";
import { Reacao } from "./jogo/Reacao";
import { tocar, useSom } from "./jogo/som";
import { TrilhaDoQuiz } from "./jogo/TrilhaDoQuiz";

/** Quizzes abertos e ainda não terminados, o que fecha primeiro na frente (spec 20261227-1638, D2). */
export function pendentes(quizzes: Quiz[]): Quiz[] {
  return quizzes
    .filter((q) => q.estado === "aberto" && !q.terminou)
    .sort((a, b) => new Date(a.fecha_em).getTime() - new Date(b.fecha_em).getTime() || a.nome.localeCompare(b.nome));
}

function hora(d: Date): string {
  return d.getMinutes() ? `${d.getHours()}h${String(d.getMinutes()).padStart(2, "0")}` : `${d.getHours()}h`;
}

/** O prazo em palavras, no fuso do aparelho: "fecha hoje às 18h", "fecha amanhã às 9h", "fecha em 3 dias". */
export function fraseDoPrazo(fechaEm: string, agora: Date = new Date()): string {
  const fecha = new Date(fechaEm);
  const dia = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  const dias = Math.round((dia(fecha) - dia(agora)) / 86400000);
  if (dias <= 0) return `fecha hoje às ${hora(fecha)}`;
  if (dias === 1) return `fecha amanhã às ${hora(fecha)}`;
  if (dias <= 6) return `fecha em ${dias} dias`;
  return `fecha em ${fecha.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" })}`;
}

const rotuloDoBotao = (q: Quiz) => (q.respondidas ? "Continuar o quiz" : "Começar o quiz");

/** O cartão grande do quiz pendente que fecha primeiro (R2.1). O botão recebe o foco ao aparecer. */
export function QuizEmDestaque({ quiz, abrir }: { quiz: Quiz; abrir: (id: string) => void }) {
  const botao = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    botao.current?.focus({ preventScroll: true });
  }, [quiz.id]);
  return (
    <section
      aria-labelledby="quiz-em-destaque"
      className="et-sobe mb-5 overflow-hidden rounded-2xl border border-[#dbe6fb] bg-gradient-to-br from-[#f7faff] to-[#e3ecfd] p-5 text-center text-[#1e3a8a] shadow-[0_12px_32px_-20px_rgba(30,58,138,0.35)]"
    >
      <EstilosDoJogo />
      <Ilustracao momento="indo_bem" className="!h-24 !w-44" />
      <h2 id="quiz-em-destaque" className="mt-1 text-[22px] font-extrabold leading-tight">
        Seu professor mandou um quiz!
      </h2>
      <p className="mt-2 text-[17px] font-semibold">{quiz.nome}</p>
      <p className="text-[14px] text-[#475569]">
        {COMPONENTES[quiz.componente] ?? quiz.componente} · {quiz.questoes} questões
      </p>
      <p className="mt-2 inline-block rounded-full bg-white px-3 py-1 text-[14px] font-semibold ring-1 ring-[#dbe6fb]">⏰ {fraseDoPrazo(quiz.fecha_em)}</p>
      {quiz.respondidas ? (
        <p className="mt-2 text-[14px] text-[#475569]">
          Você respondeu {quiz.respondidas} de {quiz.questoes}
          {quiz.modo_jogo && quiz.pontos ? ` · ⭐ ${quiz.pontos} pontos` : ""}
        </p>
      ) : null}
      <button
        ref={botao}
        type="button"
        onClick={() => abrir(quiz.id)}
        className="mt-4 w-full max-w-xs rounded-xl bg-[#2563eb] px-5 py-3.5 text-[17px] font-bold text-white shadow-md transition hover:bg-[#1d4ed8] focus:outline-none focus-visible:ring-4 focus-visible:ring-[#93c5fd]"
      >
        {rotuloDoBotao(quiz)} →
      </button>
    </section>
  );
}

/** Os outros pendentes, em cartões menores (R2.2). */
export function OutrosPendentes({ quizzes, abrir }: { quizzes: Quiz[]; abrir: (id: string) => void }) {
  if (!quizzes.length) return null;
  return (
    <section aria-label="Outros quizzes para fazer" className="mb-6">
      <h2 className="mb-2 text-[13px] font-semibold uppercase tracking-wide text-[var(--muted-foreground)]">Outros quizzes para fazer</h2>
      <ul className="grid gap-2 sm:grid-cols-2">
        {quizzes.map((q) => (
          <li key={q.id}>
            <button
              type="button"
              onClick={() => abrir(q.id)}
              className="w-full rounded-xl border border-[var(--primary)] bg-[var(--primary)]/5 p-3 text-left"
            >
              <span className="block font-semibold">{q.nome}</span>
              <span className="block text-[13px] text-[var(--muted-foreground)]">
                {COMPONENTES[q.componente] ?? q.componente} · {q.questoes} questões · {fraseDoPrazo(q.fecha_em)}
              </span>
              <span className="mt-1 block text-[13px] font-semibold text-[var(--primary)]">{rotuloDoBotao(q)} →</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** Os quizzes feitos ou encerrados, discretos, para rever (R2.4). */
export function RevisarQuizzes({ quizzes, abrir }: { quizzes: Quiz[]; abrir: (id: string) => void }) {
  const feitos = quizzes.filter((q) => q.terminou || q.estado === "encerrado");
  if (!feitos.length) return null;
  return (
    <section aria-label="Rever quizzes" className="mt-8">
      <h2 className="mb-1 text-[12px] font-semibold uppercase tracking-wide text-[var(--muted-foreground)]">Rever quizzes</h2>
      <ul className="divide-y divide-[var(--border)] rounded-xl border border-[var(--border)]">
        {feitos.map((q) => (
          <li key={q.id}>
            <button
              type="button"
              onClick={() => abrir(q.id)}
              className="flex w-full flex-wrap items-center justify-between gap-x-3 px-3 py-2 text-left text-[13.5px] hover:bg-[var(--muted)]/40"
            >
              <span className="font-medium">{q.nome}</span>
              <span className="text-[var(--muted-foreground)]">
                {q.terminou ? `Feito: ${q.certas ?? 0} de ${q.questoes}` : `Encerrado · respondeu ${q.respondidas} de ${q.questoes}`}
                {q.modo_jogo && q.pontos ? ` · ⭐ ${q.pontos}` : ""}
                <span className="ml-2 font-semibold text-[var(--primary)]">Ver resultado →</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

type Tela =
  | { tipo: "carregando" }
  | { tipo: "questao"; questao: QuestaoPublica; numero: number; total: number; nome: string }
  | { tipo: "intervalo"; numero: number; total: number }
  | { tipo: "resultado"; r: ResultadoDoQuiz; encerrado: boolean };

export function QuizDoAluno({ quizId, voltar, tratar }: { quizId: string; voltar: () => void; tratar: (x: unknown) => void }) {
  const [tela, setTela] = useState<Tela>({ tipo: "carregando" });
  const [escolha, setEscolha] = useState<string | null>(null);
  const [resultado, setResultado] = useState<Resultado | null>(null);
  const [ocupado, setOcupado] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  // Jogo (só quando o quiz tem modo jogo).
  const [modoJogo, setModoJogo] = useState(false);
  const [acertos, setAcertos] = useState<boolean[]>([]);
  const [pontosNoIntervalo, setPontosNoIntervalo] = useState(0);
  const [ultimaDificil, setUltimaDificil] = useState(false);
  const [reacao, setReacao] = useState<Resultado | null>(null);
  const [som, alternarSom] = useSom();
  const semeado = useRef(false);

  const mostrarResultado = useCallback(
    async (encerrado: boolean) => {
      try {
        const r = await quizAluno.resultado(quizId);
        if (r.jogo && r.respondidas >= r.total) tocar("fim");
        setTela({ tipo: "resultado", r, encerrado });
      } catch (x) {
        tratar(x);
      }
    },
    [quizId, tratar],
  );

  const seguir = useCallback(async () => {
    setOcupado(true);
    setAviso(null);
    try {
      const r = await quizAluno.proxima(quizId);
      setEscolha(null);
      setResultado(null);
      setReacao(null);
      if (r.quiz.modo_jogo && !semeado.current) {
        // Quem volta no meio do quiz: a trilha e os pontos começam de onde parou.
        semeado.current = true;
        setModoJogo(true);
        try {
          const feito = await quizAluno.resultado(quizId);
          setAcertos(feito.questoes.filter((x) => x.respondida).map((x) => Boolean(x.acertou)));
          setPontosNoIntervalo(feito.jogo?.pontos ?? 0);
        } catch {
          /* começa do zero na tela; o servidor tem os pontos certos */
        }
      }
      if (r.questao) setTela({ tipo: "questao", questao: r.questao, numero: r.numero ?? r.respondidas + 1, total: r.total, nome: r.quiz.nome });
      else await mostrarResultado(Boolean(r.encerrado));
    } catch (x) {
      tratar(x);
    } finally {
      setOcupado(false);
    }
  }, [quizId, mostrarResultado, tratar]);

  useEffect(() => {
    void seguir();
  }, [seguir]);

  async function confirmar() {
    if (tela.tipo !== "questao" || !escolha) return;
    setOcupado(true);
    setAviso(null);
    try {
      const r = await quizAluno.responder(quizId, tela.questao.questao, escolha);
      setResultado(r);
      if (r.jogo) {
        setAcertos((a) => [...a, r.acertou]);
        setUltimaDificil(Boolean(r.acertou && r.jogo.dificil));
        setReacao(r);
        tocar(r.acertou ? (r.jogo.dificil ? "dificil" : "acerto") : "erro");
      }
    } catch (x) {
      if (x instanceof ErroDaPratica && x.status === 409) {
        setAviso(x.message);
        await mostrarResultado(x.message.includes("encerrado"));
      } else tratar(x);
    } finally {
      setOcupado(false);
    }
  }

  function depoisDaQuestao() {
    if (tela.tipo === "questao" && modoJogo && temIntervalo(tela.numero, tela.total)) {
      setReacao(null);
      setTela({ tipo: "intervalo", numero: tela.numero, total: tela.total });
    } else void seguir();
  }

  const fecharReacao = useCallback(() => setReacao(null), []);

  const cabecalho = (
    <div className="flex items-center justify-between gap-2">
      <button type="button" onClick={voltar} className="text-[13px] font-semibold text-[var(--primary)]">
        ← Voltar à prática
      </button>
      {modoJogo ? (
        <button
          type="button"
          onClick={alternarSom}
          aria-pressed={som}
          aria-label={som ? "Desligar o som" : "Ligar o som"}
          className="rounded-full border border-[var(--border)] px-2.5 py-1 text-[15px]"
        >
          {som ? "🔈" : "🔇"}
        </button>
      ) : null}
    </div>
  );
  const estilos = modoJogo ? <EstilosDoJogo /> : null;

  if (tela.tipo === "carregando") return <p className="mt-6 text-center text-[14px]">Abrindo o quiz…</p>;

  if (tela.tipo === "intervalo")
    return (
      <section aria-label="Intervalo do quiz">
        {estilos}
        {cabecalho}
        <TrilhaDoQuiz resultados={acertos} total={tela.total} />
        <Intervalo
          quizId={quizId}
          acertos={acertos}
          ultimaDificil={ultimaDificil}
          pontosAntes={pontosNoIntervalo}
          numero={tela.numero}
          total={tela.total}
          continuar={(p) => {
            setPontosNoIntervalo(p);
            void seguir();
          }}
        />
      </section>
    );

  if (tela.tipo === "questao") {
    const ultima = tela.numero >= tela.total;
    return (
      <section aria-label={`Quiz ${tela.nome}`}>
        {estilos}
        {cabecalho}
        <h2 className="mt-2 text-[18px] font-semibold">{tela.nome}</h2>
        {modoJogo ? (
          <TrilhaDoQuiz resultados={acertos} total={tela.total} />
        ) : (
          <div className="mt-2 h-2 overflow-hidden rounded-full bg-[var(--muted)]" aria-hidden="true">
            <div className="h-full bg-[var(--primary)]" style={{ width: `${Math.round((100 * (tela.numero - 1)) / tela.total)}%` }} />
          </div>
        )}
        {reacao?.jogo ? <Reacao acertou={reacao.acertou} lance={reacao.jogo} fechar={fecharReacao} /> : null}
        <CartaoDaQuestao
          questao={tela.questao}
          escolha={escolha}
          escolher={setEscolha}
          resultado={resultado}
          ocupado={ocupado}
          confirmar={() => void confirmar()}
          seguir={depoisDaQuestao}
          rotuloSeguir={ultima ? "Ver meu resultado" : "Próxima questão"}
          cabecalho={
            <span>
              Questão {tela.numero} de {tela.total}
              {resultado?.jogo ? <strong className="ml-2 text-[#1d4ed8]">⭐ {resultado.jogo.total}</strong> : null}
            </span>
          }
        />
        {aviso ? (
          <p role="alert" className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-[14px] text-red-800">
            {aviso}
          </p>
        ) : null}
      </section>
    );
  }

  const { r } = tela;
  const lista = (
    <ol className="mt-4 flex flex-col gap-2">
      {r.questoes.map((x) => (
        <li key={x.numero} className="rounded-xl border border-[var(--border)] p-3">
          <div className="flex items-center justify-between gap-2 text-[13px]">
            <span className="text-[var(--muted-foreground)]">
              {x.numero}. <SiglaDoDescritor codigo={x.descritor} descricao={x.descricao_do_descritor ?? ""} />
            </span>
            {!x.respondida ? (
              <span className="text-[var(--muted-foreground)]">não respondida</span>
            ) : x.acertou ? (
              <span className="font-semibold text-green-700">{x.alternativa} ✓</span>
            ) : (
              <span className="font-semibold text-red-700">
                {x.alternativa} ✗ · certa: {x.gabarito}
              </span>
            )}
          </div>
          <div className="mt-1 line-clamp-2 text-[14px]">{x.enunciado}</div>
          {x.respondida && x.resolucao ? (
            <details className="mt-1 text-[14px]">
              <summary className="cursor-pointer text-[13px] font-semibold text-[var(--primary)]">Ver resolução</summary>
              <Texto conteudo={x.resolucao} />
            </details>
          ) : null}
        </li>
      ))}
    </ol>
  );
  const aviso_ =
    tela.encerrado || r.respondidas < r.total ? (
      <p className="mt-1 text-[14px] text-[var(--muted-foreground)]">
        {tela.encerrado ? "Este quiz já foi encerrado." : null} Você respondeu {r.respondidas} de {r.total}.
      </p>
    ) : null;

  if (r.jogo)
    return (
      <section aria-label={`Resultado do quiz ${r.quiz.nome}`}>
        <EstilosDoJogo />
        {cabecalho}
        <h2 className="mt-2 text-[18px] font-semibold">{r.quiz.nome}</h2>
        {aviso_}
        <Celebracao r={{ ...r, jogo: r.jogo }}>{lista}</Celebracao>
      </section>
    );

  return (
    <section aria-label={`Resultado do quiz ${r.quiz.nome}`}>
      {cabecalho}
      <h2 className="mt-2 text-[18px] font-semibold">{r.quiz.nome}</h2>
      {aviso_}
      <p className="mt-3 rounded-xl border border-[var(--border)] p-4 text-center text-[20px] font-semibold">
        Você acertou {r.certas} de {r.total}
      </p>
      {lista}
    </section>
  );
}

/** A confirmação antes da prática livre, com quiz pendente (R3.2). "Fazer o quiz" é o principal e começa com o foco. */
export function ConfirmarLivre({
  quiz,
  fazerQuiz,
  praticarLivre,
  fechar,
}: {
  quiz: Quiz;
  fazerQuiz: () => void;
  praticarLivre: () => void;
  fechar: () => void;
}) {
  const principal = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    principal.current?.focus();
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") fechar();
    };
    window.addEventListener("keydown", tecla);
    return () => window.removeEventListener("keydown", tecla);
  }, [fechar]);
  return (
    <div
      className="fixed inset-0 z-50 flex items-end justify-center bg-slate-900/50 p-4 sm:items-center"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) fechar();
      }}
    >
      <div role="dialog" aria-modal="true" aria-labelledby="confirmar-livre" className="w-full max-w-sm rounded-2xl bg-[var(--background)] p-5 shadow-xl">
        <h2 id="confirmar-livre" className="text-[17px] font-bold">
          Praticar livre antes do quiz?
        </h2>
        <p className="mt-2 text-[15px]">
          O quiz &quot;{quiz.nome}&quot; {fraseDoPrazo(quiz.fecha_em)}. Quer mesmo praticar livre antes de fazer o quiz?
        </p>
        <button
          ref={principal}
          type="button"
          onClick={fazerQuiz}
          className="mt-4 w-full rounded-xl bg-[var(--primary)] px-4 py-3 text-[15px] font-bold text-[var(--primary-foreground)]"
        >
          Fazer o quiz
        </button>
        <button type="button" onClick={praticarLivre} className="mt-2 w-full rounded-xl px-4 py-2 text-[14px] text-[var(--muted-foreground)] underline">
          Praticar livre mesmo assim
        </button>
      </div>
    </div>
  );
}

/** A faixa fixa no alto da prática livre, enquanto há quiz pendente (R3.3). */
export function FaixaDoQuiz({ quiz, abrir }: { quiz: Quiz; abrir: (id: string) => void }) {
  return (
    <div role="status" className="sticky top-0 z-20 -mx-4 mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-amber-200 bg-amber-50 px-4 py-2 text-[14px] text-amber-900">
      <span>
        Você tem um quiz para fazer: <strong>{quiz.nome}</strong>
      </span>
      <button type="button" onClick={() => abrir(quiz.id)} className="font-semibold underline">
        Fazer agora →
      </button>
    </div>
  );
}

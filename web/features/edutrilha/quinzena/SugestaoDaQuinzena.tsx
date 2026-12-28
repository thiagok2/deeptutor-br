"use client";

import Link from "next/link";
import { CalendarDays, ChevronDown, MessageCircle, Printer, Send, Trophy } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { abrirImpressao, CHAVE_IMPRESSAO, type Folha } from "@/lib/folhas-impressao";

import { quizProfessor, professor } from "../pratica/api";
import { quinzena as api, type CadernoDaQuinzena, type Quinzena } from "./api";

const DIA = 24 * 60 * 60 * 1000;

/** Abre a impressão numa aba aberta já no clique (o navegador não bloqueia), ou na função de sempre. */
function imprimirNaAba(aba: Window | null, folha: Folha): void {
  if (!aba) {
    abrirImpressao(folha);
    return;
  }
  try {
    localStorage.setItem(CHAVE_IMPRESSAO, JSON.stringify(folha));
    aba.location.href = "/imprimir";
  } catch {
    aba.close();
    abrirImpressao(folha);
  }
}

/** O pedido ao parceiro para conversar sobre a quinzena (é o único botão com IA). */
export function pedidoDaQuinzena(q: Quinzena, turma: string): string {
  return (
    `Quero conversar sobre a sugestão da quinzena ${q.numero} para a turma ${turma}: "${q.titulo}"` +
    (q.habilidade ? ` (${q.habilidade})` : "") +
    ". Como posso conduzir essa atividade em sala?"
  );
}

/**
 * Cartão "Sugestão da quinzena" (spec 20261227-1700, D6): só para turma de ano leve ou de conteúdo, depois de escolher
 * o componente. Ver atividades (registra o uso "conteudo"), imprimir as folhas, criar quiz, enviar à Prática e
 * conversar. No ano de conteúdo (1º e 2º) só aparecem "Ver atividades" e "Conversar" (P4).
 */
export function SugestaoDaQuinzena({
  turmaId,
  nomeDaTurma,
  componente,
  aoConversar,
}: {
  turmaId: string;
  nomeDaTurma: string;
  componente: string;
  aoConversar?: (pedido: string) => void;
}) {
  const [dados, setDados] = useState<Quinzena | null>(null);
  const [aberto, setAberto] = useState(false);
  const [ocupado, setOcupado] = useState<string | null>(null);
  const [aviso, setAviso] = useState<{ texto: string; link?: { href: string; rotulo: string } } | null>(null);
  const contou = useRef(false);
  const caderno = useRef<CadernoDaQuinzena | null>(null);

  useEffect(() => {
    let vivo = true;
    setDados(null);
    setAberto(false);
    setAviso(null);
    contou.current = false;
    caderno.current = null;
    api
      .ler(turmaId, componente)
      .then((d) => {
        if (vivo) setDados(d);
      })
      .catch(() => {
        if (vivo) setDados({ disponivel: false });
      });
    return () => {
      vivo = false;
    };
  }, [turmaId, componente]);

  if (!dados?.disponivel) return null;
  const temQuestoes = (dados.questoes?.length ?? 0) > 0 && dados.tipo !== "conteudo";

  function verAtividades() {
    setAberto((v) => !v);
    if (!contou.current) {
      contou.current = true;
      void api.abriuConteudo(turmaId, componente).catch(() => {
        contou.current = false;
      });
    }
  }

  async function imprimir(tipo: "aluno" | "professor") {
    const aba = typeof window !== "undefined" ? window.open("about:blank", "_blank") : null;
    setOcupado(tipo);
    setAviso(null);
    try {
      caderno.current ??= await api.caderno(turmaId, componente);
      const c = caderno.current;
      imprimirNaAba(aba, {
        tipo,
        titulo: `${tipo === "aluno" ? "Folha do aluno" : "Folha do professor"} - ${c.titulo}`,
        conteudo: tipo === "aluno" ? c.aluno : c.professor,
        ids: c.ids,
      });
    } catch (e) {
      aba?.close();
      setAviso({ texto: e instanceof Error ? e.message : "Não consegui montar as folhas agora." });
    } finally {
      setOcupado(null);
    }
  }

  async function criarQuiz() {
    if (!dados) return;
    setOcupado("quiz");
    setAviso(null);
    try {
      const { quiz } = await quizProfessor.criar(turmaId, {
        nome: `Quinzena ${dados.numero}: ${dados.titulo ?? ""}`.slice(0, 80),
        componente,
        descritores: [],
        quantidade: dados.questoes!.length,
        questoes: dados.questoes,
        fecha_em: new Date(Date.now() + 14 * DIA).toISOString(),
        modo_jogo: true,
      });
      setAviso({
        texto: "Quiz criado, aberto por 14 dias.",
        link: { href: `/turma/${encodeURIComponent(turmaId)}/quiz/${encodeURIComponent(quiz.id)}`, rotulo: "Ver o quiz" },
      });
    } catch (e) {
      setAviso({ texto: e instanceof Error ? e.message : "Não consegui criar o quiz agora." });
    } finally {
      setOcupado(null);
    }
  }

  async function enviarAPratica() {
    if (!dados?.descritores?.length) return;
    setOcupado("pratica");
    setAviso(null);
    try {
      await professor.liberarVarios(turmaId, componente, dados.descritores);
      setAviso({
        texto: "Assuntos da quinzena enviados à Prática.",
        link: { href: `/turma/${encodeURIComponent(turmaId)}?aba=pratica`, rotulo: "Ver a Prática da turma" },
      });
    } catch (e) {
      setAviso({ texto: e instanceof Error ? e.message : "Não consegui enviar à Prática agora." });
    } finally {
      setOcupado(null);
    }
  }

  return (
    <section
      aria-label="Sugestão da quinzena"
      className="rounded-2xl border border-[#1e3a8a]/20 bg-white/90 px-5 py-3.5 text-[14px] leading-[1.6] shadow-md backdrop-blur-sm"
    >
      <div className="flex flex-wrap items-center gap-2">
        <CalendarDays size={17} aria-hidden="true" className="shrink-0 text-[#1e3a8a]" />
        <h3 className="text-[14.5px] font-semibold text-[#1e3a8a]">Sugestão da quinzena</h3>
        <span className="text-[12.5px] tabular-nums text-[var(--muted-foreground)]">
          {dados.numero} de {dados.total}
        </span>
      </div>
      <p className="mt-1 font-semibold text-[var(--foreground)]">{dados.titulo}</p>
      {dados.habilidade ? <p className="text-[13px] text-[var(--muted-foreground)]">{dados.habilidade}</p> : null}

      <div className="mt-3 flex flex-wrap gap-2">
        <button type="button" aria-expanded={aberto} onClick={verAtividades} className={botao}>
          <ChevronDown size={15} aria-hidden="true" className={`transition-transform ${aberto ? "rotate-180" : ""}`} />
          {aberto ? "Esconder atividades" : "Ver atividades"}
        </button>
        {temQuestoes ? (
          <>
            <button type="button" disabled={ocupado !== null} onClick={() => void imprimir("aluno")} className={botao}>
              <Printer size={15} aria-hidden="true" /> Folha do aluno
            </button>
            <button type="button" disabled={ocupado !== null} onClick={() => void imprimir("professor")} className={botao}>
              <Printer size={15} aria-hidden="true" /> Folha do professor
            </button>
          </>
        ) : null}
        {temQuestoes && dados.tem_pratica ? (
          <>
            <button type="button" disabled={ocupado !== null} onClick={() => void criarQuiz()} className={botao}>
              <Trophy size={15} aria-hidden="true" /> Criar quiz
            </button>
            <button type="button" disabled={ocupado !== null} onClick={() => void enviarAPratica()} className={botao}>
              <Send size={15} aria-hidden="true" /> Enviar à Prática
            </button>
          </>
        ) : null}
        {aoConversar ? (
          <button type="button" onClick={() => aoConversar(pedidoDaQuinzena(dados, nomeDaTurma))} className={botao}>
            <MessageCircle size={15} aria-hidden="true" /> Conversar sobre a quinzena
          </button>
        ) : null}
      </div>

      {aberto ? (
        <ul aria-label="Atividades da quinzena" className="mt-3 space-y-2 border-t border-[#1e3a8a]/10 pt-2.5">
          {dados.atividades?.map((a) => (
            <li key={a.nivel}>
              <span className="font-semibold text-[#1e3a8a]">{a.nome}:</span>{" "}
              <span className="text-[var(--foreground)]/85">{a.texto}</span>
            </li>
          ))}
        </ul>
      ) : null}

      {aviso ? (
        <p role="status" className="mt-2 text-[13px] text-[var(--muted-foreground)]">
          {aviso.texto}
          {aviso.link ? (
            <>
              {" "}
              <Link href={aviso.link.href} className="font-semibold text-[#1e3a8a] underline">
                {aviso.link.rotulo}
              </Link>
            </>
          ) : null}
        </p>
      ) : null}
    </section>
  );
}

const botao =
  "inline-flex items-center gap-1.5 rounded-full border border-[var(--border)] px-3 py-1 text-[13px] text-[var(--foreground)] transition hover:bg-[var(--muted)] disabled:opacity-50";

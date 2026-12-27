"use client";

/**
 * fork (EduTrilha): a sigla do descritor clicável, com o detalhe num modal (spec 20261227-1532, R3 e D3): a
 * descrição, o acerto no contexto da tela (turma, aluno ou quiz), o acerto na avaliação do EduTrilha (página do aluno)
 * e as questões do banco. As descrições vêm uma vez por componente e ficam guardadas enquanto a página vive.
 */

import Link from "next/link";
import { createContext, useContext, useEffect, useRef, useState, useSyncExternalStore } from "react";

import { COMPONENTES, professor } from "./api";

type Info = { descricao: string; questoes: number };
type Estado = "carregando" | "erro" | Record<string, Info>;

const lojas = new Map<string, Estado>();
const ouvintes = new Set<() => void>();

function avisar() {
  ouvintes.forEach((f) => f());
}

/**
 * De que ano são as siglas (spec 20261227-1700, tarefa 19): "D1" do 5º não é o "D1" do 9º. Dentro de uma turma, vale o
 * ano dela (o servidor descobre pela `turmaId`); a propriedade `ano` da sigla, quando vem, tem a preferência.
 * Sem nada, o servidor usa o 9º ano, como antes.
 */
export const DescritoresDaTurma = createContext<string | undefined>(undefined);

export type OrigemDoAno = { turmaId?: string; ano?: string };

function chaveDa(componente: string, o: OrigemDoAno) {
  return o.ano ? `${componente}|ano:${o.ano}` : o.turmaId ? `${componente}|turma:${o.turmaId}` : componente;
}

function carregar(componente: string, o: OrigemDoAno) {
  const chave = chaveDa(componente, o);
  if (lojas.has(chave)) return;
  lojas.set(chave, "carregando");
  professor
    .descritoresTodos(componente, o)
    .then((r) => {
      lojas.set(chave, Object.fromEntries(r.descritores.map((d) => [d.codigo, { descricao: d.descricao, questoes: d.questoes }])));
      avisar();
    })
    .catch(() => {
      lojas.set(chave, "erro");
      avisar();
    });
}

/** Para os testes: esquece as descrições guardadas. */
export function esquecerDescritores() {
  lojas.clear();
}

function assinar(f: () => void) {
  ouvintes.add(f);
  return () => ouvintes.delete(f);
}

export function useDescritor(componente: string, codigo: string, ano?: string): Info | null | "carregando" {
  const turmaId = useContext(DescritoresDaTurma);
  const origem: OrigemDoAno = ano ? { ano } : { turmaId };
  const chave = chaveDa(componente, origem);
  const estado = useSyncExternalStore(
    assinar,
    () => lojas.get(chave),
    () => undefined,
  );
  useEffect(() => {
    if (componente) carregar(componente, ano ? { ano } : { turmaId });
  }, [componente, ano, turmaId]);
  if (estado === undefined || estado === "carregando") return "carregando";
  if (estado === "erro") return null;
  return estado[codigo] ?? null;
}

export interface AcertoNoContexto {
  rotulo: string;
  certas: number;
  feitas: number;
}

function corDoAcerto(p: number | null) {
  if (p === null) return "text-slate-500";
  return p < 50 ? "text-rose-700" : p <= 70 ? "text-amber-700" : "text-emerald-700";
}

function LinhaDeAcerto({ a }: { a: AcertoNoContexto }) {
  const p = a.feitas ? Math.round((100 * a.certas) / a.feitas) : null;
  return (
    <div className="flex items-baseline justify-between gap-3 border-t border-slate-100 py-2">
      <span className="text-[13px] text-slate-600">{a.rotulo}</span>
      <span className={`text-[14px] tabular-nums ${corDoAcerto(p)}`}>
        {a.feitas ? (
          <>
            <strong>{p}%</strong> <span className="text-slate-400">· {a.certas} de {a.feitas}</span>
          </>
        ) : (
          <span className="text-slate-400">sem respostas</span>
        )}
      </span>
    </div>
  );
}

export function Descritor({
  codigo,
  componente,
  contexto,
  avaliacao,
  ano,
  className = "",
}: {
  codigo: string;
  componente: string;
  /** O ano da questão ("5º ano"), quando a tela não é de uma turma (banco de questões). */
  ano?: string;
  contexto?: AcertoNoContexto;
  avaliacao?: AcertoNoContexto;
  className?: string;
}) {
  const info = useDescritor(componente, codigo, ano);
  const [aberto, setAberto] = useState(false);
  const botao = useRef<HTMLButtonElement>(null);
  const fechar = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!aberto) return;
    fechar.current?.focus();
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") setAberto(false);
    };
    window.addEventListener("keydown", tecla);
    const voltar = botao.current;
    return () => {
      window.removeEventListener("keydown", tecla);
      voltar?.focus();
    };
  }, [aberto]);

  const descricao = info && info !== "carregando" ? info.descricao : "";
  return (
    <>
      <button
        ref={botao}
        type="button"
        onClick={(e) => {
          e.stopPropagation();
          setAberto(true);
        }}
        title={descricao || `Ver o descritor ${codigo}`}
        aria-haspopup="dialog"
        className={`rounded-full bg-blue-50 px-1.5 text-[11.5px] font-semibold text-blue-800 underline-offset-2 hover:bg-blue-100 hover:underline ${className}`}
      >
        {codigo}
      </button>
      {aberto ? (
        <div
          className="fixed inset-0 z-[60] flex items-center justify-center bg-slate-900/40 p-4"
          onClick={(e) => {
            e.stopPropagation();
            if (e.target === e.currentTarget) setAberto(false);
          }}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby={`descritor-${componente}-${codigo}`}
            className="w-full max-w-md rounded-2xl bg-white p-5 text-left shadow-2xl"
          >
            <div className="flex items-baseline justify-between gap-2">
              <h2 id={`descritor-${componente}-${codigo}`} className="text-[18px] font-bold text-slate-900">
                {codigo}
              </h2>
              <span className="text-[12.5px] text-slate-500">{COMPONENTES[componente] ?? componente}</span>
            </div>
            <p className="mt-2 text-[14px] leading-relaxed text-slate-700">
              {info === "carregando" ? "Carregando a descrição…" : descricao || "Sem descrição no EduTrilha para este descritor."}
            </p>
            {contexto || avaliacao ? (
              <div className="mt-3">
                {contexto ? <LinhaDeAcerto a={contexto} /> : null}
                {avaliacao ? <LinhaDeAcerto a={avaliacao} /> : null}
              </div>
            ) : null}
            <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3">
              <span className="text-[13px] text-slate-600">
                {info && info !== "carregando" ? `${info.questoes} ${info.questoes === 1 ? "questão" : "questões"} no banco` : ""}
              </span>
              <span className="flex gap-2">
                {info && info !== "carregando" && info.questoes > 0 ? (
                  <Link
                    href={`/banco-de-questoes?componente=${encodeURIComponent(componente)}&descritor=${encodeURIComponent(codigo)}`}
                    className="rounded-lg border border-slate-300 px-2.5 py-1 text-[12.5px] font-medium text-[#1d4ed8] hover:bg-slate-50"
                  >
                    Ver no banco de questões
                  </Link>
                ) : null}
                <button
                  ref={fechar}
                  type="button"
                  onClick={() => setAberto(false)}
                  className="rounded-lg bg-[#2563eb] px-3 py-1 text-[12.5px] font-semibold text-white"
                >
                  Fechar
                </button>
              </span>
            </div>
          </div>
        </div>
      ) : null}
    </>
  );
}

"use client";

/**
 * fork (EduTrilha): entrada do aluno na Prática (specs/20261227-0037-pratica-do-aluno, D9).
 * Código da turma → o aluno escolhe o seu nome → /aluno/pratica. Sem CPF, sem senha, sem conta do DeepTutor.
 */

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { Logo } from "@/components/branding/Logo";

import { aluno, ErroDaPratica, tirarAviso } from "./api";

type Passo =
  | { tipo: "codigo" }
  | { tipo: "nomes"; codigo: string; turma: { nome: string; escola: string }; alunos: { chave: string; nome: string }[] };

/** O código que veio no link do quiz (spec 20261227-1532, D9), no formato que o campo aceita. */
function codigoDoLink(texto: string | null): string {
  return (texto ?? "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 8);
}

export function EntrarAluno() {
  const router = useRouter();
  const params = useSearchParams();
  const doLink = codigoDoLink(params.get("codigo"));
  const quizDoLink = (params.get("quiz") ?? "").slice(0, 64);
  const destino = quizDoLink ? `/aluno/pratica?quiz=${encodeURIComponent(quizDoLink)}` : "/aluno/pratica";
  const [passo, setPasso] = useState<Passo>({ tipo: "codigo" });
  const [codigo, setCodigo] = useState(doLink);
  // Quem já tem sessão aberta e chegou pelo link do quiz pode seguir com ela, mas a lista de nomes aparece mesmo
  // assim: num aparelho da escola, quem abriu o link pode ser outro aluno.
  const [sessao, setSessao] = useState<string | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [ocupado, setOcupado] = useState(false);
  // Sessão que caiu na tela da prática (ex.: o mesmo nome entrou em outro aparelho).
  const [aviso, setAviso] = useState<string | null>(null);
  useEffect(() => setAviso(tirarAviso()), []);

  // Link do quiz: já busca os nomes da turma, sem o aluno digitar o código.
  useEffect(() => {
    if (doLink.length < 6) return;
    aluno
      .entrar(doLink)
      .then((r) => setPasso({ tipo: "nomes", codigo: doLink, turma: r.turma, alunos: r.alunos }))
      .catch((x) => setErro(x instanceof ErroDaPratica ? x.message : "Algo deu errado. Tente de novo."));
    if (quizDoLink)
      aluno
        .inicio()
        .then((i) => setSessao(i.nome))
        .catch(() => setSessao(null));
  }, [doLink, quizDoLink]);

  async function enviarCodigo(e: React.FormEvent) {
    e.preventDefault();
    setErro(null);
    setOcupado(true);
    try {
      const r = await aluno.entrar(codigo);
      setPasso({ tipo: "nomes", codigo, turma: r.turma, alunos: r.alunos });
    } catch (x) {
      setErro(x instanceof ErroDaPratica ? x.message : "Algo deu errado. Tente de novo.");
    } finally {
      setOcupado(false);
    }
  }

  async function escolher(chave: string) {
    if (passo.tipo !== "nomes") return;
    setErro(null);
    setOcupado(true);
    try {
      await aluno.escolher(passo.codigo, chave);
      router.replace(destino);
    } catch (x) {
      setErro(x instanceof ErroDaPratica ? x.message : "Algo deu errado. Tente de novo.");
      setOcupado(false);
    }
  }

  return (
    <main className="min-h-dvh bg-[var(--background)] px-4 py-10 text-[var(--foreground)]">
      <div className="mx-auto max-w-md">
        <Logo size={30} className="justify-center" textClassName="text-xl" />
        <h1 className="mt-6 text-center font-serif text-[26px] font-medium text-[#1e3a8a]">Prática</h1>

        {passo.tipo === "codigo" ? (
          <form onSubmit={enviarCodigo} className="mt-6 rounded-xl border border-[var(--border)] p-5">
            <label htmlFor="codigo" className="block text-[14px] font-medium">
              Código da turma
            </label>
            <p className="mt-1 text-[13px] text-[var(--muted-foreground)]">O seu professor passa este código.</p>
            <input
              id="codigo"
              value={codigo}
              onChange={(e) => setCodigo(e.target.value.toUpperCase())}
              autoComplete="off"
              autoCapitalize="characters"
              spellCheck={false}
              maxLength={8}
              placeholder="EX.: K7MP2Q"
              className="mt-3 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-3 text-center font-mono text-[22px] tracking-[0.3em] outline-none focus:border-[var(--primary)]"
            />
            <button
              type="submit"
              disabled={ocupado || codigo.replace(/[\s-]/g, "").length < 6}
              className="mt-4 w-full rounded-lg bg-[var(--primary)] px-4 py-3 text-[15px] font-semibold text-[var(--primary-foreground)] disabled:opacity-50"
            >
              {ocupado ? "Conferindo…" : "Continuar"}
            </button>
          </form>
        ) : (
          <section className="mt-6 rounded-xl border border-[var(--border)] p-5" aria-label="Escolha o seu nome">
            <p className="text-[13px] text-[var(--muted-foreground)]">
              {passo.turma.nome}
              {passo.turma.escola ? ` · ${passo.turma.escola}` : ""}
            </p>
            {sessao ? (
              <button
                type="button"
                onClick={() => router.replace(destino)}
                className="mt-3 w-full rounded-lg bg-[var(--primary)] px-4 py-3 text-[15px] font-semibold text-[var(--primary-foreground)]"
              >
                Continuar como {sessao}
              </button>
            ) : null}
            <h2 className="mt-3 text-[16px] font-medium">{sessao ? "Não é você? Toque no seu nome" : "Toque no seu nome"}</h2>
            <ul className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
              {passo.alunos.map((a) => (
                <li key={a.chave}>
                  <button
                    type="button"
                    disabled={ocupado}
                    onClick={() => escolher(a.chave)}
                    className="w-full rounded-lg border border-[var(--border)] px-3 py-3 text-left text-[15px] transition hover:border-[var(--primary)] hover:bg-[var(--primary)]/5 disabled:opacity-50"
                  >
                    {a.nome}
                  </button>
                </li>
              ))}
            </ul>
            <button
              type="button"
              onClick={() => {
                setPasso({ tipo: "codigo" });
                setErro(null);
              }}
              className="mt-4 text-[13px] text-[var(--muted-foreground)] underline"
            >
              Usar outro código
            </button>
          </section>
        )}

        {aviso ? (
          <p role="status" className="mt-4 rounded-lg bg-amber-50 px-3 py-2 text-[14px] text-amber-900">
            {aviso}
          </p>
        ) : null}

        {erro ? (
          <p role="alert" className="mt-4 rounded-lg bg-red-50 px-3 py-2 text-[14px] text-red-800">
            {erro}
          </p>
        ) : null}
      </div>
    </main>
  );
}

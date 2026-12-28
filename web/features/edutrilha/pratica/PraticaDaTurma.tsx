"use client";

/**
 * fork (EduTrilha): bloco "Prática dos alunos" na página da turma (specs/20261227-0037-pratica-do-aluno, D7).
 * O professor gera o código da turma, libera questões por componente/assunto e passa o endereço aos alunos.
 */

import { useCallback, useEffect, useState } from "react";

import { COMPONENTES, ErroDaPratica, professor, type ContagemDeNiveis, type PraticaDaTurma as Dados } from "./api";
import { SiglaDoDescritor } from "./SiglaDoDescritor";

export function PraticaDaTurma({ turmaId }: { turmaId: string }) {
  const [dados, setDados] = useState<Dados | null | "erro">(null);
  const [componente, setComponente] = useState("MT");
  const [descritores, setDescritores] = useState<{ codigo: string; descricao: string; questoes: number }[]>([]);
  const [marcados, setMarcados] = useState<string[]>([]);
  const [ocupado, setOcupado] = useState(false);
  const [aviso, setAviso] = useState<string | null>(null);
  const [copiado, setCopiado] = useState(false);

  const carregar = useCallback(async () => {
    try {
      setDados(await professor.turma(turmaId));
    } catch {
      setDados("erro");
    }
  }, [turmaId]);

  useEffect(() => {
    void carregar();
  }, [carregar]);

  useEffect(() => {
    professor
      .descritores(componente, turmaId)
      .then((r) => setDescritores(r.descritores))
      .catch(() => setDescritores([]));
  }, [componente, turmaId]);

  const trocarComponente = (c: string) => {
    setComponente(c);
    setMarcados([]);
  };

  async function acao(fazer: () => Promise<unknown>) {
    setOcupado(true);
    setAviso(null);
    try {
      await fazer();
      await carregar();
    } catch (x) {
      setAviso(x instanceof ErroDaPratica ? x.message : "Não consegui agora. Tente de novo.");
    } finally {
      setOcupado(false);
    }
  }

  if (dados === null || dados === "erro") return null; // a página da turma segue sem o bloco
  const endereco = typeof window !== "undefined" ? `${window.location.origin}/aluno` : "/aluno";

  const temCodigo = Boolean(dados.pode && dados.codigo);
  const temLiberacao = Boolean(dados.pode && dados.liberacoes.length);
  const pronto = temCodigo && temLiberacao;
  const doComponente = dados.pode ? dados.liberacoes.filter((l) => l.componente === componente && !l.por_estacao) : [];
  const todosLiberados = doComponente.some((l) => !l.descritor);
  const liberadosDoComponente = new Set(doComponente.map((l) => l.descritor).filter((d): d is string => Boolean(d)));
  const botaoSecundario =
    "rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-[12.5px] text-slate-700 transition hover:border-slate-400 hover:bg-slate-50 disabled:opacity-60";
  const botaoPrimario =
    "rounded-lg bg-[#2563eb] px-3 py-1.5 text-[13px] font-semibold text-white transition hover:bg-[#1d4ed8] disabled:opacity-60";

  return (
    <section className="rounded-xl border border-slate-200/90 border-l-4 border-l-[#2563eb] bg-white p-5 shadow-[0_1px_2px_rgba(15,23,42,0.05)]" aria-label="Prática dos alunos">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="text-[15px] font-semibold tracking-tight text-slate-900">Prática dos alunos</h2>
          <p className="mt-1 text-[13px] text-slate-500">
            Os alunos resolvem questões do banco e veem a resolução. Sem chat e sem inteligência artificial.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
        {dados.pode ? (
          <span
            className={`rounded-full border px-2.5 py-0.5 text-[12px] font-semibold ${
              pronto ? "border-emerald-200 bg-emerald-50 text-emerald-800" : "border-amber-200 bg-amber-50 text-amber-800"
            }`}
          >
            {pronto ? "Pronta para os alunos" : "Falta configurar"}
          </span>
        ) : null}
        </div>
      </div>

      {!dados.pode ? (
        <p className="mt-3 text-[13px]">{dados.motivo}</p>
      ) : (
        <>
          <ol className="mt-4 grid gap-3 lg:grid-cols-3" aria-label="Passo a passo">
            <Passo numero={1} titulo="Gerar o código da turma" feito={temCodigo} atual={!temCodigo}>
              {dados.codigo ? (
                <>
                  <div className="font-mono text-[26px] font-semibold tracking-[0.3em] text-slate-900">{dados.codigo.codigo}</div>
                  <p className="text-[12.5px] text-slate-500">
                    Vale até {new Date(dados.codigo.vence_em).toLocaleDateString("pt-BR")}.
                  </p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <button
                      type="button"
                      disabled={ocupado}
                      onClick={() => acao(() => professor.gerarCodigo(turmaId))}
                      className={botaoSecundario}
                    >
                      Trocar código
                    </button>
                    <button
                      type="button"
                      disabled={ocupado}
                      onClick={() => acao(() => professor.desativarCodigo(turmaId))}
                      className={botaoSecundario}
                    >
                      Desativar (os alunos saem)
                    </button>
                  </div>
                </>
              ) : (
                <>
                  <p className="mb-2 text-[12.5px] text-slate-500">É com ele que os alunos entram. Vale por 30 dias.</p>
                  <button
                    type="button"
                    disabled={ocupado}
                    onClick={() => acao(() => professor.gerarCodigo(turmaId))}
                    className={botaoPrimario}
                  >
                    Gerar código da turma
                  </button>
                </>
              )}
            </Passo>

            <Passo numero={2} titulo="Liberar as questões" feito={temLiberacao} atual={temCodigo && !temLiberacao}>
              {dados.liberacoes.length ? (
                <ul className="flex flex-wrap gap-1.5">
                  {dados.liberacoes.map((l) => (
                    <li key={l.id} className="flex items-center gap-1 rounded-full border border-blue-200 bg-blue-50 px-2.5 py-0.5 text-[12.5px] text-blue-800">
                      {COMPONENTES[l.componente] ?? l.componente}:{" "}
                      {l.descritor ? <SiglaDoDescritor codigo={l.descritor} componente={l.componente} /> : "todos os assuntos"}
                      <button
                        type="button"
                        aria-label="Retirar"
                        disabled={ocupado}
                        onClick={() => acao(() => professor.retirar(turmaId, l.id))}
                        className="ml-1 text-blue-400 hover:text-red-700"
                      >
                        ×
                      </button>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-[12.5px] text-slate-500">Nada liberado ainda: os alunos não veem questões.</p>
              )}
              <div className="mt-2 flex flex-wrap items-center gap-2">
                <select
                  value={componente}
                  onChange={(e) => trocarComponente(e.target.value)}
                  aria-label="Componente"
                  className="rounded-lg border border-slate-300 bg-white px-2 py-1 text-[13px]"
                >
                  {Object.entries(COMPONENTES).map(([sigla, nome]) => (
                    <option key={sigla} value={sigla}>
                      {nome}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  disabled={ocupado || todosLiberados}
                  onClick={() => acao(() => professor.liberar(turmaId, componente, null))}
                  className={botaoSecundario}
                >
                  {todosLiberados ? "Todos os assuntos liberados" : "Liberar todos os assuntos"}
                </button>
              </div>
              <fieldset className="mt-2">
                <legend className="text-[12px] text-slate-500">Ou marque os assuntos (quantas questões cada um tem):</legend>
                <div className="mt-1 flex max-h-36 flex-wrap gap-1.5 overflow-y-auto">
                  {descritores.map((d) => {
                    // Com "todos os assuntos" liberado, cada assunto já está incluído (spec 20261227-1608, R4).
                    const ja = todosLiberados || liberadosDoComponente.has(d.codigo);
                    const marcado = !todosLiberados && marcados.includes(d.codigo);
                    return (
                      <button
                        key={d.codigo}
                        type="button"
                        title={
                          todosLiberados
                            ? `${d.descricao ? `${d.descricao} · ` : ""}Já incluído em todos os assuntos`
                            : d.descricao || d.codigo
                        }
                        aria-pressed={ja || marcado}
                        disabled={ocupado || ja}
                        onClick={() => setMarcados((m) => (m.includes(d.codigo) ? m.filter((x) => x !== d.codigo) : [...m, d.codigo]))}
                        className={`rounded-full border px-2 py-0.5 text-[12px] ${
                          ja
                            ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                            : marcado
                              ? "border-[#2563eb] bg-[#2563eb] text-white"
                              : "border-slate-300 bg-white text-slate-700 hover:border-slate-400"
                        }`}
                      >
                        {ja ? "✓ " : ""}
                        {d.codigo} <span className={marcado ? "text-blue-100" : "text-slate-400"}>({d.questoes})</span>
                      </button>
                    );
                  })}
                </div>
              </fieldset>
              {todosLiberados ? (
                <p className="mt-2 text-[12.5px] text-slate-600">
                  Todos os assuntos já estão liberados. Para liberar só alguns, retire &quot;todos os assuntos&quot; acima.
                </p>
              ) : (
                <button
                  type="button"
                  disabled={ocupado || marcados.length === 0}
                  onClick={() =>
                    acao(async () => {
                      await professor.liberarVarios(turmaId, componente, marcados);
                      setMarcados([]);
                    })
                  }
                  className={`mt-2 ${botaoPrimario}`}
                >
                  {marcados.length === 0 ? "Marque os assuntos" : marcados.length === 1 ? "Liberar 1 assunto" : `Liberar ${marcados.length} assuntos`}
                </button>
              )}
            </Passo>

            <Passo numero={3} titulo="Passar aos alunos" feito={false} atual={pronto}>
              {pronto ? (
                <>
                  <p className="text-[12.5px] text-slate-600">Os alunos abrem o endereço, digitam o código e escolhem o próprio nome:</p>
                  <button
                    type="button"
                    className="mt-1.5 break-all rounded-lg border border-slate-300 bg-slate-50 px-2.5 py-1 font-mono text-[12.5px] text-slate-800 hover:bg-slate-100"
                    onClick={() => {
                      void navigator.clipboard?.writeText(endereco);
                      setCopiado(true);
                      setTimeout(() => setCopiado(false), 2000);
                    }}
                  >
                    {endereco}
                  </button>
                  <span className="ml-2 text-[12px] text-slate-500">{copiado ? "copiado" : "clique para copiar"}</span>
                </>
              ) : (
                <p className="text-[12.5px] text-slate-500">
                  {temCodigo ? "Libere ao menos um assunto para os alunos verem questões." : "Primeiro gere o código e libere as questões."}
                </p>
              )}
            </Passo>
          </ol>

          {dados.niveis ? <NiveisDaTurma niveis={dados.niveis} /> : null}

          {dados.duplicadas?.length ? (
            <div role="note" className="mt-4 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-[13px] text-amber-900">
              <div className="font-medium">Entraram em outro aparelho nos últimos 7 dias</div>
              <ul className="mt-1 flex flex-wrap gap-1.5">
                {dados.duplicadas.map((d) => (
                  <li key={d.nome} className="rounded-full bg-amber-100 px-2.5 py-0.5">
                    {d.nome} ({d.vezes}×)
                  </li>
                ))}
              </ul>
              <p className="mt-1 text-[12.5px]">
                Pode ser o próprio aluno trocando de aparelho, ou um colega entrando com o nome dele. Vale conversar com a
                turma.
              </p>
            </div>
          ) : null}
        </>
      )}

      {aviso ? (
        <p role="alert" className="mt-3 text-[13px] text-red-700">
          {aviso}
        </p>
      ) : null}
    </section>
  );
}

const NOMES_DOS_NIVEIS: [keyof ContagemDeNiveis, string][] = [
  ["apoio", "Precisa de apoio"],
  ["caminho", "No caminho"],
  ["avancando", "Avançando"],
  ["sem_nivel", "Sem nível ainda"],
];

/**
 * Ano leve (spec 20261227-1700, D5): quantos alunos em cada nível, por componente, pelas últimas respostas no Tutor.
 * Só números, sem nomes nem ranking.
 */
export function NiveisDaTurma({ niveis }: { niveis: Record<string, ContagemDeNiveis> }) {
  return (
    <div aria-label="Alunos por nível" className="mt-4 rounded-lg border border-slate-200 bg-slate-50/50 px-3 py-2.5 text-[13px]">
      <div className="font-medium text-slate-900">Alunos por nível</div>
      <dl className="mt-1.5 space-y-1">
        {Object.entries(niveis).map(([componente, conta]) => (
          <div key={componente} className="flex flex-wrap items-baseline gap-x-3 gap-y-0.5">
            <dt className="w-[150px] shrink-0 font-semibold text-[#1e3a8a]">{COMPONENTES[componente] ?? componente}</dt>
            {NOMES_DOS_NIVEIS.map(([chave, nome]) => (
              <dd key={chave} className="text-slate-700">
                {nome}: <span className="font-semibold tabular-nums">{conta[chave] ?? 0}</span>
              </dd>
            ))}
          </div>
        ))}
      </dl>
      <p className="mt-1.5 text-[12px] text-slate-500">
        Pelas últimas 20 respostas na Prática e nos quizzes; com menos de 10 respostas, o aluno fica sem nível.
      </p>
    </div>
  );
}

/** Um passo do bloco: número (ou ✓ quando feito), título e o que fazer nele. */
function Passo({
  numero,
  titulo,
  feito,
  atual,
  children,
}: {
  numero: number;
  titulo: string;
  feito: boolean;
  atual: boolean;
  children: React.ReactNode;
}) {
  const borda = feito ? "border-emerald-200 bg-emerald-50/40" : atual ? "border-[#2563eb]/40 bg-blue-50/40" : "border-slate-200 bg-slate-50/50";
  const bola = feito ? "bg-emerald-600 text-white" : atual ? "bg-[#2563eb] text-white" : "bg-slate-200 text-slate-600";
  return (
    <li className={`min-w-0 rounded-lg border p-3 ${borda}`} aria-current={atual ? "step" : undefined}>
      <div className="mb-2 flex items-center gap-2">
        <span className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[12px] font-bold ${bola}`} aria-hidden="true">
          {feito ? "✓" : numero}
        </span>
        <h3 className="text-[13.5px] font-semibold text-slate-900">
          <span className="sr-only">Passo {numero}{feito ? " (feito)" : ""}: </span>
          {titulo}
        </h3>
      </div>
      {children}
    </li>
  );
}

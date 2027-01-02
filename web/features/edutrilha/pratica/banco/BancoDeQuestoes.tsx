"use client";

/**
 * fork (EduTrilha): o banco de questões à vista (spec 20261227-0954, D2, R7). Só leitura e só professor: filtros, a
 * lista paginada, a questão aberta ao lado, marcar questões para montar um quiz e liberar um descritor para uma turma.
 */

import { TITULO_DA_FOLHA_CLARA } from "@/features/edutrilha/brand/tela";
import { useRouter } from "next/navigation";
import { useSearchParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { acompanhamento, COMPONENTES, ErroDaPratica, ORIGEM_DA_QUESTAO, professor, type ListaDoBanco } from "../api";
import { Caminho, Cartao, PainelSolido } from "../acompanhamento/visual";
import { QuestaoAberta } from "./QuestaoAberta";
import { Descritor } from "../Descritor";
import { OpcaoDoDescritor } from "../SiglaDoDescritor";

/** Questões marcadas no banco, levadas para a criação do quiz na página da turma. */
export const CHAVE_DAS_MARCADAS = "et_quiz_marcadas";

const campo = "rounded-lg border border-slate-300 bg-white px-2 py-1 text-[13px]";

export function BancoDeQuestoes() {
  const router = useRouter();
  // `?componente=&descritor=` vêm do detalhe do descritor (spec 20261227-1532, D3).
  const params = useSearchParams();
  const [filtro, setFiltro] = useState(() => ({
    componente: (params?.get("componente") ?? "").slice(0, 2),
    ano: "",
    descritor: (params?.get("descritor") ?? "").slice(0, 10).toUpperCase(),
    nivel: "",
    origem: "",
    busca: "",
    pagina: 1,
  }));
  const [busca, setBusca] = useState("");
  const [lista, setLista] = useState<ListaDoBanco | null | "erro">(null);
  const [aberta, setAberta] = useState<string | null>(null);
  const [marcadas, setMarcadas] = useState<string[]>([]);
  const [turma, setTurma] = useState("");
  const [aviso, setAviso] = useState<string | null>(null);

  const carregar = useCallback(async () => {
    try {
      const r = await acompanhamento.banco(filtro);
      setLista(r);
      setTurma((atual) => atual || r.turmas[0]?.id || "");
    } catch (x) {
      setLista("erro");
      setAviso(x instanceof ErroDaPratica ? x.message : null);
    }
  }, [filtro]);
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- busca assíncrona; o estado muda depois da resposta
    void carregar();
  }, [carregar]);

  const mudar = (campoDoFiltro: string, valor: string) =>
    setFiltro((f) => ({ ...f, [campoDoFiltro]: valor, pagina: 1, ...(campoDoFiltro === "componente" ? { descritor: "" } : {}) }));
  const alternar = (id: string) => setMarcadas((m) => (m.includes(id) ? m.filter((x) => x !== id) : [...m, id].slice(0, 30)));

  function montarQuiz() {
    if (!turma || marcadas.length === 0) return;
    sessionStorage.setItem(CHAVE_DAS_MARCADAS, JSON.stringify(marcadas));
    router.push(`/turma/${encodeURIComponent(turma)}?novo_quiz=1`);
  }

  async function liberarDescritor(componente: string, descritor: string) {
    if (!turma) return;
    setAviso(null);
    try {
      await professor.liberar(turma, componente, descritor);
      const nome = lista && lista !== "erro" ? lista.turmas.find((t) => t.id === turma)?.nome : "";
      setAviso(`${descritor} liberado para ${nome || "a turma"}.`);
    } catch (x) {
      setAviso(x instanceof ErroDaPratica ? x.message : "Não consegui liberar agora.");
    }
  }

  const dados = lista && lista !== "erro" ? lista : null;
  const paginas = dados ? Math.max(1, Math.ceil(dados.total / dados.por_pagina)) : 1;

  return (
    <PainelSolido>
      <Caminho passos={[{ rotulo: "← Voltar à conversa", href: "/" }, { rotulo: "Banco de questões" }]} />
      <header>
        <h1 className={TITULO_DA_FOLHA_CLARA}>Banco de questões</h1>
        <p className="text-slate-500">
          As questões que a Prática usa: sementes do EduTrilha e variantes do Tutor, com gabarito e resolução. Só você vê esta
          tela; o aluno nunca vê o gabarito antes de responder.
        </p>
      </header>

      <Cartao rotulo="Filtros">
        <form
          className="flex flex-wrap items-center gap-2 px-4 py-3"
          onSubmit={(e) => {
            e.preventDefault();
            mudar("busca", busca);
          }}
        >
          <select aria-label="Componente" value={filtro.componente} onChange={(e) => mudar("componente", e.target.value)} className={campo}>
            <option value="">Todos os componentes</option>
            {Object.entries(COMPONENTES).map(([s, n]) => (
              <option key={s} value={s}>
                {n}
              </option>
            ))}
          </select>
          <select aria-label="Ano" value={filtro.ano} onChange={(e) => mudar("ano", e.target.value)} className={campo}>
            <option value="">Todos os anos</option>
            {(dados?.anos ?? []).map((a) => (
              <option key={a} value={a}>
                {a}
              </option>
            ))}
          </select>
          <select aria-label="Descritor" value={filtro.descritor} onChange={(e) => mudar("descritor", e.target.value)} className={campo}>
            <option value="">Todos os descritores</option>
            {(dados?.por_descritor ?? []).map((d) =>
              filtro.componente ? (
                <OpcaoDoDescritor key={d.descritor} codigo={d.descritor} componente={filtro.componente}>
                  {d.descritor} ({d.questoes})
                </OpcaoDoDescritor>
              ) : (
                <option key={d.descritor} value={d.descritor}>
                  {d.descritor} ({d.questoes})
                </option>
              ),
            )}
          </select>
          <select aria-label="Nível" value={filtro.nivel} onChange={(e) => mudar("nivel", e.target.value)} className={campo}>
            <option value="">Todos os níveis</option>
            {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => (
              <option key={n} value={String(n)}>
                Nível {n}
              </option>
            ))}
          </select>
          <select aria-label="Origem" value={filtro.origem} onChange={(e) => mudar("origem", e.target.value)} className={campo}>
            <option value="">Todas as origens</option>
            {Object.entries(ORIGEM_DA_QUESTAO).map(([s, n]) => (
              <option key={s} value={s}>
                {n}
              </option>
            ))}
          </select>
          <input
            aria-label="Buscar no texto"
            placeholder="Buscar no texto ou pelo código"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
            className={`${campo} min-w-[14rem] flex-1`}
          />
          <button type="submit" className="rounded-lg bg-[#2563eb] px-3 py-1.5 text-[13px] font-semibold text-white hover:bg-[#1d4ed8]">
            Buscar
          </button>
        </form>
      </Cartao>

      {dados ? (
        <div className="flex flex-wrap items-center gap-2 rounded-xl border border-blue-200 bg-blue-50/70 px-4 py-2.5 text-[13px]">
          <span className="font-medium text-slate-800">
            {marcadas.length ? `${marcadas.length} marcada${marcadas.length > 1 ? "s" : ""}` : "Marque questões para montar um quiz"}
          </span>
          <select aria-label="Turma" value={turma} onChange={(e) => setTurma(e.target.value)} className={campo}>
            {dados.turmas.map((t) => (
              <option key={t.id} value={t.id}>
                {t.nome}
              </option>
            ))}
          </select>
          <button
            type="button"
            disabled={!marcadas.length}
            onClick={montarQuiz}
            className="rounded-lg bg-[#2563eb] px-3 py-1 font-semibold text-white hover:bg-[#1d4ed8] disabled:opacity-50"
          >
            Montar quiz com as marcadas
          </button>
          {marcadas.length ? (
            <button type="button" onClick={() => setMarcadas([])} className="text-slate-500 underline">
              limpar
            </button>
          ) : null}
          {aviso ? <span role="status" className="ml-auto text-slate-700">{aviso}</span> : null}
        </div>
      ) : null}

      {lista === "erro" ? (
        <p className="rounded-xl border border-amber-200 bg-amber-50 px-4 py-3">{aviso || "Não consegui abrir o banco de questões agora."}</p>
      ) : !dados ? (
        <p className="text-slate-500">Carregando…</p>
      ) : (
        <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
          <Cartao titulo={`${dados.total} questões`} extra={`página ${dados.pagina} de ${paginas}`} rotulo="Lista de questões">
            <ul className="divide-y divide-slate-100">
              {dados.questoes.map((q) => (
                <li key={q.id} className={`flex items-start gap-2 px-4 py-2.5 ${aberta === q.id ? "bg-blue-50/70" : "hover:bg-slate-50"}`}>
                  <input
                    type="checkbox"
                    aria-label={`Marcar ${q.id}`}
                    checked={marcadas.includes(q.id)}
                    onChange={() => alternar(q.id)}
                    className="mt-1"
                  />
                  <div className="min-w-0 flex-1">
                    <span className="flex flex-wrap items-center gap-1.5 text-[11.5px]">
                      <span className="font-mono font-semibold text-slate-700">{q.id}</span>
                      <Descritor codigo={q.descritor} componente={q.componente} ano={q.ano} />
                      {q.nivel !== null ? <span className="text-slate-500">nível {q.nivel}</span> : null}
                      {q.tem_figura ? <span className="text-slate-500">· figura</span> : null}
                      <span className="text-slate-400">· {ORIGEM_DA_QUESTAO[q.origem] ?? q.origem}</span>
                    </span>
                    <button type="button" onClick={() => setAberta(q.id)} className="mt-0.5 block text-left">
                      <span className="line-clamp-2 block text-[13px] text-slate-800">{q.enunciado}</span>
                    </button>
                  </div>
                </li>
              ))}
              {dados.questoes.length === 0 ? <li className="px-4 py-6 text-center text-slate-500">Nenhuma questão com esses filtros.</li> : null}
            </ul>
            {paginas > 1 ? (
              <div className="flex items-center justify-between border-t border-slate-100 px-4 py-2">
                <button
                  type="button"
                  disabled={dados.pagina <= 1}
                  onClick={() => setFiltro((f) => ({ ...f, pagina: f.pagina - 1 }))}
                  className="text-[13px] text-[#1d4ed8] disabled:text-slate-300"
                >
                  ← Anteriores
                </button>
                <button
                  type="button"
                  disabled={dados.pagina >= paginas}
                  onClick={() => setFiltro((f) => ({ ...f, pagina: f.pagina + 1 }))}
                  className="text-[13px] text-[#1d4ed8] disabled:text-slate-300"
                >
                  Próximas →
                </button>
              </div>
            ) : null}
          </Cartao>

          <Cartao titulo="Questão" rotulo="Questão aberta" className="lg:sticky lg:top-4">
            {aberta ? (
              <QuestaoAberta
                id={aberta}
                acoes={(q) => (
                  <>
                    <button
                      type="button"
                      onClick={() => alternar(q.id)}
                      className="rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-[12.5px] hover:bg-slate-50"
                    >
                      {marcadas.includes(q.id) ? "Desmarcar" : "Marcar para o quiz"}
                    </button>
                    <button
                      type="button"
                      onClick={() => liberarDescritor(q.componente, q.descritor)}
                      className="rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-[12.5px] hover:bg-slate-50"
                    >
                      Liberar este assunto para a turma escolhida
                    </button>
                  </>
                )}
              />
            ) : (
              <p className="p-6 text-center text-slate-500">Escolha uma questão na lista para ver o gabarito, a resolução e o uso nas suas turmas.</p>
            )}
          </Cartao>
        </div>
      )}
    </PainelSolido>
  );
}

"use client";

/**
 * fork (EduTrilha): o bloco "Uso por ano" dos painéis do admin e do gestor (spec 20261227-1700, R6 e D7).
 * Só totais por ano: nunca nome de professor. Cada professor que conversa, abre conteúdo, imprime, cria quiz ou
 * libera prática conta no ano da turma.
 */

import { EXPLICACAO, TITULO_DA_SECAO } from "../brand/tela";

export interface LinhaDoUso {
  ano: string;
  tipo: "prova" | "leve" | "conteudo" | null;
  professores: number;
  conversa: number;
  conteudo: number;
  folha: number;
  quiz: number;
  pratica: number;
}
export interface UsoPorAnoDados {
  dias: number;
  professores: number;
  anos: LinhaDoUso[];
}

export const ROTULO_DO_TIPO: Record<string, string> = {
  prova: "ano de prova",
  leve: "ano leve",
  conteudo: "ano de conteúdo",
};

const COLUNAS: [keyof LinhaDoUso, string][] = [
  ["professores", "Professores"],
  ["conversa", "Dias de conversa"],
  ["conteudo", "Conteúdos abertos"],
  ["folha", "Folhas"],
  ["quiz", "Quizzes"],
  ["pratica", "Práticas liberadas"],
];

export function UsoPorAno({ uso, carregando }: { uso: UsoPorAnoDados | null | undefined; carregando: boolean }) {
  return (
    <section aria-label="Uso por ano" className="mt-5">
      <h2 className={TITULO_DA_SECAO}>Uso por ano</h2>
      <p className={`mt-0.5 ${EXPLICACAO}`}>
        {uso ? `${uso.professores.toLocaleString("pt-BR")} professores usaram nos últimos ${uso.dias} dias.` : carregando ? "…" : "Sem dados agora."}
      </p>
      {uso && uso.anos.length ? (
        <div className="mt-2 overflow-x-auto rounded-xl border border-[var(--border)]">
          <table className="w-full text-[13.5px]">
            <thead className="bg-[#1e3a8a]/5 text-left">
              <tr>
                <th scope="col" className="px-3 py-2 font-semibold">Ano</th>
                {COLUNAS.map(([, rotulo]) => (
                  <th key={rotulo} scope="col" className="px-3 py-2 text-right font-semibold">{rotulo}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {uso.anos.map((l) => (
                <tr key={l.ano} className="border-t border-[var(--border)]">
                  <th scope="row" className="px-3 py-2 text-left font-medium">
                    {l.ano}
                    {l.tipo ? <span className="ml-2 text-[12px] font-normal text-[var(--muted-foreground)]">{ROTULO_DO_TIPO[l.tipo]}</span> : null}
                  </th>
                  {COLUNAS.map(([chave, rotulo]) => (
                    <td key={rotulo} className="px-3 py-2 text-right tabular-nums">{Number(l[chave]).toLocaleString("pt-BR")}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}

"use client";

/**
 * fork (EduTrilha): uma questão na tela do aluno, com alternativas, "Confirmar", gabarito e resolução. Usado na
 * prática livre e no quiz (specs 20261227-0037 e 20261227-0954).
 */

import MarkdownRenderer from "@/components/common/MarkdownRenderer";

import type { QuestaoPublica, Resultado } from "./api";
import { SiglaDoDescritor } from "./SiglaDoDescritor";

export function Texto({ conteudo }: { conteudo: string }) {
  return <MarkdownRenderer content={conteudo} variant="prose" className="text-[15px] leading-relaxed text-[var(--foreground)]" />;
}

export function CartaoDaQuestao({
  questao,
  escolha,
  escolher,
  resultado,
  ocupado,
  confirmar,
  seguir,
  rotuloSeguir = "Próxima questão",
  cabecalho,
}: {
  questao: QuestaoPublica;
  escolha: string | null;
  escolher: (letra: string) => void;
  resultado: Resultado | null;
  ocupado: boolean;
  confirmar: () => void;
  seguir: () => void;
  rotuloSeguir?: string;
  cabecalho?: React.ReactNode;
}) {
  return (
    <article className="mt-5 rounded-xl border border-[var(--border)] p-5" aria-label="Questão">
      <div className="flex justify-between gap-2 text-[12px] text-[var(--muted-foreground)]">
        <SiglaDoDescritor codigo={questao.descritor} descricao={questao.descricao_do_descritor ?? ""} />
        {cabecalho}
      </div>
      {questao.texto_base ? (
        <div className="mt-2 rounded-lg bg-[var(--muted)]/40 p-3">
          <Texto conteudo={questao.texto_base} />
        </div>
      ) : null}
      {questao.figura ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={questao.figura} alt={questao.figura_descricao || "Figura da questão"} className="mx-auto mt-3 max-h-80 max-w-full" />
      ) : null}
      <div className="mt-3 font-medium">
        <Texto conteudo={questao.enunciado} />
      </div>

      <fieldset className="mt-4 flex flex-col gap-2" disabled={Boolean(resultado) || ocupado}>
        <legend className="sr-only">Alternativas</legend>
        {questao.alternativas.map((a) => {
          const certa = resultado && a.letra === resultado.gabarito;
          const errada = resultado && !resultado.acertou && a.letra === escolha;
          return (
            <label
              key={a.letra}
              className={`flex cursor-pointer items-start gap-3 rounded-lg border px-3 py-2.5 text-[15px] ${
                certa
                  ? "border-green-600 bg-green-50"
                  : errada
                    ? "border-red-600 bg-red-50"
                    : escolha === a.letra
                      ? "border-[var(--primary)] bg-[var(--primary)]/5"
                      : "border-[var(--border)]"
              }`}
            >
              <input
                type="radio"
                name="alternativa"
                value={a.letra}
                checked={escolha === a.letra}
                onChange={() => escolher(a.letra)}
                className="mt-1"
              />
              <span>
                <strong className="mr-1">{a.letra})</strong>
                {a.texto}
              </span>
            </label>
          );
        })}
      </fieldset>

      {!resultado ? (
        <button
          type="button"
          onClick={confirmar}
          disabled={!escolha || ocupado}
          className="mt-4 w-full rounded-lg bg-[var(--primary)] px-4 py-3 text-[15px] font-semibold text-[var(--primary-foreground)] disabled:opacity-50"
        >
          Confirmar
        </button>
      ) : (
        <div className="mt-4" aria-live="polite">
          <p className={`text-[16px] font-semibold ${resultado.acertou ? "text-green-700" : "text-red-700"}`}>
            {resultado.acertou ? "Você acertou!" : `Não foi dessa vez. A resposta certa é a ${resultado.gabarito}.`}
          </p>
          <div className="mt-3 rounded-lg border border-[var(--border)] p-3">
            <div className="text-[12px] font-semibold uppercase tracking-wide text-[var(--muted-foreground)]">Resolução</div>
            {resultado.resolucao ? (
              <Texto conteudo={resultado.resolucao} />
            ) : (
              <p className="text-[14px] text-[var(--muted-foreground)]">Esta questão ainda não tem resolução.</p>
            )}
          </div>
          <button
            type="button"
            onClick={seguir}
            disabled={ocupado}
            className="mt-4 w-full rounded-lg bg-[var(--primary)] px-4 py-3 text-[15px] font-semibold text-[var(--primary-foreground)] disabled:opacity-50"
          >
            {rotuloSeguir}
          </button>
        </div>
      )}
    </article>
  );
}

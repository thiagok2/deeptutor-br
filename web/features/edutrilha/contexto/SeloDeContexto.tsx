"use client";

import { X } from "lucide-react";

import { SeloDasNormas } from "../papel/Normas";
import { LinhaDoParceiro } from "../papel/ParceiroDaTela";
import { usePapel } from "../papel/usePapel";
import { BotaoVoltarAoInicio } from "../papel/VoltarAoInicio";
import { BotaoDeQuiz } from "../pratica/BotaoDeQuiz";
import { limparSelecao } from "./selecao";
import { anoPorExtenso, rotuloComponente } from "./modelo";
import { useContextoDaTela } from "./useContexto";

/**
 * Selo "Conversando sobre: 7º A · Matemática · estação Básico" (R4.2, R4.4). Antes da primeira mensagem o "x" remove
 * o contexto. Na conversa em andamento o contexto não muda ali: o selo oferece "trocar em nova conversa", que abre uma
 * conversa nova com os filtros na tela (pedido de 24/12: mudar de turma ou estação começa outra conversa).
 */
export function SeloDeContexto({ aoTrocar }: { aoTrocar?: () => void } = {}) {
  const { ativo, turma, estacao, gestor } = useContextoDaTela();
  const papel = usePapel();
  // Abaixo da caixa de texto, sempre: quem responde (spec 20261226-1810).
  if (papel.emNormas)
    return (
      <>
        <SeloDasNormas />
        <LinhaDoParceiro />
      </>
    );
  if (!ativo || !turma) return <LinhaDoParceiro />;
  const ano = anoPorExtenso(turma.ano);
  const anoNoNome = Boolean(ano) && turma.nome.toLocaleLowerCase("pt-BR").includes(ano.toLocaleLowerCase("pt-BR"));
  const partes = [
    [turma.nome, anoNoNome ? "" : ano].filter(Boolean).join(" ").trim(),
    estacao ? rotuloComponente(estacao.componente) : "",
    estacao ? `estação ${estacao.nome}` : "",
  ].filter(Boolean);
  return (
    <>
    <div className="mb-3 mt-2 flex flex-wrap items-center justify-center gap-2 px-4">
      <span className="inline-flex max-w-full items-center gap-1.5 rounded-full border border-[var(--border)] bg-[var(--muted)] px-3 py-1 text-[12px] text-[var(--foreground)]">
        <span className="truncate">Conversando sobre: {partes.join(" · ")}</span>
        {aoTrocar ? (
          <button
            type="button"
            onClick={aoTrocar}
            className="ml-1 shrink-0 whitespace-nowrap rounded-full px-1.5 font-medium text-[#1e3a8a] underline underline-offset-2 hover:bg-[var(--background)] dark:text-[#93b4ff]"
          >
            trocar em nova conversa
          </button>
        ) : (
          <button
            type="button"
            aria-label="Remover o contexto da conversa"
            onClick={limparSelecao}
            className="inline-flex size-4 shrink-0 items-center justify-center rounded-full hover:bg-[var(--background)]"
          >
            <X size={12} />
          </button>
        )}
      </span>
      {turma.pratica ? <BotaoDeQuiz turmaId={turma.id} className={aoTrocar ? "" : "max-md:hidden"} /> : null}
      {/* Gestor no modo professor: volta ao modo gestor sem sair da conversa (spec 20261226-1810, R4). */}
      {gestor && aoTrocar ? <BotaoVoltarAoInicio /> : null}
    </div>
    <LinhaDoParceiro />
    </>
  );
}

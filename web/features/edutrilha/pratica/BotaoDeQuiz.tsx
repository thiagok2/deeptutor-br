"use client";

/**
 * fork (EduTrilha): o botão de quiz da turma em conversa (pedido de 02/01). Fica sempre no mesmo lugar, junto do selo
 * abaixo da caixa de texto, antes e durante a conversa (no celular, a tela inicial o mostra junto da turma, porque ali
 * o selo fica depois da dobra). Turma sem nenhum quiz: "Criar quiz", que abre o formulário.
 */

import { ListChecks, Plus } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { professor } from "./api";

interface Contagem {
  turma: string;
  total: number;
  abertos: number;
}

export function BotaoDeQuiz({ turmaId, className = "" }: { turmaId: string; className?: string }) {
  const [lido, setLido] = useState<Contagem | null>(null);
  useEffect(() => {
    let vivo = true;
    professor
      .resumo(turmaId)
      .then((r) => {
        // Servidor sem o total: fica o botão que abre a lista.
        if (vivo && typeof r.quizzes_total === "number") setLido({ turma: turmaId, total: r.quizzes_total, abertos: r.quizzes_abertos });
      })
      .catch(() => undefined);
    return () => {
      vivo = false;
    };
  }, [turmaId]);
  const conta = lido?.turma === turmaId ? lido : null;
  const criar = conta?.total === 0;
  const Icone = criar ? Plus : ListChecks;
  const base = `/turma/${encodeURIComponent(turmaId)}`;
  return (
    <Link
      href={criar ? `${base}?novo_quiz=1` : `${base}?aba=pratica&ver=quizzes`}
      prefetch={false}
      className={`inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full border border-[#2563eb]/40 bg-[#eef4ff] px-3.5 py-1.5 text-[13px] font-semibold text-[#1d4ed8] shadow-sm transition hover:border-[#2563eb] hover:bg-[#dbe7fd] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563eb] dark:bg-[#1e3a8a]/40 dark:text-[#bfd3ff] ${className}`}
    >
      <Icone size={15} strokeWidth={2.2} aria-hidden="true" />
      {criar ? "Criar quiz" : "Quizzes da turma "}
      {conta && conta.abertos > 0 ? (
        <span className="rounded-full bg-[#2563eb] px-1.5 text-[11px] leading-[1.5] text-white">
          {conta.abertos} {conta.abertos === 1 ? "aberto" : "abertos"}
        </span>
      ) : null}
    </Link>
  );
}

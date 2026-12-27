"use client";

import { use } from "react";

import { PaginaDoQuiz } from "@/features/edutrilha/pratica/acompanhamento/PaginaDoQuiz";

/** fork (EduTrilha): visão de um quiz para o professor (specs/20261227-0954-acompanhamento-da-pratica, R3). */
export default function Page({ params }: { params: Promise<{ id: string; quiz: string }> }) {
  const { id, quiz } = use(params);
  return <PaginaDoQuiz turmaId={id} quizId={quiz} />;
}

"use client";

import { use } from "react";

import { Podio } from "@/features/edutrilha/pratica/acompanhamento/Podio";

/** fork (EduTrilha): pódio do quiz para projetar (specs/20261227-1343-quiz-gamificado, R7.3). */
export default function Page({ params }: { params: Promise<{ id: string; quiz: string }> }) {
  const { id, quiz } = use(params);
  return <Podio turmaId={id} quizId={quiz} />;
}

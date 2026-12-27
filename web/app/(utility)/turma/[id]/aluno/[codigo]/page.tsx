"use client";

import { use } from "react";

import { PaginaDoAluno } from "@/features/edutrilha/pratica/acompanhamento/PaginaDoAluno";

/** fork (EduTrilha): página do aluno na prática (specs/20261227-0954-acompanhamento-da-pratica, R6). */
export default function Page({ params }: { params: Promise<{ id: string; codigo: string }> }) {
  const { id, codigo } = use(params);
  return <PaginaDoAluno turmaId={id} codigo={decodeURIComponent(codigo)} />;
}

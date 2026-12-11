"use client";

import { use } from "react";

import { TurmaPage } from "@/features/edutrilha/contexto/TurmaPage";

export default function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <TurmaPage turmaId={id} />;
}

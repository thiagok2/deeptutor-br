import type { Metadata } from "next";
import { Suspense } from "react";

import { EntrarAluno } from "@/features/edutrilha/pratica/EntrarAluno";

/** fork (EduTrilha): entrada do aluno na Prática, sem conta do DeepTutor (spec 20261227-0037, D9). */
export const metadata: Metadata = { title: "Prática · EduTrilha Tutor", robots: { index: false, follow: false } };

export default function Page() {
  // Suspense: o componente lê o link (useSearchParams). A rolagem é da página: o html e o body do DeepTutor têm
  // overflow hidden (globals.css), então sem esta caixa o fim da prática e do quiz fica inacessível.
  return (
    <div className="h-dvh overflow-y-auto overscroll-contain [scrollbar-gutter:stable]">
      <Suspense>
        <EntrarAluno />
      </Suspense>
    </div>
  );
}

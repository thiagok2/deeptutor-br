import type { Metadata } from "next";
import { Suspense } from "react";

import { PraticaDoAluno } from "@/features/edutrilha/pratica/PraticaDoAluno";

/** fork (EduTrilha): a Prática do aluno, fora do AppShell do DeepTutor (spec 20261227-0037, D9). */
export const metadata: Metadata = { title: "Prática · EduTrilha Tutor", robots: { index: false, follow: false } };

export default function Page() {
  // Suspense: o componente lê o link (useSearchParams). A rolagem é da página: o html e o body do DeepTutor têm
  // overflow hidden (globals.css), então sem esta caixa o fim da prática e do quiz fica inacessível.
  return (
    <div className="h-dvh overflow-y-auto overscroll-contain [scrollbar-gutter:stable]">
      <Suspense>
        <PraticaDoAluno />
      </Suspense>
    </div>
  );
}

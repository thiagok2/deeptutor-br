import Link from "next/link";
import { Logo } from "@/components/branding/Logo";

export default function AboutPage() {
  return (
    <div className="relative h-screen overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable]">
      <div className="relative mx-auto w-full max-w-2xl px-6 py-16">
        <div className="mb-10 text-center">
          <Logo size={32} className="justify-center" textClassName="text-xl" />
          <p className="mt-3 text-sm text-[var(--muted-foreground)]">
            Trilhas do saber, lado a lado com o professor
          </p>
        </div>

        <div className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-6 text-sm leading-relaxed text-[var(--foreground)]">
          <p>
            O <strong className="font-medium">EduTrilha Tutor</strong> é
            parceiro do professor na aprendizagem: acompanha, conversa e
            sugere trilhas do saber para cada turma, com a ajuda de
            especialistas e de um tutor com inteligência artificial.
          </p>
          <p className="mt-4">
            Os dados de escolas, turmas e estudantes continuam no EduTrilha. O
            Tutor entra com a mesma conta, e o que aprende ali ajuda a rede a
            enfrentar os desafios das avaliações, como o SAEB e o IDEB.
          </p>
        </div>

        <p className="mt-6 text-center text-xs text-[var(--muted-foreground)]">
          Baseado no projeto de código aberto DeepTutor, licença Apache 2.0.
        </p>

        <p className="mt-6 text-center text-sm text-[var(--muted-foreground)]">
          <Link
            href="/login"
            className="text-[var(--primary)] hover:underline font-medium"
          >
            Entrar
          </Link>
        </p>
      </div>
    </div>
  );
}

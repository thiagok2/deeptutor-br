import Link from "next/link";
import {
  Atom,
  Calculator,
  ClipboardList,
  Landmark,
  Languages,
  PenLine,
  Rocket,
} from "lucide-react";
import { Logo } from "@/components/branding/Logo";
import { Watermark } from "@/components/branding/Watermark";

const PARTNERS = [
  {
    icon: PenLine,
    name: "Redação",
    description:
      "Correção e orientação de redações no modelo ENEM, com foco nas 5 competências avaliadas pela banca.",
  },
  {
    icon: Calculator,
    name: "Matemática",
    description:
      "Tutoria dedicada a matemática e suas tecnologias, do reforço de base à resolução guiada de questões.",
  },
  {
    icon: Languages,
    name: "Linguagens",
    description:
      "Português, literatura, artes e linguagens e suas tecnologias — leitura, interpretação e gramática aplicada.",
  },
  {
    icon: Atom,
    name: "Ciências da Natureza",
    description:
      "Física, química e biologia, com resolução guiada de questões e conexão entre teoria e prática.",
  },
  {
    icon: Landmark,
    name: "Ciências Humanas",
    description:
      "História, geografia, filosofia e sociologia, com foco em interpretação de contexto e atualidades.",
  },
  {
    icon: ClipboardList,
    name: "Simulados",
    description:
      "Simulados no formato e no ritmo do ENEM, com análise de desempenho por área de conhecimento.",
  },
  {
    icon: Rocket,
    name: "Militar — ITA, IME, ESPCEX",
    description:
      "Preparação de alta exigência para os vestibulares militares, com foco no nível e no estilo de cobrança dessas provas.",
  },
];

export default function AboutPage() {
  return (
    <div className="relative h-screen overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable]">
      <Watermark
        size={560}
        className="-top-24 -left-40"
        opacityClassName="opacity-[0.06]"
      />

      <div className="relative mx-auto w-full max-w-2xl px-6 py-16">
        <div className="mb-10 text-center">
          <Logo size={28} className="justify-center" textClassName="text-lg" />
          <p className="mt-3 text-sm text-[var(--muted-foreground)]">
            Plataforma de tutoria do Colégio Vértice
          </p>
        </div>

        <div className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-6 text-sm leading-relaxed text-[var(--foreground)]">
          <p>
            O <strong className="font-medium">Colégio Vértice</strong> é uma
            instituição dedicada à preparação de estudantes para o Exame
            Nacional do Ensino Médio e para os principais vestibulares
            militares do país.
          </p>
          <p className="mt-4">
            O <strong className="font-medium">Tutor Inteligente</strong> é a
            plataforma de estudos do colégio: um tutor orientado por
            inteligência artificial que acompanha cada aluno de perto,
            respeitando seu próprio ritmo de aprendizado. Esta é a
            instância do Tutor Inteligente operada pelo Colégio Vértice.
          </p>
          <p className="mt-4">
            O estudo é organizado em frentes — chamadas aqui de Parceiros —
            cada uma especializada em uma área da preparação:
          </p>
        </div>

        <div className="mt-4 grid gap-3">
          {PARTNERS.map(({ icon: Icon, name, description }) => (
            <div
              key={name}
              className="flex gap-3 rounded-lg border border-[var(--border)] bg-[var(--card)] p-4"
            >
              <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-[var(--secondary)] text-[var(--primary)]">
                <Icon size={17} strokeWidth={1.8} />
              </div>
              <div>
                <p className="text-sm font-medium text-[var(--foreground)]">
                  {name}
                </p>
                <p className="mt-0.5 text-sm text-[var(--muted-foreground)]">
                  {description}
                </p>
              </div>
            </div>
          ))}
        </div>

        <p className="mt-10 text-center text-sm text-[var(--muted-foreground)]">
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

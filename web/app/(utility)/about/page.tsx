import Link from "next/link";
import { Logo } from "@/components/branding/Logo";

const RECURSOS: { titulo: string; texto: string }[] = [
  {
    titulo: "Parceiros especialistas",
    texto:
      "Matemática e Língua Portuguesa do 9º ano, com o ReCAL (Referencial Curricular de Alagoas, alinhado à BNCC), a matriz e a escala do Saeb e o Ideb como base. Respondem a partir da base e citam de onde veio.",
  },
  {
    titulo: "Oficinas por estação",
    texto:
      "Cada encontro retoma o anterior e prepara o seguinte, com uma abertura comum e trilhas por estação (Insuficiente, Básico, Proficiente, Avançado), fechando com um mini-simulado.",
  },
  {
    titulo: "Banco de questões",
    texto:
      "Mais de 1.800 questões, compartilhadas entre os professores, com descritor, nível e degrau da taxonomia de Bloom. Cada questão tem um código para ser reencontrada, e as figuras e gráficos vêm junto.",
  },
  {
    titulo: "Cadernos para imprimir",
    texto:
      "Folha do aluno e folha do professor, com gabarito, resolução e erros comuns. Servem para oficinas, atividades, testes e simulados.",
  },
  {
    titulo: "Turmas e estações em um clique",
    texto:
      "Escolha a turma e a estação na tela inicial e a conversa já parte dos dados dela. A página da turma mostra alunos, estações e desempenho.",
  },
  {
    titulo: "Adaptação para cada aluno",
    texto:
      "A atividade individual aplica o PEI do aluno, com o que o plano prevê em termos de tarefa. O professor abre o PEI completo pela turma; dados de saúde e laudo nunca vão para a inteligência artificial.",
  },
  {
    titulo: "Memória da oficina",
    texto:
      "O parceiro registra, com a sua confirmação, o que foi feito e o gancho para a próxima oficina, e lê esse histórico antes de propor a seguinte.",
  },
  {
    titulo: "Minha ficha",
    texto:
      "O resumo do professor no EduTrilha: escolas, formação, turmas e estações, sempre a partir do mesmo cadastro.",
  },
];

export default function AboutPage() {
  return (
    <div className="relative h-screen overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable]">
      <div className="relative mx-auto w-full max-w-3xl px-6 py-16">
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

        <h2 className="mb-3 mt-8 text-sm font-semibold uppercase tracking-wide text-[#1e3a8a]">
          O que já dá para fazer
        </h2>
        <ul className="grid gap-3 sm:grid-cols-2">
          {RECURSOS.map((r) => (
            <li key={r.titulo} className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4">
              <p className="text-sm font-semibold text-[var(--foreground)]">{r.titulo}</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">{r.texto}</p>
            </li>
          ))}
        </ul>

        <p className="mt-6 text-center text-xs text-[var(--muted-foreground)]">
          Por enquanto, o foco é o 9º ano.
        </p>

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

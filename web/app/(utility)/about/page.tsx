import Image from "next/image";
import Link from "next/link";
import type { ReactNode } from "react";

import { Logo } from "@/components/branding/Logo";
import { LinkDoEduTrilha } from "@/features/edutrilha/LinkDoEduTrilha";

const OBSERVATORIO_URL = process.env.NEXT_PUBLIC_OBSERVATORIO_URL || "https://edutrilha.com.br/observatorio";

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

/** Duas funções em destaque, só com texto por enquanto (sem tela). */
const DESTAQUES: { id: string; rotulo: string; titulo: string; texto: string; pontos: string[] }[] = [
  {
    id: "diagnostico",
    rotulo: "No EduTrilha · Trilha do Saber",
    titulo: "EduTrilha Diagnóstico",
    texto:
      "Uma avaliação diagnóstica de Língua Portuguesa e Matemática, aplicada no papel, com questões ancoradas nos descritores da matriz do Saeb e nas habilidades do ReCAL e da BNCC.",
    pontos: [
      "O cartão-resposta é lido por foto no celular, e a professora confere antes de salvar.",
      "O resultado segue a escala do Saeb: cada estudante fica em uma estação, do Insuficiente ao Avançado.",
      "A rede confere as questões antes de liberar o resultado para a escola.",
      "A meta do Ideb vira uma estação-alvo, e as estações da turma chegam ao Tutor como ponto de partida das oficinas.",
    ],
  },
  {
    id: "tutor-gestor",
    rotulo: "No Tutor · Parceiro do gestor",
    titulo: "Tutor gestor",
    texto:
      "O gestor da escola ou da secretaria conversa com o parceiro da sua rede: Maceió, Murici, Palmeira dos Índios ou Alagoas.",
    pontos: [
      "Responde a partir de uma base revisada e dos dados públicos do Observatório, e diz de onde veio cada número.",
      "Cada parceiro fala só da sua rede, sem misturar números de outras.",
      "Não busca na internet: tudo o que ele diz pode ser conferido.",
      "O gestor que também dá aula alterna entre “Como gestor” e “Como professor”.",
    ],
  },
];

const LINK = "font-medium text-[var(--primary)] hover:underline";

/** Uma das três soluções: texto de um lado, a tela do outro (uma coluna no celular). */
function Solucao({
  id,
  rotulo,
  titulo,
  imagem,
  alt,
  invertida = false,
  children,
}: {
  id: string;
  rotulo: string;
  titulo: string;
  imagem: string;
  alt: string;
  invertida?: boolean;
  children: ReactNode;
}) {
  return (
    <section id={id} aria-labelledby={`${id}-titulo`} className="grid items-center gap-6 md:grid-cols-2 md:gap-10">
      <div className={invertida ? "md:order-2" : undefined}>
        <p className="text-xs font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]">{rotulo}</p>
        <h2 id={`${id}-titulo`} className="mt-1 text-xl font-semibold text-[var(--foreground)]">
          {titulo}
        </h2>
        <div className="mt-3 space-y-3 text-sm leading-relaxed text-[var(--muted-foreground)]">{children}</div>
      </div>
      <figure className={invertida ? "md:order-1" : undefined}>
        <Image
          src={imagem}
          alt={alt}
          width={1280}
          height={800}
          sizes="(min-width: 768px) 480px, 100vw"
          className="h-auto w-full rounded-xl border border-[var(--border)] shadow-[0_12px_32px_-16px_rgba(30,58,138,0.35)]"
        />
      </figure>
    </section>
  );
}

export default function AboutPage() {
  return (
    <div className="relative h-screen overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable]">
      <div className="relative mx-auto w-full max-w-5xl px-6 py-16">
        <div className="mb-10 text-center">
          <Logo size={32} className="justify-center" textClassName="text-xl" />
          <p className="mt-3 text-sm text-[var(--muted-foreground)]">
            Trilhas do saber, lado a lado com o professor
          </p>
        </div>

        <div className="mx-auto max-w-3xl rounded-lg border border-[var(--border)] bg-[var(--card)] p-6 text-sm leading-relaxed text-[var(--foreground)]">
          <p>
            O EduTrilha é um conjunto de três soluções para a escola pública: o{" "}
            <strong className="font-medium">EduTrilha</strong>, onde a escola e a rede acompanham turmas e
            estudantes; o <strong className="font-medium">Observatório da Educação</strong>, aberto a qualquer
            pessoa, com os indicadores públicos de cada rede; e o{" "}
            <strong className="font-medium">EduTrilha Tutor</strong>, parceiro do professor no planejamento,
            com especialistas e inteligência artificial.
          </p>
          <p className="mt-4">
            As três falam a mesma língua: a escala do Saeb, as estações de aprendizagem e o Ideb. O que a
            escola registra no EduTrilha chega ao Tutor como contexto, e o Observatório mostra, com dados do
            Inep, onde cada rede está e quanto falta para a meta.
          </p>
        </div>

        <div className="mt-14 space-y-16">
          <Solucao
            id="edutrilha"
            rotulo="Gestão da escola e da rede"
            titulo="EduTrilha"
            imagem="/sobre/edutrilha.webp"
            alt="Painel da escola no EduTrilha, com dados de demonstração: presença do dia, risco de evasão, estudantes na trilha e faltas por dia da semana."
          >
            <p>
              O dia a dia da escola em um só lugar: turmas, frequência, notas, avaliações diagnósticas e as
              trilhas de cada estudante. O painel da escola mostra primeiro quem precisa de atenção, como o
              risco de evasão e as famílias a procurar.
            </p>
            <p>
              Professores, gestores e a rede veem cada um o que lhes cabe, e as avaliações separam os
              estudantes em estações de aprendizagem, do Insuficiente ao Avançado.
            </p>
            <p>
              <LinkDoEduTrilha className={LINK}>Abrir o EduTrilha ↗</LinkDoEduTrilha>
            </p>
          </Solucao>

          <Solucao
            id="observatorio"
            rotulo="Dados públicos, para todos"
            titulo="Observatório da Educação"
            imagem="/sobre/observatorio.webp"
            alt="Página de Maceió no Observatório da Educação: Ideb 2025, meta estimada, nota do Saeb e rendimento, comparados com Alagoas e o Brasil."
            invertida
          >
            <p>
              O retrato de cada estado, município e escola a partir dos dados públicos do Inep: Ideb, notas
              do Saeb, aprovação, metas, a rede e os profissionais, demografia e financiamento.
            </p>
            <p>
              Cada número aparece ao lado do estado e do Brasil, para mostrar onde a rede está e o quanto
              falta. Não precisa de conta: qualquer pessoa pode consultar.
            </p>
            <p>
              <a href={OBSERVATORIO_URL} target="_blank" rel="noopener noreferrer" className={LINK}>
                Abrir o Observatório ↗
              </a>
            </p>
          </Solucao>

          <Solucao
            id="tutor"
            rotulo="Parceiro do professor"
            titulo="EduTrilha Tutor"
            imagem="/sobre/tutor.webp"
            alt="Tela inicial do EduTrilha Tutor, com dados de demonstração: a professora escolhe a turma e vê as estações de Língua Portuguesa e Matemática."
          >
            <p>
              O professor escolhe a turma e a conversa já parte dos dados dela: quantos estudantes em cada
              estação e o que cada estação precisa aprender a seguir.
            </p>
            <p>
              Especialistas de Matemática e Língua Portuguesa ajudam a planejar oficinas, montar atividades e
              cadernos com questões do banco, e adaptar a tarefa ao PEI de cada estudante. Nome de estudante
              e dado de saúde não vão para a inteligência artificial.
            </p>
          </Solucao>
        </div>

        <section aria-labelledby="destaques-titulo" className="mt-16">
          <h2
            id="destaques-titulo"
            className="mb-3 text-center text-sm font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]"
          >
            Em destaque
          </h2>
          <div className="grid gap-4 md:grid-cols-2">
            {DESTAQUES.map((d) => (
              <article
                key={d.id}
                id={d.id}
                aria-labelledby={`${d.id}-titulo`}
                className="rounded-xl border border-[var(--border)] bg-[var(--card)] p-6"
              >
                <p className="text-xs font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]">
                  {d.rotulo}
                </p>
                <h3 id={`${d.id}-titulo`} className="mt-1 text-lg font-semibold text-[var(--foreground)]">
                  {d.titulo}
                </h3>
                <p className="mt-3 text-sm leading-relaxed text-[var(--muted-foreground)]">{d.texto}</p>
                <ul className="mt-3 list-disc space-y-1.5 pl-5 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                  {d.pontos.map((p) => (
                    <li key={p}>{p}</li>
                  ))}
                </ul>
              </article>
            ))}
          </div>
        </section>

        <section aria-labelledby="ligacao-titulo" className="mx-auto mt-16 max-w-3xl">
          <h2 id="ligacao-titulo" className="mb-3 text-sm font-semibold uppercase tracking-wide text-[#1e3a8a]">
            Como as três se ligam
          </h2>
          <ol className="grid gap-3 md:grid-cols-3">
            <li className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4">
              <p className="text-sm font-semibold text-[var(--foreground)]">1. Onde a rede está</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                O Observatório mostra o Ideb e o Saeb da rede, e a distância até a meta.
              </p>
            </li>
            <li className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4">
              <p className="text-sm font-semibold text-[var(--foreground)]">2. Quem precisa de quê</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                O EduTrilha leva esse retrato para a sala: cada turma, cada estudante, cada estação.
              </p>
            </li>
            <li className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4">
              <p className="text-sm font-semibold text-[var(--foreground)]">3. O que fazer na aula</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                O Tutor ajuda o professor a planejar para cada estação. Uma só conta: quem entra no Tutor
                abre o EduTrilha já conectado.
              </p>
            </li>
          </ol>
        </section>

        <section aria-labelledby="recursos-titulo" className="mx-auto mt-12 max-w-3xl">
          <h2 id="recursos-titulo" className="mb-3 text-sm font-semibold uppercase tracking-wide text-[#1e3a8a]">
            O que já dá para fazer no Tutor
          </h2>
          <ul className="grid gap-3 sm:grid-cols-2">
            {RECURSOS.map((r) => (
              <li key={r.titulo} className="rounded-lg border border-[var(--border)] bg-[var(--card)] p-4">
                <p className="text-sm font-semibold text-[var(--foreground)]">{r.titulo}</p>
                <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">{r.texto}</p>
              </li>
            ))}
          </ul>
        </section>

        <p className="mt-6 text-center text-xs text-[var(--muted-foreground)]">
          Por enquanto, o foco do Tutor é o 9º ano. As telas desta página usam dados de demonstração.
        </p>

        <p className="mt-6 text-center text-xs text-[var(--muted-foreground)]">
          Baseado no projeto de código aberto DeepTutor, licença Apache 2.0.
        </p>

        <p className="mt-6 text-center text-sm text-[var(--muted-foreground)]">
          <Link href="/login" className="font-medium text-[var(--primary)] hover:underline">
            Entrar
          </Link>
        </p>
      </div>
    </div>
  );
}

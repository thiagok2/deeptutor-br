import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

import { Logo } from "@/components/branding/Logo";
import { LinkDoEduTrilha } from "@/features/edutrilha/LinkDoEduTrilha";
import { GaleriaDeTelas, type Tela } from "@/features/edutrilha/sobre/GaleriaDeTelas";

/**
 * fork (EduTrilha): a página Sobre, pública e sem login (specs/20261223-0815-rodape-e-sobre, requisitos 3 a 7).
 * Renderizada no servidor, para os buscadores lerem o texto. /about redireciona para cá (next.config).
 */

const OBSERVATORIO_URL = process.env.NEXT_PUBLIC_OBSERVATORIO_URL || "https://edutrilha.com.br/observatorio";
const SITE_URL = (process.env.SITE_URL || "https://tutor.edutrilha.com.br").replace(/\/$/, "");

const TITULO = "Sobre o EduTrilha: inteligência artificial para a escola pública";
const DESCRICAO =
  "O EduTrilha põe a inteligência artificial ao lado de quem ensina e de quem decide: gestão escolar, avaliação " +
  "diagnóstica na escala do Saeb, o EduTrilha Tutor para professores e gestores, e o Observatório da Educação, " +
  "com Ideb e dados públicos de cada rede.";

export const metadata: Metadata = {
  title: TITULO,
  description: DESCRICAO,
  keywords: [
    "EduTrilha",
    "EduTrilha Tutor",
    "EduTrilha Diagnóstico",
    "inteligência artificial na educação",
    "IA para professores",
    "IA na escola pública",
    "RAG",
    "gestão escolar",
    "avaliação diagnóstica",
    "Saeb",
    "Ideb",
    "ReCAL",
    "BNCC",
    "Observatório da Educação",
    "dados abertos da educação",
    "Alagoas",
  ],
  metadataBase: new URL(SITE_URL),
  alternates: { canonical: "/sobre" },
  robots: { index: true, follow: true },
  openGraph: {
    type: "website",
    url: "/sobre",
    siteName: "EduTrilha",
    locale: "pt_BR",
    title: TITULO,
    description: DESCRICAO,
    images: [{ url: "/og-image.jpg", width: 1200, height: 630, alt: "EduTrilha Tutor" }],
  },
  twitter: { card: "summary_large_image", title: TITULO, description: DESCRICAO, images: ["/og-image.jpg"] },
};

/** Dados estruturados (schema.org): a organização e as soluções, para os buscadores. */
const DADOS_ESTRUTURADOS = {
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": `${SITE_URL}/sobre#edutrilha`,
      name: "EduTrilha",
      url: "https://edutrilha.com.br/",
      logo: `${SITE_URL}/favicon.svg`,
    },
    {
      "@type": "WebPage",
      "@id": `${SITE_URL}/sobre`,
      url: `${SITE_URL}/sobre`,
      name: TITULO,
      description: DESCRICAO,
      inLanguage: "pt-BR",
      publisher: { "@id": `${SITE_URL}/sobre#edutrilha` },
    },
    ...[
      ["EduTrilha", "https://edutrilha.com.br/", "Gestão escolar e avaliação diagnóstica na escala do Saeb."],
      [
        "EduTrilha Tutor",
        SITE_URL,
        "Parceiro do professor e do gestor, com inteligência artificial, RAG sobre o currículo e especialistas.",
      ],
      [
        "Observatório da Educação",
        OBSERVATORIO_URL,
        "Dados abertos da educação: Ideb, Saeb, Censo Escolar, demografia e financiamento de cada rede.",
      ],
    ].map(([nome, url, descricao]) => ({
      "@type": "SoftwareApplication",
      name: nome,
      url,
      description: descricao,
      applicationCategory: "EducationalApplication",
      operatingSystem: "Web",
      inLanguage: "pt-BR",
      publisher: { "@id": `${SITE_URL}/sobre#edutrilha` },
    })),
  ],
};

// As telas: dados de demonstração (EduTrilha e Tutor) e dados públicos (Observatório), nunca de uma rede real.
const TELAS_DA_GESTAO: Tela[] = [
  {
    src: "/sobre/gestao-escola.webp",
    titulo: "Painel da escola",
    alt: "Painel da escola no EduTrilha, com dados de demonstração: presença do dia, risco de evasão, estudantes na trilha e faltas por dia da semana.",
  },
  {
    src: "/sobre/gestao-rede.webp",
    titulo: "Painel da rede",
    alt: "Painel da rede no EduTrilha, com dados de demonstração: aprendizagem na trilha ao longo do ano, frequência, risco de evasão e as escolas que precisam de apoio.",
  },
  {
    src: "/sobre/gestao-professor.webp",
    titulo: "Painel do professor",
    alt: "Painel do professor no EduTrilha, com dados de demonstração: o próximo passo da turma e os estudantes em cada estação da trilha.",
  },
  {
    src: "/sobre/gestao-turmas.webp",
    titulo: "Turmas",
    alt: "Turmas da escola no EduTrilha, com dados de demonstração: turno, sala, estudantes com laudo e o apoio na turma.",
  },
  {
    src: "/sobre/gestao-frequencia.webp",
    titulo: "Frequência e alerta de infrequência",
    alt: "Frequência no EduTrilha, com dados de demonstração: estudantes abaixo do mínimo de 75% e o registro da comunicação ao Conselho Tutelar.",
  },
];

const TELAS_DO_DIAGNOSTICO: Tela[] = [
  {
    src: "/sobre/diagnostico-escola.webp",
    titulo: "Resultado da escola",
    alt: "Resultado da escola na Trilha do Saber, com dados de demonstração: participação, estudantes por estação e por nível da escala do Saeb em Matemática do 9º ano.",
  },
  {
    src: "/sobre/diagnostico-painel.webp",
    titulo: "Painel da avaliação",
    alt: "Painel da avaliação no EduTrilha, com dados de demonstração: acerto geral, participação e a distribuição por estação.",
  },
  {
    src: "/sobre/diagnostico-descritores.webp",
    titulo: "Acerto por descritor",
    alt: "Acerto por descritor da matriz do Saeb na escola, com dados de demonstração, do mais fraco ao mais forte.",
  },
  {
    src: "/sobre/diagnostico-rede.webp",
    titulo: "Avaliações da rede",
    alt: "Avaliações diagnósticas da rede no EduTrilha, com dados de demonstração: montagem, conferência e resultados liberados às escolas.",
  },
  {
    src: "/sobre/diagnostico-itens.webp",
    titulo: "Banco de itens",
    alt: "Banco de itens da rede no EduTrilha, com dados de demonstração: questões por componente, ano, descritor e nível.",
  },
];

const TELAS_DO_PROFESSOR: Tela[] = [
  {
    src: "/sobre/tutor-professor.webp",
    titulo: "A conversa parte da turma",
    alt: "Tela inicial do EduTrilha Tutor, com dados de demonstração: a professora escolhe a turma e vê as estações de Língua Portuguesa e Matemática.",
  },
  {
    src: "/sobre/tutor-folha-aluno.webp",
    titulo: "Folha do aluno, pronta para imprimir",
    alt: "Folha do aluno gerada pelo EduTrilha Tutor: seis questões de geometria e medidas do banco, com figuras, em duas colunas para gastar menos papel.",
  },
  {
    src: "/sobre/tutor-folha-professor.webp",
    titulo: "Folha do professor: gabarito e erros comuns",
    alt: "Folha do professor gerada pelo EduTrilha Tutor: gabarito, descritor, nível, degrau de Bloom, resolução e o erro por trás de cada alternativa.",
  },
];

const TELAS_DO_GESTOR: Tela[] = [
  {
    src: "/sobre/tutor-gestor.webp",
    titulo: "O parceiro da rede",
    alt: "Tela inicial do Tutor para a gestora, com dados de demonstração: ela conversa com o Parceiro do Gestor de Maceió sobre Ideb, Saeb, aprovação, metas e financiamento da rede.",
  },
];

/** Telas públicas do Observatório (sem dado pessoal). O Plano de ganho fica de fora: é prévia, só para o gestor. */
const TELAS_DO_OBSERVATORIO: Tela[] = [
  {
    src: "/sobre/observatorio-inicio.webp",
    titulo: "Início: o Brasil em números",
    alt: "Página inicial do Observatório da Educação: fontes oficiais, indicadores, municípios e escolas cobertos, o Ideb por estado e a evolução do Ideb do Brasil.",
  },
  {
    src: "/sobre/observatorio-maceio.webp",
    titulo: "Resultados: o Ideb da rede",
    alt: "Ideb de Maceió no Observatório: Ideb 2025, meta estimada, nota do Saeb e rendimento, comparados com Alagoas e o Brasil.",
  },
  {
    src: "/sobre/observatorio-rede.webp",
    titulo: "Rede e profissionais",
    alt: "Rede e profissionais de Maceió no Observatório: matrículas, escolas e professores por rede municipal, estadual, federal e privada.",
  },
  {
    src: "/sobre/observatorio-demografia.webp",
    titulo: "Demografia",
    alt: "Demografia de Maceió no Observatório: população e território, densidade, moradores por domicílio e nascidos vivos, ao lado de Alagoas e do Brasil.",
  },
  {
    src: "/sobre/observatorio-financiamento.webp",
    titulo: "Financiamento",
    alt: "Financiamento da educação em Maceió no Observatório: mínimos legais, Fundeb recebido, Fundeb em salários e gasto por criança na creche.",
  },
];

/** Como a inteligência artificial do Tutor funciona, em linguagem simples. */
const IA_DO_TUTOR: { titulo: string; texto: string }[] = [
  {
    titulo: "Modelos de linguagem (LLM)",
    texto:
      "Modelos de linguagem de última geração conversam, planejam e escrevem em português, no tom da escola. Cada resposta passa pelas regras do especialista antes de chegar ao professor.",
  },
  {
    titulo: "RAG: respostas com fonte",
    texto:
      "Antes de responder, o Tutor busca nas suas bases de conhecimento: o ReCAL, a BNCC, a matriz e a escala do Saeb e os materiais revisados de cada rede. A resposta cita de onde veio, em vez de inventar.",
  },
  {
    titulo: "Engenharia de contexto",
    texto:
      "Cada conversa já começa com o que importa: a turma, as estações, o que foi feito na última oficina e o perfil de quem pergunta. Nome de estudante, CPF e dado de saúde ficam de fora.",
  },
  {
    titulo: "Prompts de especialista",
    texto:
      "Cada especialista tem instruções escritas e revisadas com a equipe pedagógica: as estações, a taxonomia de Bloom, os erros comuns de cada descritor e o jeito de falar com o professor.",
  },
  {
    titulo: "Trabalho em segundo plano",
    texto:
      "Enquanto ninguém espera, a IA multiplica e revisa questões a partir das sementes da rede: o banco já passa de 1.800 questões, cada uma com descritor, nível, gabarito e nota pedagógica.",
  },
  {
    titulo: "Dados só para leitura",
    texto:
      "Os números da rede vêm do Observatório e do EduTrilha por consultas só de leitura. O parceiro do gestor não busca na internet: tudo o que ele diz pode ser conferido.",
  },
];

const RECURSOS: { titulo: string; texto: string }[] = [
  {
    titulo: "Parceiros especialistas",
    texto:
      "Matemática e Língua Portuguesa do 9º ano, com o ReCAL (Referencial Curricular de Alagoas, alinhado à BNCC), a matriz e a escala do Saeb e o Ideb como base.",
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
    titulo: "Adaptação para cada aluno",
    texto:
      "A atividade individual aplica o PEI do aluno, com o que o plano prevê em termos de tarefa. Dados de saúde e laudo nunca vão para a inteligência artificial.",
  },
  {
    titulo: "Memória da oficina",
    texto:
      "O parceiro registra, com a sua confirmação, o que foi feito e o gancho para a próxima oficina, e lê esse histórico antes de propor a seguinte.",
  },
];

const LINK = "font-medium text-[var(--primary)] hover:underline";
const ROTULO = "text-xs font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]";
const TEXTO = "space-y-3 text-sm leading-relaxed text-[var(--muted-foreground)]";
const CARTAO = "rounded-lg border border-[var(--border)] bg-[var(--card)] p-4";

/** Um sistema: uma caixa com o nome, uma frase e as suas funções lado a lado (uma coluna no celular). */
function Sistema({
  id,
  rotulo,
  titulo,
  resumo,
  link,
  colunas = 2,
  children,
}: {
  id: string;
  rotulo: string;
  titulo: string;
  resumo: ReactNode;
  link?: ReactNode;
  colunas?: 1 | 2;
  children: ReactNode;
}) {
  return (
    <section
      id={id}
      aria-labelledby={`${id}-titulo`}
      className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 md:p-8"
    >
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-2">
        <div>
          <p className={ROTULO}>{rotulo}</p>
          <h2 id={`${id}-titulo`} className="mt-1 text-2xl font-semibold text-[var(--foreground)]">
            {titulo}
          </h2>
        </div>
        {link ? <p className="text-sm">{link}</p> : null}
      </div>
      <div className="mt-2 max-w-3xl text-sm leading-relaxed text-[var(--muted-foreground)]">{resumo}</div>
      <div className={colunas === 2 ? "mt-6 grid gap-10 md:grid-cols-2" : "mt-6"}>{children}</div>
    </section>
  );
}

/** Uma função de um sistema: título, o carrossel das telas e o texto. */
function Funcao({ id, titulo, telas, children }: { id: string; titulo: string; telas: Tela[]; children: ReactNode }) {
  return (
    <article id={id} aria-labelledby={`${id}-titulo`} className="flex min-w-0 flex-col gap-4">
      <h3 id={`${id}-titulo`} className="text-lg font-semibold text-[var(--foreground)]">
        {titulo}
      </h3>
      <GaleriaDeTelas telas={telas} rotulo={`Telas: ${titulo}`} />
      <div className={TEXTO}>{children}</div>
    </article>
  );
}

function Pontos({ itens }: { itens: string[] }) {
  return (
    <ul className="list-disc space-y-1.5 pl-5">
      {itens.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export default function SobrePage() {
  return (
    <div className="relative h-screen overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable]">
      <script
        type="application/ld+json"
        // Texto fixo desta página (sem dado de usuário), serializado em JSON.
        dangerouslySetInnerHTML={{ __html: JSON.stringify(DADOS_ESTRUTURADOS) }}
      />
      <main className="relative mx-auto w-full max-w-5xl px-6 py-16">
        <header className="mb-10 text-center">
          <Logo size={32} className="justify-center" textClassName="text-xl" />
          <h1 className="mt-4 text-3xl font-semibold tracking-tight text-[var(--foreground)] md:text-4xl">
            Sobre o EduTrilha
          </h1>
          <p className="mx-auto mt-3 max-w-2xl text-lg text-[var(--foreground)]">
            Inteligência artificial ao lado de quem ensina e de quem decide na escola pública.
          </p>
        </header>

        <div className="mx-auto max-w-3xl rounded-lg border border-[var(--border)] bg-[var(--card)] p-6 text-sm leading-relaxed text-[var(--foreground)]">
          <p>
            A inteligência artificial está mudando a forma de ensinar, e o EduTrilha leva essa mudança para dentro
            da escola pública: com o currículo da rede, os dados de cada turma e o cuidado com quem aprende. O
            professor ganha um parceiro que planeja com ele a partir das estações da turma; o gestor ganha um
            parceiro que lê os números da rede e mostra o caminho até a meta.
          </p>
          <p className="mt-4">
            São três soluções que falam a mesma língua, a escala do Saeb, as estações de aprendizagem e o Ideb: o{" "}
            <strong className="font-medium">EduTrilha</strong>, com a gestão escolar e o diagnóstico da
            aprendizagem; o <strong className="font-medium">EduTrilha Tutor</strong>, com inteligência artificial
            para professores e gestores; e o <strong className="font-medium">Observatório da Educação</strong>,
            aberto a qualquer pessoa, com os dados públicos de cada rede.
          </p>
        </div>

        <div className="mt-14 space-y-10">
          <Sistema
            id="edutrilha"
            rotulo="A plataforma da escola e da rede"
            titulo="EduTrilha"
            resumo="Um só sistema para acompanhar a escola no dia a dia e medir o que cada estudante já aprendeu."
            link={<LinkDoEduTrilha className={LINK}>Abrir o EduTrilha ↗</LinkDoEduTrilha>}
          >
            <Funcao id="gestao-escolar" titulo="Gestão escolar" telas={TELAS_DA_GESTAO}>
              <p>
                O dia a dia da escola em um só lugar: turmas, frequência, notas e as trilhas de cada estudante. O
                painel mostra primeiro quem precisa de atenção, como o risco de evasão e as famílias a procurar.
              </p>
              <p>
                Professores, diretores e a secretaria veem cada um o que lhes cabe: a turma, a escola ou a rede
                inteira, com as escolas que precisam de apoio agora.
              </p>
            </Funcao>
            <Funcao id="diagnostico" titulo="EduTrilha Diagnóstico" telas={TELAS_DO_DIAGNOSTICO}>
              <p>
                A Trilha do Saber: uma avaliação diagnóstica de Língua Portuguesa e Matemática, aplicada no papel,
                com questões ancoradas nos descritores da matriz do Saeb e nas habilidades do ReCAL e da BNCC.
              </p>
              <Pontos
                itens={[
                  "O cartão-resposta é lido por foto no celular, e a professora confere antes de salvar.",
                  "O resultado segue a escala do Saeb: cada estudante fica em uma estação, do Insuficiente ao Avançado.",
                  "A rede monta as provas com o banco de itens e confere as questões antes de liberar o resultado.",
                  "A meta do Ideb vira uma estação-alvo, e as estações da turma chegam ao Tutor como ponto de partida das oficinas.",
                ]}
              />
            </Funcao>
          </Sistema>

          <Sistema
            id="tutor"
            rotulo="Inteligência artificial para professores e gestores"
            titulo="EduTrilha Tutor"
            resumo={
              <p>
                Um parceiro com inteligência artificial que conversa a partir dos dados da turma e da rede, com
                especialistas em cada componente. Ele não substitui o professor: prepara o terreno para que o tempo
                do professor vá para os estudantes.
              </p>
            }
            link={
              <Link href="/login" className={LINK}>
                Entrar no Tutor
              </Link>
            }
          >
            <Funcao id="tutor-professor" titulo="Tutor professor" telas={TELAS_DO_PROFESSOR}>
              <p>
                O professor escolhe a turma e a conversa já parte dos dados dela: quantos estudantes em cada estação
                e o que cada estação precisa aprender a seguir.
              </p>
              <p>
                Em minutos, sai a oficina planejada e as folhas prontas para imprimir: a do aluno, com as questões e
                as figuras, e a do professor, com o gabarito, a resolução e o erro por trás de cada alternativa. A
                tarefa também se adapta ao PEI de cada estudante.
              </p>
            </Funcao>
            <Funcao id="tutor-gestor" titulo="Tutor gestor" telas={TELAS_DO_GESTOR}>
              <p>
                O gestor da escola ou da secretaria conversa com o parceiro da sua rede: Maceió, Murici, Palmeira
                dos Índios ou Alagoas.
              </p>
              <Pontos
                itens={[
                  "Responde a partir de uma base revisada e dos dados públicos do Observatório, e diz de onde veio cada número.",
                  "Cada parceiro fala só da sua rede, sem misturar números de outras.",
                  "Não busca na internet: tudo o que ele diz pode ser conferido.",
                  "O gestor que também dá aula alterna entre “Como gestor” e “Como professor”.",
                ]}
              />
            </Funcao>
          </Sistema>

          <section aria-labelledby="ia-titulo" className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 md:p-8">
            <p className={ROTULO}>Por dentro do Tutor</p>
            <h2 id="ia-titulo" className="mt-1 text-2xl font-semibold text-[var(--foreground)]">
              Como a inteligência artificial do Tutor funciona
            </h2>
            <p className="mt-2 max-w-3xl text-sm leading-relaxed text-[var(--muted-foreground)]">
              Inteligência artificial boa na escola não é só um modelo potente: é o modelo certo, com o contexto
              certo, as fontes certas e regras claras sobre o que nunca sai da escola.
            </p>
            <ul className="mt-6 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {IA_DO_TUTOR.map((item) => (
                <li key={item.titulo} className={CARTAO}>
                  <h3 className="text-sm font-semibold text-[var(--foreground)]">{item.titulo}</h3>
                  <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">{item.texto}</p>
                </li>
              ))}
            </ul>
          </section>

          <Sistema
            id="observatorio"
            rotulo="Dados abertos, para todos"
            titulo="Observatório da Educação"
            resumo={
              <>
                <p>
                  O retrato de cada estado, município e escola: Ideb, notas do Saeb, aprovação, metas, a rede e os
                  profissionais, demografia e financiamento. Cada número aparece ao lado do estado e do Brasil, para
                  mostrar onde a rede está e o quanto falta.
                </p>
                <p className="mt-3">
                  São cerca de 20 fontes públicas, como Inep, IBGE, Tesouro Nacional e FNDE, e centenas de gigabytes
                  de dados processados. Tudo aberto: não precisa de conta, e qualquer pessoa pode consultar.
                </p>
              </>
            }
            link={
              <a href={OBSERVATORIO_URL} target="_blank" rel="noopener noreferrer" className={LINK}>
                Abrir o Observatório ↗
              </a>
            }
            colunas={1}
          >
            <GaleriaDeTelas telas={TELAS_DO_OBSERVATORIO} rotulo="Telas do Observatório" grande />
          </Sistema>
        </div>

        <section aria-labelledby="ligacao-titulo" className="mx-auto mt-16 max-w-3xl">
          <h2 id="ligacao-titulo" className={`mb-3 text-sm ${ROTULO}`}>
            Como as três se ligam
          </h2>
          <ol className="grid gap-3 md:grid-cols-3">
            <li className={CARTAO}>
              <p className="text-sm font-semibold text-[var(--foreground)]">1. Onde a rede está</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                O Observatório mostra o Ideb e o Saeb da rede, e a distância até a meta.
              </p>
            </li>
            <li className={CARTAO}>
              <p className="text-sm font-semibold text-[var(--foreground)]">2. Quem precisa de quê</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                O EduTrilha leva esse retrato para a sala: o diagnóstico de cada estudante e a turma por estação.
              </p>
            </li>
            <li className={CARTAO}>
              <p className="text-sm font-semibold text-[var(--foreground)]">3. O que fazer</p>
              <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">
                O Tutor ajuda o professor a planejar para cada estação e o gestor a ler os números da rede. Uma só
                conta: quem entra no Tutor abre o EduTrilha já conectado.
              </p>
            </li>
          </ol>
        </section>

        <section aria-labelledby="recursos-titulo" className="mx-auto mt-12 max-w-3xl">
          <h2 id="recursos-titulo" className={`mb-3 text-sm ${ROTULO}`}>
            O que já dá para fazer no Tutor
          </h2>
          <ul className="grid gap-3 sm:grid-cols-2">
            {RECURSOS.map((r) => (
              <li key={r.titulo} className={CARTAO}>
                <p className="text-sm font-semibold text-[var(--foreground)]">{r.titulo}</p>
                <p className="mt-1 text-[13px] leading-relaxed text-[var(--muted-foreground)]">{r.texto}</p>
              </li>
            ))}
          </ul>
        </section>

        <p className="mt-6 text-center text-xs text-[var(--muted-foreground)]">
          Por enquanto, o foco do Tutor é o 9º ano. As telas desta página usam dados de demonstração, e as do
          Observatório, dados públicos.
        </p>

        <p className="mt-6 text-center text-xs text-[var(--muted-foreground)]">
          Baseado no projeto de código aberto DeepTutor, licença Apache 2.0.
        </p>

        <p className="mt-6 text-center text-sm text-[var(--muted-foreground)]">
          <Link href="/login" className={LINK}>
            Entrar
          </Link>
        </p>
      </main>
    </div>
  );
}

/**
 * Estações e habilidades que alimentam Explicar, Planejar e Praticar.
 *
 * HOJE são EXEMPLOS curriculares: habilidades da matriz de referência do Saeb
 * (BNCC, Inep 2022), da pasta `drive`, em texto oficial. Não são as estações
 * da pessoa; por isso os pedidos não dizem "sua turma". Quando o EduTrilha
 * entregar as turmas e estações do professor, só `obterEstacoes` muda, e os
 * pedidos passam a partir delas (spec home guiada, "Contexto do professor").
 *
 * Nenhum dado de aluno entra aqui: as planilhas de simulado da pasta `drive`
 * trazem nomes de estudantes e NÃO são usadas.
 */

export interface Habilidade {
  codigo: string;
  texto: string;
}

export interface Estacao {
  id: string;
  titulo: string;
  /** Ano escolar, por extenso: "5º ano". */
  ano: string;
  habilidades: readonly Habilidade[];
}

export const ESTACOES_EXEMPLO: readonly Estacao[] = [
  {
    id: "mat-5-fracoes",
    titulo: "Frações",
    ano: "5º ano",
    habilidades: [
      {
        codigo: "5N1.8",
        texto:
          "Representar frações menores ou maiores que a unidade (por meio de representações pictóricas) ou associar frações a representações pictóricas.",
      },
      { codigo: "5N1.9", texto: "Identificar frações equivalentes." },
      {
        codigo: "5N2.5",
        texto: "Resolver problemas que envolvam fração como resultado de uma divisão (quociente).",
      },
    ],
  },
  {
    id: "mat-5-porcentagem",
    titulo: "Porcentagem e partes de um todo",
    ano: "5º ano",
    habilidades: [
      {
        codigo: "5N1.7",
        texto:
          "Associar o quociente de uma divisão com resto zero de um número natural de até 6 ordens por 2, 3, 4, 5 e 10 às ideias de metade, terça, quarta, quinta e décima partes.",
      },
      {
        codigo: "5N2.7",
        texto:
          "Resolver problemas que envolvam 10%, 25%, 50%, 75% e 100%, associando essas representações, respectivamente, à décima parte, quarta parte, metade, três quartos e um inteiro.",
      },
    ],
  },
  {
    id: "mat-5-operacoes",
    titulo: "Operações com números naturais",
    ano: "5º ano",
    habilidades: [
      {
        codigo: "5N1.5",
        texto: "Calcular o resultado de adições ou subtrações envolvendo números naturais de até 6 ordens.",
      },
      {
        codigo: "5N1.6",
        texto: "Calcular o resultado de multiplicações ou divisões envolvendo números naturais de até 6 ordens.",
      },
      {
        codigo: "5N2.4",
        texto:
          "Resolver problemas de multiplicação ou de divisão, envolvendo números racionais apenas na sua representação decimal, com os significados de formação de grupos iguais (incluindo repartição equitativa de medida), proporcionalidade ou disposição retangular.",
      },
    ],
  },
  {
    id: "mat-9-equacoes-2grau",
    titulo: "Equações do 2º grau",
    ano: "9º ano",
    habilidades: [
      { codigo: "9A1.6", texto: "Inferir uma equação polinomial de 2º grau que modela um problema." },
      { codigo: "9A1.7", texto: "Resolver uma equação polinomial de 2º grau." },
      {
        codigo: "9A2.4",
        texto: "Resolver problemas que possam ser representados por equações polinomiais de 2º grau.",
      },
    ],
  },
];

/**
 * As estações que alimentam os pedidos. Hoje, os exemplos acima; depois, as
 * estações das turmas do professor, vindas do EduTrilha.
 */
export function obterEstacoes(): readonly Estacao[] {
  return ESTACOES_EXEMPLO;
}

const listar = (estacao: Estacao) =>
  estacao.habilidades.map((h) => `${h.texto} (${h.codigo})`).join(" ");

/**
 * Nível de desempenho do aluno, no vocabulário do Saeb. Hoje cada pedido cita
 * um nível de exemplo; com os dados do EduTrilha, o nível virá da turma
 * ("12 alunos em nível básico em Frações") e o pedido parte dele.
 */
export const NIVEIS = ["insuficiente", "básico", "proficiente", "avançado"] as const;
export type Nivel = (typeof NIVEIS)[number];

const SITUACAO: Record<Nivel, string> = {
  insuficiente: "alunos em nível insuficiente, que ainda não dominam os pré-requisitos",
  básico: "alunos em nível básico, que dominam o essencial com apoio",
  proficiente: "alunos em nível proficiente, que já resolvem o esperado para o ano",
  avançado: "alunos em nível avançado, prontos para ir além do esperado",
};

const ORIENTACAO: Record<GrupoDePedidos, Record<Nivel, string>> = {
  explain: {
    insuficiente: "Comece pelos pré-requisitos, com material concreto e passos curtos.",
    básico: "Consolide o essencial com exemplos guiados e comparação entre estratégias.",
    proficiente: "Aprofunde com situações novas e peça que justifiquem o raciocínio.",
    avançado: "Proponha generalizações e conexões com outros assuntos.",
  },
  plan: {
    insuficiente: "Inclua retomada de pré-requisitos e atividades guiadas em duplas.",
    básico: "Inclua prática com apoio e uma verificação de entendimento no meio da aula.",
    proficiente: "Inclua problemas contextualizados e uma atividade de autonomia.",
    avançado: "Inclua desafios abertos e uma tarefa de criação de problemas.",
  },
  practice: {
    insuficiente: "Use questões de baixa complexidade, com dicas e passo a passo.",
    básico: "Use questões de complexidade média, com apoio no enunciado.",
    proficiente: "Use problemas contextualizados de complexidade média a alta.",
    avançado: "Use problemas desafiadores, com mais de uma etapa e mais de um caminho.",
  },
};

export type GrupoDePedidos = "explain" | "plan" | "practice";

/** Um pedido pronto, no tom de professor, para cada atalho, citando o nível do aluno. */
export function pedidoDaEstacao(grupo: GrupoDePedidos, estacao: Estacao, nivel: Nivel = "básico") {
  const base = `${estacao.titulo} (${estacao.ano})`;
  const para = SITUACAO[nivel];
  const dica = ORIENTACAO[grupo][nivel];
  if (grupo === "explain") {
    return {
      label: `Explicar: ${base} · nível ${nivel}`,
      prompt: `Explique "${estacao.titulo}" para ${para}, de uma turma do ${estacao.ano}, com exemplos do dia a dia e uma forma de verificar se entenderam. ${dica} Habilidades: ${listar(estacao)}`,
    };
  }
  if (grupo === "plan") {
    return {
      label: `Planejar: ${base} · nível ${nivel}`,
      prompt: `Monte um plano de aula de 50 minutos sobre "${estacao.titulo}" para ${para}, de uma turma do ${estacao.ano}, com início, desenvolvimento, atividade e fechamento. ${dica} Habilidades: ${listar(estacao)}`,
    };
  }
  return {
    label: `Praticar: ${base} · nível ${nivel}`,
    prompt: `Crie 5 questões sobre "${estacao.titulo}" para ${para}, de uma turma do ${estacao.ano}, com gabarito comentado, cada uma ligada a uma destas habilidades: ${listar(estacao)}. ${dica}`,
  };
}

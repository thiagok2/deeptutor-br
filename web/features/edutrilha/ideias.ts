/**
 * "Ideias para você" da Home do professor: frases fixas sobre educação, sem
 * chamada ao modelo e portanto sem custo (spec home guiada, requisito 5).
 * Cada frase vai inteira para a caixa de mensagem; onde falta um detalhe
 * (série, tema) o Tutor pergunta em vez de adivinhar.
 *
 * Depois serão adequadas ao material da pasta Drive e das atividades.
 */
export const IDEIAS: readonly string[] = [
  // Planejar
  "Monte um plano de aula de 50 minutos sobre frações para o 5º ano.",
  "Planeje uma sequência de 4 aulas para ensinar interpretação de texto.",
  "Sugira uma aula introdutória sobre o ciclo da água para o 4º ano, com atividade em grupo.",
  "Organize um plano de recuperação para alunos com dificuldade em leitura.",
  "Crie um roteiro de projeto interdisciplinar de um mês sobre consumo consciente.",
  "Monte uma trilha de estudo de 4 semanas sobre números decimais.",
  // Explicar
  "Explique frações com exemplos do dia a dia que um aluno do 5º ano entenda.",
  "Como explicar a ideia principal de um texto para quem ainda lê com dificuldade?",
  "Dê três jeitos diferentes de explicar a multiplicação a um aluno que não entendeu.",
  "Explique a diferença entre fato e opinião com exemplos de notícias.",
  "Como mostrar a importância da leitura a alunos que não gostam de ler?",
  "Explique porcentagem usando situações de compra e desconto.",
  // Praticar
  "Crie 5 questões de interpretação de texto com gabarito comentado.",
  "Monte uma lista de 10 exercícios de tabuada em níveis de dificuldade crescentes.",
  "Faça um jogo de perguntas e respostas sobre geografia do Brasil para a turma.",
  "Elabore uma atividade rápida de 10 minutos para fixar a aula de hoje.",
  "Crie um quiz de 8 perguntas sobre gêneros textuais.",
  "Prepare um ditado com palavras de difícil ortografia e uma correção comentada.",
  // Avaliar e acompanhar
  "Monte uma prova de 10 questões de matemática para o 6º ano, com gabarito.",
  "Crie uma rubrica para avaliar uma redação de forma clara e justa.",
  "Sugira como dar um bom retorno a um aluno que foi mal na avaliação.",
  "Como acompanhar a evolução da turma sem aumentar a papelada?",
  "Escreva uma avaliação diagnóstica curta para o início do ano letivo.",
  "Como transformar o resultado de uma prova em um plano de reforço?",
  // Dia a dia da escola
  "Sugira atividades para uma aula com poucos recursos, sem computador.",
  "Como organizar a sala para trabalho em grupo sem perder o controle da turma?",
  "Escreva um bilhete para as famílias explicando a próxima atividade da turma.",
  "Dê ideias para manter a atenção dos alunos nos últimos 15 minutos da aula.",
  "Como adaptar uma atividade para um aluno que precisa de mais apoio?",
  "Sugira formas de trabalhar leitura em todas as disciplinas, e não só em português.",
];

/** Sorteia uma ideia, nunca a mesma que acabou de aparecer. */
export function proximaIdeia(anterior?: string, sorteio: () => number = Math.random): string {
  const candidatas = IDEIAS.filter((ideia) => ideia !== anterior);
  return candidatas[Math.floor(sorteio() * candidatas.length)] ?? IDEIAS[0];
}

/**
 * fork (EduTrilha): a versão do EduTrilha Tutor e o que mudou desde a anterior (specs/20270102-1340-novidades-da-versao).
 *
 * A cada deploy: suba `numero`, troque `data` e reescreva `NOVIDADES` com o que mudou desde a última versão no ar.
 * O número é do EduTrilha, não do DeepTutor (`deeptutor/__version__.py` segue o upstream). Texto para quem usa: curto,
 * sem nome de arquivo nem termo técnico.
 */

export type Publico = "professor" | "gestor" | "admin";

export interface Novidade {
  titulo: string;
  texto: string;
  /** Sem `para`, aparece para todos. O administrador vê tudo. */
  para?: Publico[];
}

export interface GrupoDeNovidades {
  area: string;
  itens: Novidade[];
}

export const VERSAO = { numero: "1.1", data: "2027-01-02" };

export const NOVIDADES: GrupoDeNovidades[] = [
  {
    area: "Livros",
    itens: [
      {
        titulo: "5º ano completo",
        texto: "Livro do professor e livro de questões e resoluções, em Língua Portuguesa e em Matemática.",
      },
      {
        titulo: "14 livretos do 1º ao 8º ano",
        texto: "Textos curtos e diretos, um de Língua Portuguesa e um de Matemática para cada ano sem livro completo.",
      },
      { titulo: "Capas novas", texto: "Cada ano tem a sua cor e a sua ilustração." },
      {
        titulo: "Informações do livro",
        texto: "O “i” ao lado do título mostra autoria, edição, lançamento e palavras-chave.",
      },
    ],
  },
  {
    area: "Sala de aula",
    itens: [
      {
        titulo: "Botão de quiz sempre à vista",
        texto: "Na conversa sobre uma turma, o botão abre os quizzes dela. Se ainda não houver nenhum, ele cria o primeiro.",
        para: ["professor"],
      },
      {
        titulo: "Neurodivergência na sala",
        texto: "Os parceiros do professor agora consultam um material próprio sobre o tema.",
        para: ["professor"],
      },
    ],
  },
  {
    area: "Gestão",
    itens: [
      {
        titulo: "Uso do Tutor no painel",
        texto: "Pessoas ativas, quem está usando, conversas, respostas e tokens dos últimos 7 dias.",
        para: ["gestor"],
      },
      {
        titulo: "Questões disponíveis",
        texto: "O gestor da rede vê quantas questões de Português e Matemática o Tutor já tem.",
        para: ["gestor"],
      },
      {
        titulo: "Aprendizagem dos alunos",
        texto: "O resultado do último diagnóstico, por ano e componente, e a mudança desde o primeiro.",
        para: ["gestor"],
      },
      {
        titulo: "Caminho até a meta do Ideb",
        texto: "Quem já alcança a próxima meta e quanto falta para os demais, com link para cada escola no Observatório.",
        para: ["gestor"],
      },
      {
        titulo: "Maceió por região",
        texto: "O parceiro do gestor de Maceió conhece as regiões da cidade e o texto do Plano Municipal de Educação de 2015 a 2025.",
        para: ["gestor"],
      },
    ],
  },
  {
    area: "Administração",
    itens: [
      {
        titulo: "Especialistas em destaque no painel",
        texto: "Um quadro para os especialistas dos municípios e outro para os de Língua Portuguesa e Matemática.",
        para: ["admin"],
      },
      {
        titulo: "Mensagens dos usuários",
        texto: "Erros, sugestões e elogios de professores e gestores numa lista, para responder e arquivar.",
        para: ["admin"],
      },
      { titulo: "Atalho para a aprendizagem", texto: "O painel abre a área de livros, leitura e prática.", para: ["admin"] },
      {
        titulo: "Exemplo do Plano Municipal de Educação",
        texto: "O exemplo de Maceió também pode ser usado na conta do administrador.",
        para: ["admin"],
      },
    ],
  },
  {
    area: "Telas",
    itens: [
      {
        titulo: "Fale com a equipe",
        texto: "O botão da carta envia erros, sugestões e elogios. A resposta chega no mesmo lugar.",
        para: ["professor", "gestor"],
      },
      { titulo: "Visual mais limpo", texto: "Todas as telas têm o mesmo painel claro, e o rodapé só aparece quando o mouse chega embaixo." },
      { titulo: "Caixa de texto fixa embaixo", texto: "Na conversa, o lugar de escrever fica sempre no mesmo ponto." },
      { titulo: "Títulos das conversas", texto: "O título automático não usa mais nome de pessoas." },
      { titulo: "Novidades da versão", texto: "Este botão mostra o que mudou a cada versão." },
    ],
  },
];

/** Só o que interessa a quem está vendo; grupo vazio sai. */
export function novidadesPara(publicos: ReadonlySet<Publico>, grupos: GrupoDeNovidades[] = NOVIDADES): GrupoDeNovidades[] {
  const ve = (n: Novidade) => publicos.has("admin") || !n.para || n.para.some((p) => publicos.has(p));
  return grupos.map((g) => ({ ...g, itens: g.itens.filter(ve) })).filter((g) => g.itens.length > 0);
}

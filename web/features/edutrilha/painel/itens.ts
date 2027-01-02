/**
 * fork (EduTrilha): o que o Painel do administrador mostra (specs/20261226-2200-painel-do-administrador, D3).
 *
 * Uma lista de widgets e uma de ações. Para um widget novo: uma linha em `WIDGETS` e uma função com a mesma
 * chave em `deeptutor/edutrilha/painel/numeros.py`. Para uma ação nova: uma linha em `ACOES`.
 */

import {
  BookOpen,
  BookOpenText,
  Coins,
  GraduationCap,
  Landmark,
  ListChecks,
  Mail,
  MessageCircleReply,
  MessageSquarePlus,
  MessagesSquare,
  PenLine,
  Scale,
  Store,
  UserCheck,
  Users,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

import { TELA_DA_REDE } from "../acoesDoVerComo";
import { TELA_DO_CHAT } from "./inicio";

/** O que a rota devolve para cada widget: um grupo de contagens (ou `null` quando não deu para ler). */
export type Contagens = Record<string, number> | null;

export interface Widget {
  chave: string;
  /** A contagem da rota que alimenta o quadro, quando dois quadros leem a mesma; sem ela, a `chave`. */
  fonte?: string;
  rotulo: string;
  icone: LucideIcon;
  /** O número grande. */
  principal: (c: Record<string, number>) => number;
  /** A linha pequena abaixo do número; vazia quando não há detalhe. */
  detalhe?: (c: Record<string, number>) => string;
  /** A tela que mostra o que o número conta (spec 20261231-1253, pedido de 31/12: números clicáveis). */
  destino?: string;
  /** Ocupa a linha toda e ganha cor quando o número passa de zero (mensagens à espera de resposta). */
  destaque?: boolean;
}

const n = (v: number | undefined) => (v ?? 0).toLocaleString("pt-BR");

export const WIDGETS: Widget[] = [
  {
    chave: "mensagens",
    rotulo: "Mensagens sem resposta",
    icone: Mail,
    principal: (c) => c.novas,
    detalhe: (c) => `${n(c.total)} recebidas ao todo`,
    destino: "/mensagens",
    destaque: true,
  },
  {
    chave: "usuarios",
    rotulo: "Usuários",
    icone: Users,
    principal: (c) => c.total,
    destino: "/admin/users",
    detalhe: (c) =>
      `${n(c.DOCENTE)} professores · ${n(c.GESTOR_ESCOLAR)} gestores escolares · ${n(c.GESTOR_REDE)} gestores da rede`,
  },
  {
    chave: "ativos",
    rotulo: "Ativos em 7 dias",
    icone: UserCheck,
    principal: (c) => c.sete_dias,
    destino: "/professores",
    detalhe: (c) => `${n(c.trinta_dias)} em 30 dias`,
  },
  { chave: "bases", rotulo: "Bases de conhecimento", icone: BookOpen, principal: (c) => c.total, destino: "/knowledge-bases" },
  { chave: "questoes", rotulo: "Questões no banco", icone: ListChecks, principal: (c) => c.total, destino: "/banco-de-questoes" },
  {
    chave: "especialistas_da_rede",
    fonte: "parceiros",
    rotulo: "Especialistas nos municípios",
    icone: Landmark,
    principal: (c) => c.do_gestor,
    destino: "/partners",
    detalhe: (c) =>
      `Educação de ${n(c.municipios)} municípios${c.estaduais ? ` e ${n(c.estaduais)} rede estadual` : ""}`,
  },
  {
    chave: "especialistas_didaticos",
    fonte: "parceiros",
    rotulo: "Especialistas didáticos",
    icone: GraduationCap,
    principal: (c) => c.especialistas,
    destino: "/partners",
    detalhe: (c) => `${n(c.portugues)} de Português · ${n(c.matematica)} de Matemática`,
  },
];

export interface Acao {
  rotulo: string;
  explicacao: string;
  icone: LucideIcon;
  /** Para onde vai. */
  para?: string;
  /** Abre a conversa com este parceiro (na página dele); "em breve" enquanto ele não existir. */
  parceiro?: string;
}

export const ACOES: Acao[] = [
  {
    rotulo: "Acessar como gestor de uma rede",
    explicacao: "Escolha a rede e use o Tutor como o gestor dela, com turmas, estações e parceiros.",
    icone: Landmark,
    para: TELA_DA_REDE,
  },
  {
    rotulo: "Conversar com o especialista de mercado",
    explicacao: "Quem comprou o quê, de quem e por quanto, nas redes de cada estado.",
    icone: Store,
    parceiro: "especialista-em-mercado",
  },
  {
    rotulo: "Iniciar conversa",
    explicacao: "A tela de conversa de sempre, com todos os recursos.",
    icone: MessageSquarePlus,
    para: TELA_DO_CHAT,
  },
  {
    rotulo: "Abrir a área de aprendizagem",
    explicacao: "Livros, leitura imersiva, prática e as outras ferramentas de estudo.",
    icone: GraduationCap,
    para: "/learning",
  },
];

/** O endereço da ação, ou `null` quando ela ainda não está disponível ("em breve"). */
export function destinoDaAcao(acao: Acao, parceirosExistentes: readonly string[]): string | null {
  if (acao.parceiro) {
    return parceirosExistentes.includes(acao.parceiro) ? `/partners/${encodeURIComponent(acao.parceiro)}` : null;
  }
  return acao.para ?? null;
}

// --- Painel do gestor (specs/20261226-2350-painel-do-gestor, D6) ------------------------------------------------

/** Os totais de um grupo (o alcance do gestor ou o geral), como a rota `/painel/gestor` devolve. */
export interface TotaisDoUso {
  cadastrados: number;
  ativos: number;
  conversas: number;
  respostas: number;
  tokens: number;
  /** Alguma conta não pôde ser lida: o número é um mínimo ("≈"). */
  parcial: boolean;
}

export interface AlcanceDoGestor extends TotaisDoUso {
  /** Uso do professor por ano (spec 20261227-1700, R6). */
  uso_por_ano?: import("./UsoPorAno").UsoPorAnoDados | null;
  tipo: "rede" | "escola";
  nome: string;
  professores: number;
  turmas: number | null;
  /** Escolas com turma no alcance, e em quantas alguém usou o Tutor no período (servidor antigo não manda). */
  escolas?: number | null;
  escolas_usando?: number | null;
  professores_ativos?: number;
  aprendizagem?: import("./AprendizagemDaRede").DadosDaAprendizagem | null;
}

export interface AcoesPermitidas {
  normas: boolean;
  modo_professor: boolean;
  equipe: boolean;
  /** Leitura imersiva e Escrita com IA (spec 20261229-0144, D7); servidor antigo não manda: não aparecem. */
  leitura?: boolean;
  escrita?: boolean;
}

/** Número curto em português: 845 mil, 2,1 milhões. */
export function numeroCurto(v: number): string {
  if (v >= 1_000_000) {
    const m = v / 1_000_000;
    return `${m.toLocaleString("pt-BR", { maximumFractionDigits: 1 })} ${m < 2 ? "milhão" : "milhões"}`;
  }
  if (v >= 10_000) return `${Math.round(v / 1000).toLocaleString("pt-BR")} mil`;
  return v.toLocaleString("pt-BR");
}

export interface WidgetDoGestor {
  chave: "ativos" | "conversas" | "respostas" | "tokens";
  rotulo: string;
  icone: LucideIcon;
  formato: (v: number) => string;
  /** O que o número conta, para o botão de informação (o modal). */
  explicacao: string;
}

/** Como a tela chama o total de todas as contas do Tutor (antes "no geral"). */
export const ROTULO_DO_TODO = "em todo o Tutor";

export const WIDGETS_DO_GESTOR: WidgetDoGestor[] = [
  {
    chave: "ativos",
    rotulo: "Pessoas ativas",
    icone: UserCheck,
    formato: (v) => v.toLocaleString("pt-BR"),
    explicacao: "Pessoas com conta que fizeram ao menos uma pergunta ao Tutor no período. Quem tem conta mas não usou não entra.",
  },
  {
    chave: "conversas",
    rotulo: "Conversas",
    icone: MessagesSquare,
    formato: (v) => v.toLocaleString("pt-BR"),
    explicacao: "Conversas com alguma mensagem no período. Uma conversa é um mesmo assunto aberto no chat, com várias perguntas e respostas.",
  },
  {
    chave: "respostas",
    rotulo: "Respostas",
    icone: MessageCircleReply,
    formato: (v) => v.toLocaleString("pt-BR"),
    explicacao: "Quantas vezes o Tutor respondeu no período, somando todas as conversas.",
  },
  {
    chave: "tokens",
    rotulo: "Tokens",
    icone: Coins,
    formato: numeroCurto,
    explicacao:
      "Tokens são os pedaços de texto que a inteligência artificial lê e escreve; mil tokens dão umas 750 palavras. " +
      "Conta a pergunta, a resposta e o material consultado, inclusive pelos parceiros. É o que mede o custo e a cota.",
  },
];

/** Conversas, respostas e tokens: um quadro só (pedido de 02/01). */
export const WIDGET_DAS_PESSOAS = WIDGETS_DO_GESTOR[0];
export const WIDGETS_DO_USO = WIDGETS_DO_GESTOR.slice(1);

export interface AcaoDoGestor {
  chave: "parceiro" | "normas" | "professor" | "livros" | "leitura" | "escrita" | "equipe";
  rotulo: string;
  explicacao: string;
  icone: LucideIcon;
  /** Exemplos de uso, uma linha cada (spec 20261229-0144, R5.3–R5.5). */
  exemplos?: string[];
  /** Um cuidado (D9: a leitura não recebe documentos com dados de alunos): a frase inteira, na dica do cartão. */
  aviso?: string;
  /** O mesmo cuidado em poucas palavras, sempre à vista no cartão (spec 20261231-1253, D5). */
  avisoCurto?: string;
  /** Só aparece quando o servidor permite (`acoes`); sem `exige`, aparece sempre. */
  exige?: keyof AcoesPermitidas;
}

export const AVISO_DA_LEITURA = "Não envie documentos com dados de alunos.";
export const AVISO_CURTO_DA_LEITURA = "Sem dados de alunos.";

/** As entradas que ficam logo no começo do painel, antes dos números (pedido de 29/12). */
export const FERRAMENTAS_DO_GESTOR: ReadonlySet<string> = new Set(["livros", "leitura", "escrita"]);

/** Para onde levam as entradas que abrem uma tela (as outras abrem o chat ou trocam de modo). */
export const TELA_DA_ACAO: Partial<Record<AcaoDoGestor["chave"], string>> = {
  livros: "/learning/books",
  leitura: "/learning/reading",
  escrita: "/co-writer",
  equipe: "/professores",
};

export const ACOES_DO_GESTOR: AcaoDoGestor[] = [
  {
    chave: "parceiro",
    rotulo: "Conversar com um parceiro especialista em gestão da sua rede",
    explicacao: "Ideb, Saeb, aprovação, metas e financiamento da sua rede, com a fonte de cada número.",
    icone: Landmark,
  },
  {
    chave: "normas",
    rotulo: "Conversar com um parceiro que entende das normas e regras",
    explicacao: "Faltas, conselho de classe, disciplina, ECA, casos de bullying e violência.",
    icone: Scale,
    exige: "normas",
  },
  {
    chave: "professor",
    rotulo: "Conversar como professor",
    explicacao: "O painel do professor: os especialistas das suas turmas, o parceiro pedagógico, os livros e o banco de questões.",
    icone: GraduationCap,
    exige: "modo_professor",
  },
  {
    chave: "livros",
    rotulo: "Livros",
    explicacao: "Os livros da equipe, prontos para ler.",
    icone: BookOpen,
  },
  {
    chave: "leitura",
    rotulo: "Leitura imersiva",
    explicacao: "Leia um PDF, EPUB ou link com a IA ao lado.",
    icone: BookOpenText,
    exige: "leitura",
    aviso: AVISO_DA_LEITURA,
    avisoCurto: AVISO_CURTO_DA_LEITURA,
    exemplos: [
      "ler uma resolução do PDDE ou do Fundeb e perguntar \"o que muda para a minha escola?\"",
      "ler o boletim do Saeb ou do Ideb da rede (PDF do Inep) e pedir os 3 pontos de atenção",
      "ler o PPP atual antes de revisá-lo",
      "ler o Plano Municipal de Educação e conferir as metas",
      "ler a BNCC ou o ReCAL de um componente para alinhar o plano",
    ],
  },
  {
    chave: "escrita",
    rotulo: "Escrita com IA",
    explicacao: "Escreva e revise documentos com a IA, trecho por trecho.",
    icone: PenLine,
    exige: "escrita",
    exemplos: [
      "plano de ação depois do resultado do Ideb",
      "ofício ou relatório para a secretaria ou o conselho",
      "revisão do PPP, trecho por trecho",
      "pauta e ata da reunião pedagógica ou do conselho de classe",
      "comunicado às famílias",
    ],
  },
  {
    chave: "equipe",
    rotulo: "Equipe e cota",
    explicacao: "Quem é da sua equipe e quanto cada um já usou do Tutor.",
    icone: Users,
    exige: "equipe",
  },
];

/** As ações que o gestor pode usar; enquanto o servidor não respondeu, só as que não exigem nada. */
export function acoesVisiveis(permitidas: AcoesPermitidas | null): AcaoDoGestor[] {
  return ACOES_DO_GESTOR.filter((a) => !a.exige || Boolean(permitidas?.[a.exige]));
}

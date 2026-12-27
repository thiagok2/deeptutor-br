/**
 * fork (EduTrilha): o que o Painel do administrador mostra (specs/20261226-2200-painel-do-administrador, D3).
 *
 * Uma lista de widgets e uma de ações. Para um widget novo: uma linha em `WIDGETS` e uma função com a mesma
 * chave em `deeptutor/edutrilha/painel/numeros.py`. Para uma ação nova: uma linha em `ACOES`.
 */

import {
  BookOpen,
  Coins,
  GraduationCap,
  Landmark,
  ListChecks,
  MessageCircleReply,
  MessageSquarePlus,
  MessagesSquare,
  Scale,
  Store,
  UserCheck,
  Users,
  UsersRound,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";

import { TELA_DA_REDE } from "../acoesDoVerComo";
import { TELA_DO_CHAT } from "./inicio";

/** O que a rota devolve para cada widget: um grupo de contagens (ou `null` quando não deu para ler). */
export type Contagens = Record<string, number> | null;

export interface Widget {
  chave: string;
  rotulo: string;
  icone: LucideIcon;
  /** O número grande. */
  principal: (c: Record<string, number>) => number;
  /** A linha pequena abaixo do número; vazia quando não há detalhe. */
  detalhe?: (c: Record<string, number>) => string;
}

const n = (v: number | undefined) => (v ?? 0).toLocaleString("pt-BR");

export const WIDGETS: Widget[] = [
  {
    chave: "usuarios",
    rotulo: "Usuários",
    icone: Users,
    principal: (c) => c.total,
    detalhe: (c) =>
      `${n(c.DOCENTE)} professores · ${n(c.GESTOR_ESCOLAR)} gestores escolares · ${n(c.GESTOR_REDE)} gestores da rede`,
  },
  {
    chave: "ativos",
    rotulo: "Ativos em 7 dias",
    icone: UserCheck,
    principal: (c) => c.sete_dias,
    detalhe: (c) => `${n(c.trinta_dias)} em 30 dias`,
  },
  { chave: "bases", rotulo: "Bases de conhecimento", icone: BookOpen, principal: (c) => c.total },
  { chave: "questoes", rotulo: "Questões no banco", icone: ListChecks, principal: (c) => c.total },
  {
    chave: "parceiros",
    rotulo: "Parceiros",
    icone: UsersRound,
    principal: (c) => c.total,
    detalhe: (c) => `${n(c.do_gestor)} do gestor · ${n(c.especialistas)} especialistas`,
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
}

export interface AcoesPermitidas {
  normas: boolean;
  modo_professor: boolean;
  equipe: boolean;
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

export interface AcaoDoGestor {
  chave: "parceiro" | "normas" | "professor" | "equipe";
  rotulo: string;
  explicacao: string;
  icone: LucideIcon;
  /** Só aparece quando o servidor permite (`acoes`); sem `exige`, aparece sempre. */
  exige?: keyof AcoesPermitidas;
}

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
    explicacao: "Escolha escola, turma e estação e prepare aulas e atividades.",
    icone: GraduationCap,
    exige: "modo_professor",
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

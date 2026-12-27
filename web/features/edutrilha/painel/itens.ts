/**
 * fork (EduTrilha): o que o Painel do administrador mostra (specs/20261226-2200-painel-do-administrador, D3).
 *
 * Uma lista de widgets e uma de ações. Para um widget novo: uma linha em `WIDGETS` e uma função com a mesma
 * chave em `deeptutor/edutrilha/painel/numeros.py`. Para uma ação nova: uma linha em `ACOES`.
 */

import { BookOpen, Landmark, ListChecks, MessageSquarePlus, Store, UserCheck, Users, UsersRound } from "lucide-react";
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
    parceiro: "especialista-de-mercado",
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

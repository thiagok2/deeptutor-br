/**
 * Home guiada do EduTrilha Tutor (spec 20261209-1500-home-guiada).
 *
 * UM lugar diz o que o professor vê. Liberar um recurso depois é mexer numa
 * linha aqui, sem refazer a tela. O Administrador não muda: vê tudo, e só vê
 * a tela do professor se ligar a prévia.
 *
 * Esconder não basta quando há custo: o servidor recusa o mesmo conjunto
 * (deeptutor/edutrilha/politica_docente.py).
 */
import type { PageCustomization, StarterPrompt } from "@/lib/page-customization";

import {
  ESTACOES_EXEMPLO,
  NIVEIS,
  obterEstacoes,
  pedidoDaEstacao,
  type Estacao,
} from "./contexto-professor";

export const MODOS_CONHECIDOS = [
  "chat",
  "ask_questions",
  "deep_solve",
  "deep_question",
  "deep_research",
  "math_animator",
  "video_lesson",
  "visualize",
  "mastery_path",
  "immersive_reading",
  "audio_overview",
] as const;

export interface ListaDeLiberacao {
  composer: {
    /** Menu Modo: só tem sentido com mais de um modo útil. */
    mode: boolean;
    skills: boolean;
    mcp: boolean;
    partners: boolean;
    preferences: boolean;
    voice: boolean;
    create: boolean;
  };
  /** Seletor e nome do modelo, em qualquer caixa de mensagem: o professor usa o modelo do Administrador. */
  seletorDeModelo: boolean;
  /** Ferramentas do painel do Edu (conversa ao lado). Só o que não gasta modelo ou ajuda a aula. */
  ferramentas: {
    /** "Perguntar a outra pessoa": parceiros, grupos e agentes. */
    outrosRespondentes: boolean;
    nota: boolean;
    arquivo: boolean;
    geogebra: boolean;
    endereco: boolean;
  };
  /** Menu do "+": só o anexo, até os outros tipos terem conteúdo. */
  menuMais: readonly "anexar-arquivo"[];
  /** Modos visíveis; os demais ficam guardados. */
  modos: readonly string[];
  /** Atalhos visíveis; os demais ficam guardados. */
  atalhos: readonly ("explain" | "solve" | "practice" | "plan" | "research")[];
  /** Ideias fixas (sem chamada ao modelo). */
  ideiasFixas: boolean;
  /** Turmas e estações como contexto da conversa (spec contexto da conversa): só o Docente por ora. */
  contexto: boolean;
}

const BASE_PROFESSOR: ListaDeLiberacao = {
  composer: {
    mode: false, // o Modo só teria o Quiz; gerar questões já é o atalho Praticar
    skills: false,
    mcp: false,
    partners: false,
    preferences: false,
    voice: false,
    create: false,
  },
  seletorDeModelo: false,
  ferramentas: { outrosRespondentes: false, nota: false, arquivo: true, geogebra: true, endereco: false },
  menuMais: ["anexar-arquivo"],
  // Sem a Trilha de Domínio (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, R7.4).
  modos: ["chat", "deep_question"],
  atalhos: ["explain", "plan", "practice"],
  ideiasFixas: true,
  contexto: false,
};

/** Perfis do EduTrilha. Hoje iguais; amanhã, uma linha por perfil. */
export const POR_PERFIL: Record<string, ListaDeLiberacao> = {
  DOCENTE: { ...BASE_PROFESSOR, contexto: true },
  GESTOR_ESCOLAR: BASE_PROFESSOR,
  GESTOR_REDE: BASE_PROFESSOR,
};
export const PERFIL_PADRAO = "DOCENTE";

/** Pedidos prontos dos três atalhos: um por estação, no tom de professor. */
function pedidosDasEstacoes(recebidas: readonly Estacao[]) {
  // Sem estações (ex.: professor sem turma ainda), os exemplos mantêm os atalhos úteis.
  const estacoes = recebidas.length ? recebidas : ESTACOES_EXEMPLO;
  const grupos = ["explain", "plan", "practice"] as const;
  return Object.fromEntries(
    // Cada estação aparece com um nível diferente em cada atalho; com os dados do
    // EduTrilha, o nível virá da turma.
    grupos.map((grupo, g) => [
      grupo,
      estacoes.slice(0, 4).map((e, i) => pedidoDaEstacao(grupo, e, NIVEIS[(i + g) % NIVEIS.length])),
    ]),
  ) as Record<(typeof grupos)[number], StarterPrompt[]>;
}

export interface Acesso {
  isAdmin: boolean;
  perfil?: string | null;
  /** O administrador está vendo como alguém (``ver_como`` no status): segue a lista do perfil dessa pessoa. */
  previa?: boolean;
}

/**
 * A lista que vale para esta pessoa, ou ``null`` quando ela vê tudo.
 * Administrador sem prévia vê tudo; os demais seguem a lista do perfil.
 */
export function listaDoAcesso(acesso: Acesso): ListaDeLiberacao | null {
  if (acesso.isAdmin && !acesso.previa) return null;
  return POR_PERFIL[acesso.perfil ?? ""] ?? POR_PERFIL[PERFIL_PADRAO];
}

/** A personalização efetiva: a do professor ignora o que ele salvou. */
export function telaDoProfessor(
  base: PageCustomization,
  lista: ListaDeLiberacao | null,
  estacoes: readonly Estacao[] = obterEstacoes(),
): PageCustomization {
  if (!lista) return base;
  const starters = Object.fromEntries(
    (["explain", "solve", "practice", "plan", "research"] as const).flatMap((grupo) => {
      if (!lista.atalhos.includes(grupo)) return [[grupo, [] as StarterPrompt[]]];
      const pedidos = pedidosDasEstacoes(estacoes)[grupo as "explain" | "plan" | "practice"];
      return pedidos ? [[grupo, pedidos]] : [];
    }),
  );
  return {
    ...base,
    chat: {
      ...base.chat,
      hidden_modes: MODOS_CONHECIDOS.filter((modo) => !lista.modos.includes(modo)),
      controls: { ...lista.composer },
      starters,
    },
  };
}

/**
 * "Aprendizagem" no menu: o admin sempre vê; quem tem a home guiada só vê se a política dá a superfície `books`
 * (livros publicados pela equipe, spec 20261228-0008-livros-publicados, D4).
 */
export function aprendizagemEscondida(
  lista: ListaDeLiberacao | null | undefined,
  superficies: readonly string[] | null | undefined,
): boolean {
  return Boolean(lista) && !(superficies ?? []).includes("books");
}

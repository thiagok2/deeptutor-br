/**
 * fork (EduTrilha): chamadas da Prática do aluno e do bloco do professor (specs/20261227-0037-pratica-do-aluno).
 * O aluno não tem conta do DeepTutor: a sessão é o cookie `et_aluno`, e nada aqui redireciona para o login.
 */

import { apiFetch, apiUrl } from "@/lib/api";

export const COMPONENTES: Record<string, string> = { MT: "Matemática", LP: "Língua Portuguesa" };

export interface Alternativa {
  letra: string;
  texto: string;
}

export interface QuestaoPublica {
  questao: string;
  componente: string;
  descritor: string;
  /** Texto oficial do descritor, para o tooltip da sigla (spec 20261227-1608, R5). */
  descricao_do_descritor?: string;
  texto_base: string;
  enunciado: string;
  alternativas: Alternativa[];
  figura: string | null;
  figura_descricao: string;
}

export interface Resultado {
  acertou: boolean;
  gabarito: string;
  resolucao: string;
  primeira: boolean;
  /** Só no quiz com modo jogo (spec 20261227-1343). */
  jogo?: LanceDoJogo;
}

export interface LanceDoJogo {
  ganhou: number;
  total: number;
  sequencia: number;
  dificil: { acerto: number; fonte: "turma" | "historico" } | null;
}

export interface PosicaoNoQuiz {
  pontos: number;
  sequencia: number;
  maior_sequencia: number;
  jogaram: number;
  faixa: number | null;
  acima_de: number;
  falta_para_subir: number;
  /** Só os pontos da turma, em ordem, sem ninguém identificável. */
  turma: number[];
}

export interface ComponenteDoAluno {
  componente: string;
  nome: string;
  liberadas: number;
  feitas: number;
  certas: number;
  descritores: { descritor: string; feitas: number; certas: number }[];
}

export interface InicioDoAluno {
  nome: string;
  turma: { nome: string; escola: string };
  componentes: ComponenteDoAluno[];
  sessao_vence: number;
}

export class ErroDaPratica extends Error {
  constructor(
    message: string,
    readonly status: number,
    /** Por que a sessão caiu (cabeçalho `X-Pratica-Motivo`): `outra_entrada`, `codigo`, `sair`… */
    readonly motivo: string | null = null,
  ) {
    super(message);
  }
}

/** Aviso que a tela da prática deixa para a tela de entrada mostrar (a sessão caiu). */
const CHAVE_DO_AVISO = "et_aluno_aviso";

export function guardarAviso(erro: ErroDaPratica): void {
  if (erro.status !== 401 || !erro.motivo || erro.motivo === "sem_sessao" || erro.motivo === "sair") return;
  try {
    sessionStorage.setItem(CHAVE_DO_AVISO, erro.message);
  } catch {
    /* navegador sem sessionStorage: só não avisa */
  }
}

export function tirarAviso(): string | null {
  try {
    const aviso = sessionStorage.getItem(CHAVE_DO_AVISO);
    sessionStorage.removeItem(CHAVE_DO_AVISO);
    return aviso;
  } catch {
    return null;
  }
}

/** Faz o pedido e transforma a recusa em `ErroDaPratica`, com a mensagem do servidor. */
async function pedir(caminho: string, init?: RequestInit): Promise<Response> {
  let r: Response;
  try {
    r = await apiFetch(apiUrl(caminho), {
      ...init,
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
      skipAuthRedirect: true,
    });
  } catch {
    throw new ErroDaPratica("Sem conexão. Confira a internet e tente de novo.", 0);
  }
  if (!r.ok) {
    let detalhe = "Algo deu errado. Tente de novo.";
    try {
      const d = (await r.json()) as { detail?: unknown };
      if (typeof d.detail === "string") detalhe = d.detail;
    } catch {
      /* sem corpo */
    }
    throw new ErroDaPratica(detalhe, r.status, r.headers.get("X-Pratica-Motivo"));
  }
  return r;
}

async function chamar<T>(caminho: string, init?: RequestInit): Promise<T> {
  return (await (await pedir(caminho, init)).json()) as T;
}

const ALUNO = "/api/edutrilha/aluno";

export const aluno = {
  entrar: (codigo: string) =>
    chamar<{ turma: { nome: string; escola: string }; alunos: { chave: string; nome: string }[] }>(`${ALUNO}/entrar`, {
      method: "POST",
      body: JSON.stringify({ codigo }),
    }),
  escolher: (codigo: string, chave: string) =>
    chamar<{ ok: boolean; nome: string }>(`${ALUNO}/entrar/escolher`, {
      method: "POST",
      body: JSON.stringify({ codigo, chave }),
    }),
  sair: () => chamar<{ ok: boolean }>(`${ALUNO}/sair`, { method: "POST" }),
  inicio: () => chamar<InicioDoAluno>(`${ALUNO}/inicio`),
  descritores: (componente: string) =>
    chamar<{ descritores: { codigo: string; descricao: string }[] }>(
      `${ALUNO}/descritores?componente=${encodeURIComponent(componente)}`,
    ),
  proxima: (componente: string, descritor: string, pular?: string) => {
    const q = new URLSearchParams({ componente });
    if (descritor) q.set("descritor", descritor);
    if (pular) q.set("pular", pular);
    return chamar<{ questao: QuestaoPublica | null; motivo?: string; ja_feita?: boolean }>(`${ALUNO}/proxima?${q}`);
  },
  responder: (questao: string, alternativa: string) =>
    chamar<Resultado>(`${ALUNO}/responder`, { method: "POST", body: JSON.stringify({ questao, alternativa }) }),
};

// --- professor ------------------------------------------------------------------------------------------------

export interface Liberacao {
  id: string;
  componente: string;
  descritor: string | null;
  por_estacao: boolean;
}

export interface PraticaDaTurma {
  turma: { nome: string; ano_escolar: string; escola: string };
  pode: boolean;
  motivo: string | null;
  codigo: { codigo: string; vence_em: string } | null;
  liberacoes: Liberacao[];
  /** Alunos que entraram em outro aparelho nos últimos 7 dias (sessão única). */
  duplicadas?: { nome: string; vezes: number }[];
  /** Ano leve (spec 20261227-1700, D5): alunos por nível, por componente; nos outros anos, null. */
  niveis?: Record<string, ContagemDeNiveis> | null;
}

export interface ContagemDeNiveis {
  apoio: number;
  caminho: number;
  avancando: number;
  sem_nivel: number;
}

const PROF = "/api/edutrilha/pratica";

export const professor = {
  turma: (id: string) => chamar<PraticaDaTurma>(`${PROF}/turmas/${encodeURIComponent(id)}`),
  gerarCodigo: (id: string) => chamar<{ codigo: PraticaDaTurma["codigo"] }>(`${PROF}/turmas/${encodeURIComponent(id)}/codigo`, { method: "POST" }),
  desativarCodigo: (id: string) => chamar<{ desativados: number }>(`${PROF}/turmas/${encodeURIComponent(id)}/codigo`, { method: "DELETE" }),
  liberar: (id: string, componente: string, descritor: string | null) =>
    chamar<{ id: string }>(`${PROF}/turmas/${encodeURIComponent(id)}/liberacoes`, {
      method: "POST",
      body: JSON.stringify({ componente, descritor }),
    }),
  liberarVarios: (id: string, componente: string, descritores: string[]) =>
    chamar<{ ids: string[]; liberados: string[]; ja_estavam: string[] }>(`${PROF}/turmas/${encodeURIComponent(id)}/liberacoes`, {
      method: "POST",
      body: JSON.stringify({ componente, descritores }),
    }),
  resumo: (id: string) =>
    chamar<{ nono_ano: boolean; pronta: boolean; quizzes_abertos: number; quizzes_total?: number; respostas_7d: number }>(
      `${PROF}/turmas/${encodeURIComponent(id)}/resumo-da-pratica`,
    ),
  retirar: (id: string, liberacao: string) =>
    chamar<{ ok: boolean }>(`${PROF}/turmas/${encodeURIComponent(id)}/liberacoes/${encodeURIComponent(liberacao)}`, {
      method: "DELETE",
    }),
  /** Com a turma, o servidor usa o ano dela (spec 20261227-1700, D2). */
  descritores: (componente: string, turmaId?: string) =>
    chamar<{ descritores: { codigo: string; descricao: string; questoes: number }[] }>(
      `${PROF}/descritores?componente=${encodeURIComponent(componente)}` +
        (turmaId ? `&turma_id=${encodeURIComponent(turmaId)}` : ""),
    ),
  /** Todos os descritores do componente, também os sem questão no banco (detalhe do descritor). */
  descritoresTodos: (componente: string, de: { turmaId?: string; ano?: string } = {}) =>
    chamar<{ descritores: { codigo: string; descricao: string; questoes: number }[] }>(
      `${PROF}/descritores?componente=${encodeURIComponent(componente)}&todos=true` +
        (de.ano ? `&ano=${encodeURIComponent(de.ano)}` : de.turmaId ? `&turma_id=${encodeURIComponent(de.turmaId)}` : ""),
    ),
};

// --- acompanhamento e banco de questões (specs/20261227-0954-acompanhamento-da-pratica) -------------------------

export const ORIGEM_DA_QUESTAO: Record<string, string> = {
  EDUTRILHA: "Semente do EduTrilha",
  TUTOR_VARIANTE: "Variante do Tutor",
  TUTOR_NOVO: "Nova do Tutor",
};

export interface QuestaoResumo {
  id: string;
  componente: string;
  ano: string;
  descritor: string;
  nivel: number | null;
  origem: string;
  enunciado: string;
  tem_figura: boolean;
}

export interface ListaDoBanco {
  total: number;
  pagina: number;
  por_pagina: number;
  questoes: QuestaoResumo[];
  por_descritor: { descritor: string; questoes: number }[];
  anos: string[];
  turmas: { id: string; nome: string }[];
}

export interface QuestaoCompleta extends QuestaoResumo {
  texto_base: string;
  alternativas: Alternativa[];
  gabarito: string;
  resolucao: string;
  figura: string | null;
  figura_descricao: string;
}

export interface UsoDaQuestao {
  id: string;
  componente: string;
  descritor: string;
  nivel: number | null;
  enunciado: string;
  gabarito: string | null;
  vezes: number;
  alunos: number;
  feitas: number;
  certas: number;
  acerto: number | null;
  alternativas: Record<string, number>;
  distrator: string | null;
  poucas: boolean;
}

export interface Acerto {
  feitas: number;
  certas: number;
  acerto: number | null;
}

export interface AlunoNoAcompanhamento extends Acerto {
  codigo: string;
  nome: string;
  praticou: boolean;
  ultima: string | null;
  respostas: number;
  componentes: Record<string, Acerto>;
}

export interface Acompanhamento {
  periodo: string;
  resumo: ({ componente: string; alunos: number; respostas: number } & Acerto)[];
  por_descritor: ({ componente: string; descritor: string } & Acerto)[];
  por_semana: ({ semana: string; componente: string } & Acerto)[];
  alunos: AlunoNoAcompanhamento[];
  praticaram: number;
  total_alunos: number;
}

export interface QuizDaTurma {
  id: string;
  nome: string;
  componente: string;
  descritores: string[];
  abre_em: string;
  fecha_em: string;
  encerrado_em: string | null;
  questoes: number;
  comecaram: number;
  terminaram: number;
  media: number | null;
}

export interface RespostaDoAluno {
  id: string;
  componente: string;
  descritor: string;
  enunciado: string;
  alternativa: string;
  gabarito: string | null;
  acertou: boolean;
  primeira: boolean;
  quando: string;
  quiz_id: string | null;
  quiz: string | null;
}

export interface AvaliacaoNoEduTrilha {
  faixa: number | null;
  nome_da_faixa: string;
  nivel: number | null;
  proficiencia: number | null;
  acertos: number | null;
  itens: number | null;
  avaliacao: string;
  ano_avaliado?: string;
  publicada_em: string | null;
  demonstracao: boolean;
}

/** O que o EduTrilha tem do aluno (spec 20261227-1532, D1). */
export interface EduTrilhaDoAluno {
  componentes: {
    componente: string;
    ultima: AvaliacaoNoEduTrilha;
    evolucao: Pick<AvaliacaoNoEduTrilha, "avaliacao" | "publicada_em" | "proficiencia" | "faixa" | "nome_da_faixa" | "nivel">[];
    por_descritor: Record<string, { itens: number; acertos: number }>;
  }[];
}

export interface PaginaDoAluno {
  aluno: { codigo: string; nome: string };
  turma: { id: string; nome: string };
  periodo: string;
  resumo: { respostas: number; ultima: string | null; componentes: ({ componente: string; respostas: number } & Acerto)[] } & Acerto;
  por_descritor: ({ componente: string; descritor: string } & Acerto)[];
  por_semana: ({ semana: string; componente: string } & Acerto)[];
  quizzes: { id: string; nome: string; componente: string; abre_em: string; questoes: number; respondidas: number; certas: number; nota: number | null }[];
  respostas: { total: number; pagina: number; por_pagina: number; respostas: RespostaDoAluno[] };
  edutrilha?: EduTrilhaDoAluno | null;
}

const q = (params: Record<string, string | number | null | undefined>) => {
  const u = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v !== null && v !== undefined && v !== "") u.set(k, String(v));
  const s = u.toString();
  return s ? `?${s}` : "";
};
const T = (id: string) => `${PROF}/turmas/${encodeURIComponent(id)}`;

export const acompanhamento = {
  banco: (f: { componente?: string; ano?: string; descritor?: string; nivel?: string; origem?: string; busca?: string; pagina?: number }) =>
    chamar<ListaDoBanco>(`${PROF}/questoes${q(f)}`),
  questao: (id: string) => chamar<{ questao: QuestaoCompleta; uso: UsoDaQuestao | null }>(`${PROF}/questoes/${encodeURIComponent(id)}`),
  visaoGeral: (turma: string, periodo: string) => chamar<Acompanhamento>(`${T(turma)}/acompanhamento${q({ periodo })}`),
  questoes: (turma: string, f: { periodo: string; componente?: string; descritor?: string; origem?: string; ordem?: string }) =>
    chamar<{ periodo: string; questoes: UsoDaQuestao[]; total: number }>(`${T(turma)}/questoes${q(f)}`),
  aluno: (turma: string, codigo: string, periodo: string, pagina = 1) =>
    chamar<PaginaDoAluno>(`${T(turma)}/alunos/${encodeURIComponent(codigo)}${q({ periodo, pagina })}`),
};

// --- quiz ---------------------------------------------------------------------------------------------------------

export interface QuizNaTela {
  id: string;
  nome: string;
  componente: string;
  descritores: string[];
  abre_em: string;
  fecha_em: string;
  encerrado_em: string | null;
  estado: "agendado" | "aberto" | "encerrado";
  modo_jogo?: boolean;
  /** spec 20261227-1532 (D10): os alunos veem o top 5 quando o quiz fechar. */
  ranking_para_alunos?: boolean;
}

export interface VisaoDoQuiz {
  quiz: QuizNaTela & { questoes: number };
  turma: { id: string; nome: string };
  pode_mudar: boolean;
  numeros: { alunos: number; terminaram: number; em_andamento: number; nao_comecaram: number; media: number | null };
  distribuicao: { faixa: string; alunos: number }[];
  questoes: (UsoDaQuestao & { posicao: number })[];
  por_descritor: ({ descritor: string } & Acerto)[];
  alunos: {
    codigo: string;
    nome: string;
    situacao: "terminou" | "em_andamento" | "nao_comecou";
    respondidas: number;
    certas: number;
    nota: number | null;
    respostas: Record<string, { alternativa: string; acertou: boolean }>;
    /** Só com modo jogo. */
    pontos?: number;
    maior_sequencia?: number;
    conquistas?: string[];
  }[];
}

export interface LugarNoRanking {
  lugar: number;
  nome: string;
  pontos: number;
  certas: number;
  maior_sequencia: number;
}

export interface PodioDoQuiz {
  quiz: { id: string; nome: string; estado?: QuizNaTela["estado"]; ranking_para_alunos?: boolean };
  turma: { id: string; nome: string };
  jogaram: number;
  terminaram: number;
  podio: LugarNoRanking[];
  /** Todos que jogaram, em ordem (pontos, acertos, nome): spec 20261227-1532, D10. */
  ranking?: LugarNoRanking[];
}

/** O que o aluno vê do ranking: top 5 com o nome curto, o próprio lugar e quantos jogaram. */
export interface RankingParaOAluno {
  primeiros: { lugar: number; nome_curto: string; pontos: number }[];
  meu_lugar: number | null;
  jogaram: number;
}

export interface PedidoDeQuiz {
  nome: string;
  componente: string;
  descritores: string[];
  quantidade: number;
  abre_em?: string;
  fecha_em: string;
  questoes?: string[];
  modo_jogo?: boolean;
  ranking_para_alunos?: boolean;
}

const QZ = (id: string) => `${PROF}/quizzes/${encodeURIComponent(id)}`;

export const quizProfessor = {
  lista: (turma: string) =>
    chamar<{ quizzes: (QuizDaTurma & { estado: QuizNaTela["estado"] })[]; total_alunos: number }>(`${T(turma)}/quizzes`),
  criar: (turma: string, p: PedidoDeQuiz) =>
    chamar<{ quiz: QuizNaTela }>(`${T(turma)}/quizzes`, { method: "POST", body: JSON.stringify(p) }),
  visao: (id: string) => chamar<VisaoDoQuiz>(QZ(id)),
  trocar: (id: string, posicao: number) => chamar<{ questao: string }>(`${QZ(id)}/trocar`, { method: "POST", body: JSON.stringify({ posicao }) }),
  sortear: (id: string) => chamar<{ questoes: string[] }>(`${QZ(id)}/sortear`, { method: "POST" }),
  encerrar: (id: string) => chamar<{ ok: boolean }>(`${QZ(id)}/encerrar`, { method: "POST" }),
  reabrir: (id: string, fecha_em?: string) =>
    chamar<{ ok: boolean }>(`${QZ(id)}/reabrir`, { method: "POST", body: JSON.stringify({ fecha_em: fecha_em ?? null }) }),
  apagar: (id: string) => chamar<{ ok: boolean }>(QZ(id), { method: "DELETE" }),
  podio: (id: string) => chamar<PodioDoQuiz>(`${QZ(id)}/podio`),
  ranking: (id: string, para_alunos: boolean) =>
    chamar<{ ranking_para_alunos: boolean }>(`${QZ(id)}/ranking`, { method: "POST", body: JSON.stringify({ para_alunos }) }),
  /** O QR Code do link do quiz, em SVG (spec 20261227-1532, D9). `origem` é o endereço que o professor usa. */
  qr: async (id: string, origem: string) =>
    (await pedir(`${QZ(id)}/qr.svg?origem=${encodeURIComponent(origem)}`)).text(),
};

/** O link que leva o aluno direto ao quiz: código da turma já preenchido e o quiz aberto depois do nome. */
export function linkDoQuiz(origem: string, codigo: string, quizId: string): string {
  return `${origem}/aluno?${new URLSearchParams({ codigo, quiz: quizId }).toString()}`;
}

export interface QuizDoAluno extends QuizNaTela {
  questoes: number;
  respondidas: number;
  certas: number | null;
  terminou: boolean;
  pontos?: number | null;
}

export interface ResultadoDoQuiz {
  quiz: QuizNaTela;
  total: number;
  respondidas: number;
  certas: number;
  questoes: {
    numero: number;
    descritor: string;
    descricao_do_descritor?: string;
    enunciado: string;
    respondida: boolean;
    alternativa: string | null;
    acertou: boolean | null;
    gabarito: string | null;
    resolucao: string | null;
  }[];
  jogo?: { pontos: number; maior_sequencia: number; conquistas: string[]; posicao: PosicaoNoQuiz };
  ranking?: RankingParaOAluno;
}

const AQ = (id: string) => `${ALUNO}/quizzes/${encodeURIComponent(id)}`;

export const quizAluno = {
  lista: () => chamar<{ quizzes: QuizDoAluno[] }>(`${ALUNO}/quizzes`),
  proxima: (id: string) =>
    chamar<{ questao: QuestaoPublica | null; numero?: number; respondidas: number; total: number; terminou?: boolean; encerrado?: boolean; quiz: QuizNaTela }>(
      `${AQ(id)}/proxima`,
    ),
  responder: (id: string, questao: string, alternativa: string) =>
    chamar<Resultado>(`${AQ(id)}/responder`, { method: "POST", body: JSON.stringify({ questao, alternativa }) }),
  resultado: (id: string) => chamar<ResultadoDoQuiz>(`${AQ(id)}/resultado`),
  posicao: (id: string) => chamar<PosicaoNoQuiz>(`${AQ(id)}/posicao`),
};

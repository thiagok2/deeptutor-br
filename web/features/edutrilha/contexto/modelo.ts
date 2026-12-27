import type { FichaFaixa, FichaTurma } from "../identidade/useFicha";

export const COMPONENTES: Record<string, string> = { LP: "Língua Portuguesa", MT: "Matemática" };
export const rotuloComponente = (c: string) => COMPONENTES[c.toUpperCase()] ?? c;

export interface EstacaoDaTurma {
  componente: string;
  faixa: string;
  nome: string;
  quantidade: number;
  /** A faixa seguinte do mesmo componente (metáfora: estação atual → próxima), se houver. */
  proxima: string | null;
}

const ordem = (f: FichaFaixa) => (/^\d{1,2}$/.test(f.faixa) ? Number(f.faixa) : null);

/**
 * As estações de verdade da turma: faixa numerada e com alunos. A faixa "Sem resultado nesta rodada"
 * (sem número) e as vazias não viram widget (decisão de 11/12/2026).
 */
export function estacoesDaTurma(turma: FichaTurma): EstacaoDaTurma[] {
  const validas = turma.faixas.filter((f) => ordem(f) !== null && f.quantidade > 0);
  return validas
    .slice()
    .sort((a, b) => a.componente.localeCompare(b.componente) || ordem(a)! - ordem(b)!)
    .map((f) => {
      const acima = validas
        .filter((o) => o.componente === f.componente && ordem(o)! > ordem(f)!)
        .sort((a, b) => ordem(a)! - ordem(b)!)[0];
      return { componente: f.componente, faixa: f.faixa, nome: f.nome, quantidade: f.quantidade, proxima: acima?.nome ?? null };
    });
}

/** Alunos da turma: o maior total entre os componentes (cada aluno aparece uma vez por componente). */
export function totalDeAlunos(turma: FichaTurma): number {
  const por: Record<string, number> = {};
  for (const f of turma.faixas) por[f.componente] = (por[f.componente] ?? 0) + f.quantidade;
  return Math.max(0, ...Object.values(por));
}

/** "5" vira "5º ano"; quem já vem por extenso ("5º ano", "3ª série") fica como está. */
export const anoPorExtenso = (ano: string) => (/^\d+$/.test(ano.trim()) ? `${ano.trim()}º ano` : ano.trim());

export interface ResumoDaEstacao {
  disponivel: boolean;
  nome?: string;
  alunos?: number;
  sem_resultado?: number;
  proxima?: string | null;
  demonstracao?: boolean;
  descritores?: { codigo: string; descricao: string; acerto_pct: number }[];
}

export type Grupo = "explain" | "plan" | "practice";

/** Pedido pronto de cada atalho, partindo da seleção (R4.6). Nenhum nome ou dado de aluno. */
export function pedidoDoContexto(
  grupo: Grupo,
  turma: FichaTurma,
  estacao: EstacaoDaTurma | null,
  resumo: ResumoDaEstacao | null,
): { label: string; prompt: string } {
  const onde = `${turma.nome}${turma.ano ? ` (${anoPorExtenso(turma.ano)})` : ""}`;
  if (!estacao) {
    const base = {
      explain: `Quero explicar um conteúdo para a turma ${onde}. Sugira conteúdos e uma forma de explicar.`,
      plan: `Monte um plano de aula de 50 minutos para a turma ${onde}, com início, desenvolvimento, atividade e fechamento.`,
      practice: `Crie 5 questões com gabarito comentado para a turma ${onde}.`,
    }[grupo];
    return { label: { explain: "Explicar", plan: "Planejar", practice: "Praticar" }[grupo] + `: ${turma.nome}`, prompt: base };
  }
  const comp = rotuloComponente(estacao.componente);
  const fracos = (resumo?.descritores ?? []).map((d) => `${d.codigo}${d.descricao ? ` (${d.descricao})` : ""}`).join("; ");
  const foco = fracos ? ` Foque nestas competências em que o grupo mais erra: ${fracos}.` : "";
  const grupoTxt = `os alunos da estação ${estacao.nome} em ${comp}, da turma ${onde}`;
  const rumo = estacao.proxima ? ` O objetivo é levá-los à estação ${estacao.proxima}.` : "";
  const rotulo = `${{ explain: "Explicar", plan: "Planejar", practice: "Praticar" }[grupo]}: ${comp} · ${estacao.nome}`;
  const prompt = {
    explain: `Explique, para ${grupoTxt}, o que precisam dominar, com exemplos do dia a dia e uma forma de verificar se entenderam.${foco}${rumo}`,
    plan: `Monte um plano de aula de 50 minutos para ${grupoTxt}, com início, desenvolvimento, atividade e fechamento. Termine com a ## Folha do aluno e a ## Folha do professor (com gabarito), prontas para imprimir.${foco}${rumo}`,
    practice: `Crie 5 questões para ${grupoTxt}, de complexidade adequada à estação, já na ## Folha do aluno e na ## Folha do professor (gabarito comentado), prontas para imprimir.${foco}${rumo}`,
  }[grupo];
  return { label: rotulo, prompt };
}

/** Primeira mensagem ao escolher uma estação: pede ao modelo as boas-vindas e um rumo (nenhum dado de aluno aqui). */
/** Componentes que a turma sem estação pode escolher (spec 20261227-1700, D3). */
export const COMPONENTES_SEM_ESTACAO = ["MT", "LP"] as const;

/** Boas-vindas da turma sem estação (anos leves e de conteúdo): turma e componente, sem dados de estação. */
export function boasVindasDoComponente(turma: FichaTurma, componente: string): string {
  const onde = `${turma.nome}${turma.ano ? ` (${anoPorExtenso(turma.ano)})` : ""}`;
  const leve = turma.tipo === "leve";
  return (
    `Escolhi ${rotuloComponente(componente)} da turma ${onde}. ` +
    "Dê as boas-vindas: diga em poucas linhas o que este ano trabalha e o que ele prepara para os próximos anos, " +
    (leve
      ? "proponha a atividade desta quinzena para cada nível da turma (precisa de apoio, no caminho, avançando) "
      : "proponha uma atividade desta quinzena para a turma toda ") +
    "e termine com uma pergunta para eu escolher o caminho." +
    (leve ? " Quando eu escolher, entregue a Folha do aluno e a Folha do professor, prontas para imprimir." : "")
  );
}

export function boasVindas(turma: FichaTurma, estacao: EstacaoDaTurma): string {
  const onde = `${turma.nome}${turma.ano ? ` (${anoPorExtenso(turma.ano)})` : ""}`;
  return (
    `Escolhi a estação ${estacao.nome} em ${rotuloComponente(estacao.componente)} da turma ${onde}. ` +
    "Dê as boas-vindas a este trabalho: apresente a turma em poucas linhas (quantos alunos, onde estão mais fortes e onde mais erram), " +
    "diga por onde começar e proponha o primeiro passo, terminando com uma pergunta para eu escolher o caminho. " +
    "Meu foco é material de sala: quando eu escolher, entregue a Folha do aluno e a Folha do professor, prontas para imprimir."
  );
}

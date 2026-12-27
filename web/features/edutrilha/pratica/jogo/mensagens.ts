/**
 * fork (EduTrilha): frases fixas do quiz gamificado (spec 20261227-1343, R2.2). Sem IA: um conjunto por situação,
 * sorteado sem repetir a última.
 */

export type Situacao = "acerto" | "dificil" | "erro" | "sequencia" | "intervalo_bem" | "intervalo_volta" | "fim";

const FRASES: Record<Situacao, string[]> = {
  acerto: ["Mandou bem!", "Isso aí!", "Certinho!", "Acertou em cheio!", "Boa!", "Na mosca!"],
  dificil: [
    "Você acertou uma das difíceis!",
    "Poucos chegaram aqui. Você chegou!",
    "Desafio vencido!",
    "Essa era para os fortes!",
    "Questão difícil, resposta certa!",
    "Você foi além nessa!",
  ],
  erro: [
    "Quase! Veja a resolução e siga em frente.",
    "Errar faz parte da trilha. Bora para a próxima!",
    "Essa foi difícil. A próxima é sua!",
    "Respira e continua: você está aprendendo.",
    "Não foi dessa vez. Leia a resolução com calma.",
    "Toda estação tem uma subida. Vamos lá!",
  ],
  sequencia: ["Em sequência!", "Embalado!", "Não para mais!", "Que trilha!", "Seguindo firme!", "Pegou o ritmo!"],
  intervalo_bem: [
    "Você está voando nesta trilha!",
    "Que viagem boa até aqui!",
    "Mais uma estação vencida!",
    "Segue assim que o destino está perto!",
    "Ótimo ritmo!",
    "Trem no horário!",
  ],
  intervalo_volta: [
    "Toda trilha tem curvas. Bora para a próxima estação!",
    "Ainda dá tempo de subir!",
    "Respira: a próxima questão é nova chance.",
    "Cada acerto conta. Vamos?",
    "O importante é seguir em frente!",
    "Você está aprendendo a cada estação.",
  ],
  fim: ["Chegou ao destino!", "Trilha concluída!", "Você terminou o quiz!", "Fim da viagem!", "Missão cumprida!", "Destino alcançado!"],
};

const ultima: Partial<Record<Situacao, number>> = {};

export function frase(situacao: Situacao, acaso: () => number = Math.random): string {
  const lista = FRASES[situacao];
  let i = Math.floor(acaso() * lista.length);
  if (i === ultima[situacao]) i = (i + 1) % lista.length;
  ultima[situacao] = i;
  return lista[i];
}

/** A frase da posição (R5): faixa de cima, ou o que falta para subir; nunca "você está em último". */
export function fraseDaPosicao(p: { faixa: number | null; falta_para_subir: number; jogaram: number }): string {
  const quantos = p.jogaram === 1 ? "1 já jogou" : `${p.jogaram} já jogaram`;
  if (p.jogaram <= 1) return "Você é o primeiro a jogar este quiz!";
  if (p.falta_para_subir === 0) return `Você está no topo! (${quantos})`;
  if (p.faixa) return `Você está entre os ${p.faixa}% com mais pontos (${quantos}).`;
  const n = p.falta_para_subir;
  return `${n === 1 ? "Falta 1 acerto" : `Faltam ${n} acertos`} para você subir (${quantos}).`;
}

export const CONQUISTAS: Record<string, { nome: string; icone: string; descricao: string }> = {
  terminou: { nome: "Chegou à estação final", icone: "🚉", descricao: "Respondeu todas as questões" },
  sequencia_3: { nome: "Embalado", icone: "🔥", descricao: "3 acertos seguidos" },
  sequencia_5: { nome: "Imparável", icone: "🚀", descricao: "5 acertos seguidos" },
  dificil: { nome: "Desafio vencido", icone: "⛰️", descricao: "Acertou uma questão que muitos erram" },
  sem_erro: { nome: "Trilha perfeita", icone: "🏆", descricao: "Terminou sem errar" },
  virada: { nome: "Virada", icone: "🔄", descricao: "Errou duas e acertou três seguidas" },
};

/** O intervalo aparece depois das questões 3, 6, 9… e da metade, nunca depois da última (R4.1). */
export function temIntervalo(numero: number, total: number): boolean {
  if (numero >= total) return false;
  return numero % 3 === 0 || numero === Math.ceil(total / 2);
}

/** Quiz gamificado (specs/20261227-1343-quiz-gamificado): reação, intervalo, barra da turma, celebração, som, movimento. */
import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), replace: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: rede.replace, push: rede.replace }),
  useSearchParams: () => new URLSearchParams(),
}));
vi.mock("@/components/common/MarkdownRenderer", () => ({ default: ({ content }: { content: string }) => <div>{content}</div> }));

import { BarraDaTurma } from "@/features/edutrilha/pratica/jogo/BarraDaTurma";
import { Confete } from "@/features/edutrilha/pratica/jogo/Confete";
import { fraseDaPosicao, temIntervalo } from "@/features/edutrilha/pratica/jogo/mensagens";
import { Reacao } from "@/features/edutrilha/pratica/jogo/Reacao";
import { QuizDoAluno } from "@/features/edutrilha/pratica/QuizDoAluno";

const ok = (corpo: unknown, status = 200) => ({ ok: status < 400, status, headers: new Headers(), json: async () => corpo });

function movimentoReduzido(sim: boolean) {
  Object.defineProperty(window, "matchMedia", {
    configurable: true,
    value: (q: string) => ({ matches: sim && q.includes("reduce"), media: q, addEventListener() {}, removeEventListener() {} }),
  });
}

const QUIZ = {
  id: "qz1",
  nome: "Quiz da trilha",
  componente: "MT",
  descritores: [],
  abre_em: "2026-12-27T10:00:00Z",
  fecha_em: "2026-12-30T10:00:00Z",
  encerrado_em: null,
  estado: "aberto",
  modo_jogo: true,
};
const questao = (n: number) => ({
  questao: `k${n}`,
  componente: "MT",
  descritor: "D28",
  texto_base: "",
  enunciado: `Enunciado ${n}`,
  alternativas: [
    { letra: "A", texto: "um" },
    { letra: "B", texto: "dois" },
  ],
  figura: null,
  figura_descricao: "",
});
const POSICAO = { pontos: 240, sequencia: 2, maior_sequencia: 2, jogaram: 5, faixa: 25, acima_de: 3, falta_para_subir: 1, turma: [0, 100, 140, 240, 400] };

beforeEach(() => {
  rede.fetch.mockReset();
  localStorage.clear();
  movimentoReduzido(false);
});
afterEach(cleanup);

describe("regras da tela", () => {
  it("intervalo depois da 3ª, da 6ª e da metade, nunca depois da última", () => {
    expect([1, 2, 3, 4, 5, 6, 7, 8, 9, 10].filter((n) => temIntervalo(n, 10))).toEqual([3, 5, 6, 9]);
    expect(temIntervalo(3, 3)).toBe(false);
  });

  it("a frase da posição nunca diz último", () => {
    expect(fraseDaPosicao({ faixa: null, falta_para_subir: 2, jogaram: 9 })).toBe("Faltam 2 acertos para você subir (9 já jogaram).");
    expect(fraseDaPosicao({ faixa: 10, falta_para_subir: 0, jogaram: 9 })).toMatch(/topo/);
    expect(fraseDaPosicao({ faixa: 25, falta_para_subir: 1, jogaram: 9 })).toMatch(/entre os 25%/);
  });
});

describe("peças", () => {
  it("acerto de questão difícil: selo dourado, percentual e confete", () => {
    render(<Reacao acertou lance={{ ganhou: 170, total: 410, sequencia: 2, dificil: { acerto: 20, fonte: "turma" } }} fechar={() => {}} />);
    expect(screen.getByText("⭐ Questão difícil")).toBeTruthy();
    expect(screen.getByText("Só 2 em cada 10 da turma acertaram esta!")).toBeTruthy();
    expect(screen.getByTestId("confete")).toBeTruthy();
    expect(screen.getByText(/2 seguidas!/)).toBeTruthy();
  });

  it("erro: sem confete e sem pontos", () => {
    render(<Reacao acertou={false} lance={{ ganhou: 0, total: 240, sequencia: 0, dificil: null }} fechar={() => {}} />);
    expect(screen.queryByTestId("confete")).toBeNull();
    expect(screen.queryByText(/^\+/)).toBeNull();
  });

  it("com movimento reduzido não há confete", () => {
    movimentoReduzido(true);
    render(<Confete />);
    expect(screen.queryByTestId("confete")).toBeNull();
  });

  it("a barra destaca o aluno entre pontos anônimos", () => {
    const { container } = render(<BarraDaTurma posicao={POSICAO} anterior={100} />);
    expect(container.querySelectorAll("[data-eu]")).toHaveLength(1);
    expect(container.querySelectorAll("[data-colega]")).toHaveLength(4);
    expect(screen.getByText("Você está entre os 25% com mais pontos (5 já jogaram).")).toBeTruthy();
  });
});

describe("quiz com modo jogo", () => {
  it("trilha, som desligado e intervalo na metade", async () => {
    let respondidas = 0;
    rede.fetch.mockImplementation(async (url: string) => {
      if (url.endsWith("/qz1/proxima")) return ok({ questao: questao(respondidas + 1), numero: respondidas + 1, respondidas, total: 4, quiz: QUIZ });
      if (url.endsWith("/qz1/responder")) {
        respondidas += 1;
        return ok({ acertou: true, gabarito: "A", resolucao: "Porque sim.", primeira: true, jogo: { ganhou: 100 + 20 * (respondidas - 1), total: 100 * respondidas, sequencia: respondidas, dificil: null } });
      }
      if (url.endsWith("/qz1/resultado")) return ok({ quiz: QUIZ, total: 4, respondidas: 0, certas: 0, questoes: [], jogo: { pontos: 0, maior_sequencia: 0, conquistas: [], posicao: POSICAO } });
      if (url.endsWith("/qz1/posicao")) return ok(POSICAO);
      return ok({});
    });
    render(<QuizDoAluno quizId="qz1" voltar={() => {}} tratar={() => {}} />);
    expect(await screen.findByLabelText(/Trilha do quiz: 0 de 4/)).toBeTruthy();
    expect(screen.getByLabelText("Ligar o som").getAttribute("aria-pressed")).toBe("false");

    for (let n = 1; n <= 2; n++) {
      fireEvent.click(await screen.findByText(`Enunciado ${n}`));
      fireEvent.click(screen.getByLabelText(/um/));
      await act(async () => fireEvent.click(screen.getByText("Confirmar")));
      fireEvent.click(await screen.findByText("Próxima questão"));
    }
    // Depois da 2ª de 4 (a metade): intervalo com a posição.
    expect(await screen.findByText("Estação 2 de 4")).toBeTruthy();
    expect(await screen.findByText("Você está entre os 25% com mais pontos (5 já jogaram).")).toBeTruthy();
    fireEvent.click(screen.getByText("Continuar a viagem →"));
    expect(await screen.findByText("Enunciado 3")).toBeTruthy();
  });

  it("no fim, a celebração com as conquistas", async () => {
    rede.fetch.mockImplementation(async (url: string) => {
      if (url.endsWith("/qz1/proxima")) return ok({ questao: null, terminou: true, respondidas: 4, total: 4, quiz: QUIZ });
      if (url.endsWith("/qz1/resultado"))
        return ok({
          quiz: QUIZ,
          total: 4,
          respondidas: 4,
          certas: 4,
          questoes: [{ numero: 1, descritor: "D28", enunciado: "Enunciado 1", respondida: true, alternativa: "A", acertou: true, gabarito: "A", resolucao: "R" }],
          jogo: { pontos: 520, maior_sequencia: 4, conquistas: ["terminou", "sequencia_3", "sem_erro"], posicao: POSICAO },
        });
      return ok({});
    });
    render(<QuizDoAluno quizId="qz1" voltar={() => {}} tratar={() => {}} />);
    expect(await screen.findByText("Trilha perfeita")).toBeTruthy();
    expect(screen.getByText("Embalado")).toBeTruthy();
    expect(screen.queryByText("Enunciado 1")).toBeNull();
    fireEvent.click(screen.getByText("Rever as questões"));
    expect(screen.getByText("Enunciado 1")).toBeTruthy();
  });
});

describe("professor", () => {
  it("o pódio mostra os 3 primeiros com nome e pontos", async () => {
    const { Podio } = await import("@/features/edutrilha/pratica/acompanhamento/Podio");
    rede.fetch.mockResolvedValue(
      ok({
        quiz: { id: "qz1", nome: "Quiz da trilha" },
        turma: { id: "t1", nome: "9º A" },
        jogaram: 4,
        terminaram: 3,
        podio: [
          { lugar: 1, nome: "Ana", pontos: 620, certas: 5, maior_sequencia: 5 },
          { lugar: 2, nome: "Bia", pontos: 410, certas: 4, maior_sequencia: 2 },
          { lugar: 3, nome: "Caio", pontos: 300, certas: 3, maior_sequencia: 1 },
        ],
      }),
    );
    render(<Podio turmaId="t1" quizId="qz1" />);
    expect(await screen.findByText("Ana")).toBeTruthy();
    expect(screen.getByText("1º")).toBeTruthy();
    expect(screen.getByText("4 alunos jogaram · 3 terminaram")).toBeTruthy();
    expect(rede.fetch.mock.calls[0][0]).toMatch(/\/quizzes\/qz1\/podio$/);
  });
});

describe("ranking na celebração", () => {
  it("aparece quando o resultado traz o ranking", async () => {
    rede.fetch.mockImplementation(async (url: string) => {
      if (url.endsWith("/qz1/proxima")) return ok({ questao: null, encerrado: true, respondidas: 4, total: 4, quiz: { ...QUIZ, estado: "encerrado" } });
      if (url.endsWith("/qz1/resultado"))
        return ok({
          quiz: { ...QUIZ, estado: "encerrado" },
          total: 4,
          respondidas: 4,
          certas: 3,
          questoes: [],
          jogo: { pontos: 300, maior_sequencia: 2, conquistas: [], posicao: POSICAO },
          ranking: { primeiros: [{ lugar: 1, nome_curto: "Ana S.", pontos: 500 }], meu_lugar: 3, jogaram: 5 },
        });
      return ok({});
    });
    render(<QuizDoAluno quizId="qz1" voltar={() => {}} tratar={() => {}} />);
    expect(await screen.findByRole("region", { name: "Ranking da turma" })).toBeTruthy();
    expect(screen.getByText("Ana S.")).toBeTruthy();
  });
});

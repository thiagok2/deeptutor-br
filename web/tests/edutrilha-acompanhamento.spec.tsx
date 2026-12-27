/** Acompanhamento da prática (specs/20261227-0954-acompanhamento-da-pratica): quiz do aluno e visão do quiz. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), replace: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: rede.replace, push: rede.replace }),
  useSearchParams: () => new URLSearchParams(),
}));
vi.mock("@/components/branding/Logo", () => ({ Logo: () => null }));
vi.mock("@/components/common/MarkdownRenderer", () => ({ default: ({ content }: { content: string }) => <div>{content}</div> }));

import { PaginaDoQuiz } from "@/features/edutrilha/pratica/acompanhamento/PaginaDoQuiz";
import { PraticaDoAluno } from "@/features/edutrilha/pratica/PraticaDoAluno";

const ok = (corpo: unknown, status = 200) => ({ ok: status < 400, status, headers: new Headers(), json: async () => corpo });

const QUIZ = {
  id: "qz1",
  nome: "Quiz de porcentagem",
  componente: "MT",
  descritores: ["D28"],
  abre_em: "2026-12-27T10:00:00Z",
  fecha_em: "2026-12-30T10:00:00Z",
  encerrado_em: null,
  estado: "aberto",
};
const QUESTAO = {
  questao: "k1",
  componente: "MT",
  descritor: "D28",
  texto_base: "",
  enunciado: "Quanto é 15% de 140?",
  alternativas: [
    { letra: "A", texto: "14" },
    { letra: "B", texto: "21" },
  ],
  figura: null,
  figura_descricao: "",
};
const INICIO = {
  nome: "Ana",
  turma: { nome: "9º A", escola: "X" },
  componentes: [{ componente: "MT", nome: "Matemática", liberadas: 0, feitas: 0, certas: 0, descritores: [] }],
  sessao_vence: 0,
};

beforeEach(() => {
  rede.fetch.mockReset();
  rede.replace.mockReset();
});
afterEach(cleanup);

describe("quiz do aluno", () => {
  it("abre o quiz, responde a última e vê o resultado", async () => {
    let respondeu = false;
    rede.fetch.mockImplementation(async (url: string) => {
      if (url.endsWith("/inicio")) return ok(INICIO);
      if (url.endsWith("/quizzes")) return ok({ quizzes: [{ ...QUIZ, questoes: 1, respondidas: 0, certas: null, terminou: false }] });
      if (url.endsWith("/qz1/proxima"))
        return ok(respondeu ? { questao: null, terminou: true, respondidas: 1, total: 1, quiz: QUIZ } : { questao: QUESTAO, numero: 1, respondidas: 0, total: 1, quiz: QUIZ });
      if (url.endsWith("/qz1/responder")) {
        respondeu = true;
        return ok({ acertou: true, gabarito: "B", resolucao: "15% de 140 é 21.", primeira: true });
      }
      if (url.endsWith("/qz1/resultado"))
        return ok({
          quiz: QUIZ,
          total: 1,
          respondidas: 1,
          certas: 1,
          questoes: [{ numero: 1, descritor: "D28", enunciado: QUESTAO.enunciado, respondida: true, alternativa: "B", acertou: true, gabarito: "B", resolucao: "15% de 140 é 21." }],
        });
      return ok({});
    });
    render(<PraticaDoAluno />);
    fireEvent.click(await screen.findByRole("button", { name: "Começar o quiz →" }));
    expect(await screen.findByText("Questão 1 de 1")).toBeTruthy();
    fireEvent.click(screen.getByLabelText(/21/));
    fireEvent.click(screen.getByText("Confirmar"));
    fireEvent.click(await screen.findByText("Ver meu resultado"));
    expect(await screen.findByText("Você acertou 1 de 1")).toBeTruthy();
  });

  it("quiz encerrado no meio: avisa e mostra o resultado", async () => {
    rede.fetch.mockImplementation(async (url: string) => {
      if (url.endsWith("/inicio")) return ok(INICIO);
      if (url.endsWith("/quizzes")) return ok({ quizzes: [{ ...QUIZ, questoes: 2, respondidas: 0, certas: null, terminou: false }] });
      if (url.endsWith("/qz1/proxima")) return ok({ questao: QUESTAO, numero: 1, respondidas: 0, total: 2, quiz: QUIZ });
      if (url.endsWith("/qz1/responder")) return ok({ detail: "Este quiz já foi encerrado." }, 409);
      if (url.endsWith("/qz1/resultado"))
        return ok({ quiz: { ...QUIZ, estado: "encerrado" }, total: 2, respondidas: 0, certas: 0, questoes: [] });
      return ok({});
    });
    render(<PraticaDoAluno />);
    fireEvent.click(await screen.findByRole("button", { name: "Começar o quiz →" }));
    fireEvent.click(await screen.findByLabelText(/21/));
    fireEvent.click(screen.getByText("Confirmar"));
    expect(await screen.findByText(/Este quiz já foi encerrado/)).toBeTruthy();
    expect(screen.getByText("Você acertou 0 de 2")).toBeTruthy();
  });
});

describe("visão do quiz (professor)", () => {
  it("mostra participação e, ao escolher o aluno, o que ele marcou", async () => {
    rede.fetch.mockResolvedValue(
      ok({
        quiz: { ...QUIZ, questoes: 1 },
        turma: { id: "t1", nome: "9º A" },
        pode_mudar: false,
        numeros: { alunos: 2, terminaram: 1, em_andamento: 0, nao_comecaram: 1, media: 0 },
        distribuicao: [{ faixa: "0–49%", alunos: 1 }],
        questoes: [
          { id: "Q1", posicao: 1, descritor: "D28", enunciado: QUESTAO.enunciado, gabarito: "B", vezes: 1, certas: 0, acerto: 0, distrator: "A", alternativas: { A: 1, B: 0 } },
        ],
        por_descritor: [{ descritor: "D28", feitas: 1, certas: 0, acerto: 0 }],
        alunos: [
          { codigo: "ALUNO_1", nome: "Ana", situacao: "terminou", respondidas: 1, certas: 0, nota: 0, respostas: { Q1: { alternativa: "A", acertou: false } } },
          { codigo: "ALUNO_2", nome: "Bia", situacao: "nao_comecou", respondidas: 0, certas: 0, nota: null, respostas: {} },
        ],
      }),
    );
    render(<PaginaDoQuiz turmaId="t1" quizId="qz1" />);
    expect(await screen.findByText("1 de 2")).toBeTruthy();
    expect(screen.queryByText("Sortear de novo")).toBeNull(); // já tem resposta: não troca
    fireEvent.click(screen.getByText("Ana"));
    await waitFor(() => expect(screen.getByText("A ✗ (certa: B)")).toBeTruthy());
  });
});

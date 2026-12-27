/** Quiz em primeiro lugar (specs/20261227-1638-quiz-em-primeiro-lugar): destaque, prazo, prática livre atrás do quiz. */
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

import { PraticaDoAluno } from "@/features/edutrilha/pratica/PraticaDoAluno";
import { fraseDoPrazo, pendentes } from "@/features/edutrilha/pratica/QuizDoAluno";
import type { QuizDoAluno } from "@/features/edutrilha/pratica/api";

const ok = (corpo: unknown, status = 200) => ({ ok: status < 400, status, headers: new Headers(), json: async () => corpo });

const daqui = (horas: number) => new Date(Date.now() + horas * 3600000).toISOString();
function quiz(id: string, extra: Partial<QuizDoAluno> = {}): QuizDoAluno {
  return {
    id, nome: `Quiz ${id}`, componente: "MT", descritores: [], abre_em: daqui(-1), fecha_em: daqui(48),
    encerrado_em: null, estado: "aberto", questoes: 10, respondidas: 0, certas: null, terminou: false, ...extra,
  } as QuizDoAluno;
}
const INICIO = {
  nome: "Bia",
  turma: { nome: "9º A", escola: "E" },
  componentes: [{ componente: "MT", nome: "Matemática", liberadas: 5, feitas: 0, certas: 0, descritores: [] }],
  sessao_vence: 0,
};
const QUESTAO = {
  questao: "k1", componente: "MT", descritor: "D28", texto_base: "", enunciado: "Enunciado livre",
  alternativas: [{ letra: "A", texto: "um" }], figura: null, figura_descricao: "",
};

function rotas(quizzes: QuizDoAluno[]) {
  rede.fetch.mockImplementation(async (url: string) => {
    if (url.includes("/aluno/inicio")) return ok(INICIO);
    if (/\/aluno\/quizzes\/[^/]+\/proxima/.test(url)) return new Promise(() => {}); // o quiz abriu: fica carregando
    if (url.includes("/aluno/quizzes")) return ok({ quizzes });
    if (url.includes("/aluno/descritores")) return ok({ descritores: [] });
    if (url.includes("/aluno/proxima")) return ok({ questao: QUESTAO });
    return ok({});
  });
}
const pediuQuestaoLivre = () => rede.fetch.mock.calls.some((c) => String(c[0]).includes("/aluno/proxima"));
const abriuOQuiz = (id: string) => rede.fetch.mock.calls.some((c) => String(c[0]).includes(`/aluno/quizzes/${id}/proxima`));

beforeEach(() => {
  rede.fetch.mockReset();
  rede.replace.mockReset();
});
afterEach(cleanup);

describe("prazo e pendentes", () => {
  it("o prazo em palavras", () => {
    const agora = new Date(2026, 11, 27, 10, 0);
    expect(fraseDoPrazo(new Date(2026, 11, 27, 18, 0).toISOString(), agora)).toBe("fecha hoje às 18h");
    expect(fraseDoPrazo(new Date(2026, 11, 27, 18, 30).toISOString(), agora)).toBe("fecha hoje às 18h30");
    expect(fraseDoPrazo(new Date(2026, 11, 28, 9, 0).toISOString(), agora)).toBe("fecha amanhã às 9h");
    expect(fraseDoPrazo(new Date(2026, 11, 30, 9, 0).toISOString(), agora)).toBe("fecha em 3 dias");
    expect(fraseDoPrazo(new Date(2027, 0, 5, 9, 0).toISOString(), agora)).toBe("fecha em 05/01");
  });

  it("só os abertos e não terminados, o que fecha primeiro na frente", () => {
    const lista = [
      quiz("tarde", { fecha_em: daqui(72) }),
      quiz("feito", { terminou: true }),
      quiz("fechado", { estado: "encerrado" }),
      quiz("agendado", { estado: "agendado" }),
      quiz("cedo", { fecha_em: daqui(5) }),
    ];
    expect(pendentes(lista).map((q) => q.id)).toEqual(["cedo", "tarde"]);
  });
});

describe("prática com quiz pendente", () => {
  it("abre com o destaque, sem a prática livre e sem buscar questão", async () => {
    rotas([quiz("q1", { respondidas: 4 }), quiz("velho", { estado: "encerrado", respondidas: 3 })]);
    render(<PraticaDoAluno />);
    expect(await screen.findByRole("heading", { name: "Seu professor mandou um quiz!" })).toBeTruthy();
    expect(screen.getByText("Você respondeu 4 de 10")).toBeTruthy();
    expect(screen.getByText(/fecha em 2 dias|fecha amanhã/)).toBeTruthy();
    expect(screen.getByRole("region", { name: "Rever quizzes" })).toBeTruthy();
    expect(screen.queryByText("Enunciado livre")).toBeNull();
    expect(pediuQuestaoLivre()).toBe(false);
    fireEvent.click(screen.getByRole("button", { name: "Continuar o quiz →" }));
    await waitFor(() => expect(abriuOQuiz("q1")).toBe(true));
  });

  it("dois pendentes: o que fecha primeiro vai no destaque", async () => {
    rotas([quiz("longe", { fecha_em: daqui(100) }), quiz("perto", { fecha_em: daqui(3) })]);
    render(<PraticaDoAluno />);
    const destaque = await screen.findByRole("region", { name: "Seu professor mandou um quiz!" });
    expect(destaque.textContent).toContain("Quiz perto");
    expect(screen.getByRole("region", { name: "Outros quizzes para fazer" }).textContent).toContain("Quiz longe");
  });

  it("o caminho até a prática livre: link, confirmação e faixa", async () => {
    rotas([quiz("q1")]);
    render(<PraticaDoAluno />);
    fireEvent.click(await screen.findByRole("button", { name: "Quero praticar livre antes" }));
    const dialogo = screen.getByRole("dialog", { name: "Praticar livre antes do quiz?" });
    expect(dialogo.textContent).toContain('O quiz "Quiz q1"');
    expect(document.activeElement?.textContent).toBe("Fazer o quiz");
    fireEvent.keyDown(window, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();

    fireEvent.click(screen.getByRole("button", { name: "Quero praticar livre antes" }));
    fireEvent.click(screen.getByRole("button", { name: "Praticar livre mesmo assim" }));
    expect(await screen.findByText("Enunciado livre")).toBeTruthy();
    expect(screen.getByRole("status").textContent).toContain("Você tem um quiz para fazer: Quiz q1");
    fireEvent.click(screen.getByRole("button", { name: "Fazer agora →" }));
    await waitFor(() => expect(abriuOQuiz("q1")).toBe(true));
  });

  it("'Fazer o quiz' na confirmação abre o quiz", async () => {
    rotas([quiz("q1")]);
    render(<PraticaDoAluno />);
    fireEvent.click(await screen.findByRole("button", { name: "Quero praticar livre antes" }));
    fireEvent.click(screen.getByRole("button", { name: "Fazer o quiz" }));
    await waitFor(() => expect(abriuOQuiz("q1")).toBe(true));
    expect(pediuQuestaoLivre()).toBe(false);
  });
});

describe("prática sem quiz pendente", () => {
  it("fica como antes, com 'Rever quizzes' embaixo", async () => {
    rotas([quiz("feito", { terminou: true, certas: 7 })]);
    render(<PraticaDoAluno />);
    expect(await screen.findByText("Enunciado livre")).toBeTruthy();
    expect(screen.queryByRole("heading", { name: "Seu professor mandou um quiz!" })).toBeNull();
    expect(screen.getByRole("region", { name: "Rever quizzes" }).textContent).toContain("Feito: 7 de 10");
    expect(screen.queryByRole("status")).toBeNull();
  });
});

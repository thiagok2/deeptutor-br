/** Sugestão da quinzena (specs/20261227-1700-especialistas-por-ano, D6): cartão da Home dos anos leves e de conteúdo. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));

import { pedidoDaQuinzena, SugestaoDaQuinzena } from "@/features/edutrilha/quinzena/SugestaoDaQuinzena";
import { CHAVE_IMPRESSAO } from "@/lib/folhas-impressao";

const ok = (corpo: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers(),
  json: async () => corpo,
  text: async () => JSON.stringify(corpo),
});

const LEVE = {
  disponivel: true,
  tipo: "leve",
  componente: "MT",
  numero: 3,
  da_vez: 3,
  total: 20,
  titulo: "Frações no dia a dia",
  habilidade: "EF04MA09. Frações unitárias.",
  atividades: [
    { nivel: "apoio", nome: "Precisa de apoio", texto: "dobrar papel ao meio" },
    { nivel: "caminho", nome: "No caminho", texto: "pizza em 4 partes" },
    { nivel: "avancando", nome: "Avançando", texto: "comparar 1/3 e 1/4" },
  ],
  questoes: ["T-4-1", "T-4-2", "T-4-3", "T-4-4", "T-4-5"],
  descritores: ["EF04MA09"],
  tem_pratica: true,
};
const CONTEUDO = {
  disponivel: true,
  tipo: "conteudo",
  componente: "LP",
  numero: 1,
  total: 20,
  titulo: "Sons das letras",
  habilidade: "EF01LP02.",
  atividades: [{ nivel: "turma", nome: "Turma toda", texto: "roda de leitura" }],
  questoes: [],
  descritores: [],
  tem_pratica: false,
};

function rotas(mapa: Record<string, unknown | ((init?: RequestInit) => unknown)>) {
  rede.fetch.mockImplementation(async (url: string, init?: RequestInit) => {
    const chave = Object.keys(mapa).find((k) => url.includes(k));
    if (!chave) return ok({ detail: `sem rota: ${url}` }, 404);
    const v = mapa[chave];
    return typeof v === "function" ? (v as (i?: RequestInit) => unknown)(init) : ok(v);
  });
}

const chamadas = (trecho: string) => rede.fetch.mock.calls.filter(([url]) => String(url).includes(trecho));

beforeEach(() => {
  rede.fetch.mockReset();
  localStorage.clear();
});
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("sugestão da quinzena", () => {
  it("ano leve: título, botões de questão e atividades por nível; abrir conta uma vez", async () => {
    rotas({ "/quinzena/conteudo": { ok: true }, "/api/edutrilha/quinzena?": LEVE });
    render(<SugestaoDaQuinzena turmaId="t4" nomeDaTurma="4º A" componente="MT" aoConversar={() => {}} />);
    expect(await screen.findByText("Frações no dia a dia")).toBeTruthy();
    expect(screen.getByText("3 de 20")).toBeTruthy();
    for (const nome of ["Folha do aluno", "Folha do professor", "Criar quiz", "Enviar à Prática", "Conversar sobre a quinzena"])
      expect(screen.getByRole("button", { name: new RegExp(nome) })).toBeTruthy();
    const ver = screen.getByRole("button", { name: /Ver atividades/ });
    fireEvent.click(ver);
    expect(screen.getByText("dobrar papel ao meio")).toBeTruthy();
    expect(screen.getByText("Avançando:")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: /Esconder atividades/ }));
    fireEvent.click(screen.getByRole("button", { name: /Ver atividades/ }));
    await waitFor(() => expect(chamadas("/quinzena/conteudo")).toHaveLength(1));
  });

  it("ano de conteúdo (P4): só ver atividades e conversar", async () => {
    rotas({ "/api/edutrilha/quinzena?": CONTEUDO });
    render(<SugestaoDaQuinzena turmaId="t1" nomeDaTurma="1º A" componente="LP" aoConversar={() => {}} />);
    expect(await screen.findByText("Sons das letras")).toBeTruthy();
    expect(screen.getAllByRole("button").map((b) => b.textContent?.trim())).toEqual([
      "Ver atividades",
      "Conversar sobre a quinzena",
    ]);
  });

  it("ano ainda fora da Prática: imprime, mas sem quiz nem envio", async () => {
    rotas({ "/api/edutrilha/quinzena?": { ...LEVE, tem_pratica: false } });
    render(<SugestaoDaQuinzena turmaId="t4" nomeDaTurma="4º A" componente="MT" />);
    expect(await screen.findByRole("button", { name: /Folha do aluno/ })).toBeTruthy();
    expect(screen.queryByRole("button", { name: /Criar quiz/ })).toBeNull();
    expect(screen.queryByRole("button", { name: /Enviar à Prática/ })).toBeNull();
    expect(screen.queryByRole("button", { name: /Conversar/ })).toBeNull();
  });

  it("sem sugestão: não mostra nada", async () => {
    rotas({ "/api/edutrilha/quinzena?": { disponivel: false, tipo: "prova" } });
    const { container } = render(<SugestaoDaQuinzena turmaId="t5" nomeDaTurma="5º A" componente="MT" />);
    await waitFor(() => expect(chamadas("/api/edutrilha/quinzena?")).toHaveLength(1));
    expect(container.innerHTML).toBe("");
  });

  it("folhas: cria o caderno uma vez e manda cada folha à impressão", async () => {
    const aba = { location: { href: "" }, close: vi.fn() };
    vi.spyOn(window, "open").mockReturnValue(aba as unknown as Window);
    rotas({
      "/quinzena/caderno": {
        caderno_id: "CAD-1",
        titulo: "Quinzena 3: Frações no dia a dia",
        ids: ["T-4-1"],
        aluno: "questões do aluno",
        professor: "gabarito",
      },
      "/api/edutrilha/quinzena?": LEVE,
    });
    render(<SugestaoDaQuinzena turmaId="t4" nomeDaTurma="4º A" componente="MT" />);
    fireEvent.click(await screen.findByRole("button", { name: /Folha do aluno/ }));
    await waitFor(() => expect(aba.location.href).toBe("/imprimir"));
    let folha = JSON.parse(localStorage.getItem(CHAVE_IMPRESSAO)!);
    expect(folha).toMatchObject({ tipo: "aluno", conteudo: "questões do aluno", ids: ["T-4-1"] });
    aba.location.href = "";
    fireEvent.click(screen.getByRole("button", { name: /Folha do professor/ }));
    await waitFor(() => expect(aba.location.href).toBe("/imprimir"));
    folha = JSON.parse(localStorage.getItem(CHAVE_IMPRESSAO)!);
    expect(folha).toMatchObject({ tipo: "professor", conteudo: "gabarito" });
    expect(chamadas("/quinzena/caderno")).toHaveLength(1);
  });

  it("criar quiz manda as questões da quinzena; enviar à Prática manda os descritores", async () => {
    const corpos: Record<string, unknown> = {};
    rotas({
      "/quizzes": (init?: RequestInit) => {
        corpos.quiz = JSON.parse(String(init?.body));
        return ok({ quiz: { id: "qz1" } });
      },
      "/liberacoes": (init?: RequestInit) => {
        corpos.pratica = JSON.parse(String(init?.body));
        return ok({ ids: ["l1"], liberados: ["EF04MA09"], ja_estavam: [] });
      },
      "/api/edutrilha/quinzena?": LEVE,
    });
    render(<SugestaoDaQuinzena turmaId="t4" nomeDaTurma="4º A" componente="MT" />);
    fireEvent.click(await screen.findByRole("button", { name: /Criar quiz/ }));
    expect(await screen.findByText(/Quiz criado/)).toBeTruthy();
    expect(screen.getByRole("link", { name: "Ver o quiz" }).getAttribute("href")).toBe("/turma/t4/quiz/qz1");
    expect(corpos.quiz).toMatchObject({ nome: "Quinzena 3: Frações no dia a dia", componente: "MT", questoes: LEVE.questoes });
    fireEvent.click(screen.getByRole("button", { name: /Enviar à Prática/ }));
    expect(await screen.findByText(/enviados à Prática/)).toBeTruthy();
    expect(corpos.pratica).toEqual({ componente: "MT", descritores: ["EF04MA09"] });
  });

  it("conversar escreve o pedido com a turma e a quinzena", async () => {
    const conversar = vi.fn();
    rotas({ "/api/edutrilha/quinzena?": LEVE });
    render(<SugestaoDaQuinzena turmaId="t4" nomeDaTurma="4º A" componente="MT" aoConversar={conversar} />);
    fireEvent.click(await screen.findByRole("button", { name: /Conversar/ }));
    expect(conversar).toHaveBeenCalledWith(pedidoDaQuinzena(LEVE as never, "4º A"));
    expect(conversar.mock.calls[0][0]).toMatch(/quinzena 3 para a turma 4º A: "Frações no dia a dia"/);
  });
});

describe("alunos por nível (ano leve)", () => {
  it("mostra a contagem por componente, sem nomes", async () => {
    const { NiveisDaTurma } = await import("@/features/edutrilha/pratica/PraticaDaTurma");
    render(
      <NiveisDaTurma
        niveis={{ MT: { apoio: 2, caminho: 5, avancando: 3, sem_nivel: 10 }, LP: { apoio: 0, caminho: 0, avancando: 0, sem_nivel: 20 } }}
      />,
    );
    const bloco = screen.getByLabelText("Alunos por nível");
    expect(bloco.textContent).toContain("Matemática");
    expect(bloco.textContent).toContain("Precisa de apoio: 2");
    expect(bloco.textContent).toContain("Sem nível ainda: 20");
  });
});

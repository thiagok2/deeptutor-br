/** Página da turma: detalhes, período, estações com o texto oficial, alunos pelo nome; e o link "Detalhes" no widget. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ContextoDaConversa } from "@/features/edutrilha/contexto/ContextoDaConversa";
import { SeloDeContexto } from "@/features/edutrilha/contexto/SeloDeContexto";
import { anoPorExtenso } from "@/features/edutrilha/contexto/modelo";
import { __reiniciarSelecao } from "@/features/edutrilha/contexto/selecao";
import { TurmaPage } from "@/features/edutrilha/contexto/TurmaPage";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn(), params: new URLSearchParams(), replace: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: rede.replace, push: rede.replace }),
  usePathname: () => "/turma/ta",
  useSearchParams: () => rede.params,
}));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));

const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });
const pagina = {
  disponivel: true,
  turma: { id: "ta", nome: "7º A", etapa: "ENSINO_FUNDAMENTAL", ano: "9º ano", pratica: true, turno: "Matutino", demonstracao: false, escola: "EMEF Alencar", rede: "Rede Municipal" },
  periodo_letivo: { ano: 2026, escopo: "REDE", periodos: [
    { numero: 1, rotulo: "1º Bimestre", inicio: "2026-02-01", fim: "2026-04-20", atual: false },
    { numero: 2, rotulo: "2º Bimestre", inicio: "2026-04-21", fim: "2026-07-08", atual: true } ] },
  total_alunos: 2,
  estacoes: [{ componente: "MT", componente_nome: "Matemática", faixa: "2", nome: "Básico", quantidade: 1, proxima: "Proficiente",
    objetivos: [{ nivel: 3, descricao: "Resolver problemas com frações.\nReconhecer equivalência." }],
    alunos: [{ nome: "Álvaro Souza", proficiencia: 250.5, nivel: 3 }] }],
  alunos: [
    { nome: "Álvaro Souza", estacoes: [{ componente: "MT", faixa: "2", estacao: "Básico", proficiencia: 250.5, nivel: 3 }] },
    { nome: "Beatriz Lima", estacoes: [] } ],
};

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
  rede.replace.mockReset();
  rede.params = new URLSearchParams();
  __reiniciarSelecao();
});
afterEach(cleanup);

describe("TurmaPage", () => {
  it("mostra turma, escola, período atual, estações com o texto e os alunos pelo nome", async () => {
    rede.fetch.mockResolvedValue(ok(pagina));
    render(<TurmaPage turmaId="ta" />);
    expect(await screen.findByRole("heading", { level: 1, name: "7º A" })).toBeTruthy();
    expect(screen.getByText("Ensino Fundamental · 9º ano · Matutino")).toBeTruthy();
    expect(screen.getByText("EMEF Alencar")).toBeTruthy();
    expect(screen.getByText("Rede Municipal")).toBeTruthy();
    expect(screen.getByText(/2º Bimestre · 21\/04 a 08\/07 · agora/)).toBeTruthy();
    expect(screen.getByText(/Matemática · Básico/)).toBeTruthy();
    expect(screen.getByText(/próxima: Proficiente/)).toBeTruthy();
    expect(screen.getByText(/Resolver problemas com frações\./)).toBeTruthy();
    expect(screen.getAllByText(/Álvaro Souza/).length).toBeGreaterThan(1); // na estação e na lista da turma
    expect(screen.getByText("Beatriz Lima")).toBeTruthy();
    expect(screen.getByText("sem resultado nesta rodada")).toBeTruthy();
    expect(screen.getByText("Alunos (2)")).toBeTruthy();
    expect(rede.fetch.mock.calls[0][0]).toBe("/api/edutrilha/contexto/turma/ta");
  });

  /** A página e o resumo da prática, cada um na sua rota; o resto responde vazio. */
  function rotas(paginaDaTurma = pagina, resumo: unknown = { tem_pratica: true, pronta: true, quizzes_abertos: 2, respostas_7d: 5 }) {
    rede.fetch.mockImplementation(async (url: string) => {
      if (url.includes("/contexto/turma/")) return ok(paginaDaTurma);
      if (url.includes("/resumo-da-pratica")) return ok(resumo);
      if (url.includes("/quizzes")) return ok({ quizzes: [], total_alunos: 0 });
      if (url.includes("/descritores")) return ok({ descritores: [] });
      if (url.includes("/pratica/turmas/ta/acompanhamento")) return ok({ alunos: [], resumo: [], descritores: [] });
      if (url.includes("/pratica/turmas/ta"))
        return ok({ turma: { nome: "9º A", ano_escolar: "9º ano", escola: "E" }, pode: true, codigo: null, liberacoes: [] });
      return ok({});
    });
  }

  it("abre em 'Estações e alunos'; a aba da prática traz o chip e não é montada", async () => {
    rotas();
    render(<TurmaPage turmaId="ta" />);
    const abaDaTurma = await screen.findByRole("tab", { name: "Estações e alunos" });
    expect(abaDaTurma.getAttribute("aria-selected")).toBe("true");
    expect(await screen.findByText("2 quizzes abertos")).toBeTruthy();
    expect(screen.getByRole("tabpanel").querySelector('section[aria-label="Estações"]')).toBeTruthy();
    expect(document.querySelector('section[aria-label="Prática dos alunos"]')).toBeNull();
    fireEvent.click(screen.getByRole("tab", { name: /Prática no Tutor/ }));
    expect(rede.replace).toHaveBeenCalledWith("/turma/ta?aba=pratica", { scroll: false });
    fireEvent.keyDown(abaDaTurma, { key: "ArrowRight" });
    expect(rede.replace).toHaveBeenLastCalledWith("/turma/ta?aba=pratica", { scroll: false });
  });

  it("com ?aba=pratica&ver=quizzes abre a prática nos quizzes, e a sub-aba vai para o endereço", async () => {
    rede.params = new URLSearchParams("aba=pratica&ver=quizzes");
    rotas(pagina, { tem_pratica: true, pronta: true, quizzes_abertos: 0, respostas_7d: 0 });
    render(<TurmaPage turmaId="ta" />);
    expect((await screen.findByRole("tab", { name: /Prática no Tutor/ })).getAttribute("aria-selected")).toBe("true");
    expect(await screen.findByText("pronta")).toBeTruthy();
    expect(screen.getByRole("tab", { name: "Quizzes" }).getAttribute("aria-selected")).toBe("true");
    expect(document.querySelector('section[aria-label="Estações"]')).toBeNull();
    fireEvent.click(screen.getByRole("tab", { name: "Questões" }));
    expect(rede.replace).toHaveBeenCalledWith("/turma/ta?aba=pratica&ver=questoes", { scroll: false });
    fireEvent.click(screen.getByRole("tab", { name: "Estações e alunos" }));
    expect(rede.replace).toHaveBeenLastCalledWith("/turma/ta", { scroll: false });
  });

  it("o link antigo novo_quiz=1 abre a prática na sub-aba Quizzes", async () => {
    rede.params = new URLSearchParams("novo_quiz=1");
    rotas();
    render(<TurmaPage turmaId="ta" />);
    expect((await screen.findByRole("tab", { name: /Prática no Tutor/ })).getAttribute("aria-selected")).toBe("true");
    expect(screen.getByRole("tab", { name: "Quizzes" }).getAttribute("aria-selected")).toBe("true");
  });

  it("turma sem prática fica sem abas e sem a prática", async () => {
    rotas({ ...pagina, turma: { ...pagina.turma, ano: "7º ano", pratica: false } });
    render(<TurmaPage turmaId="ta" />);
    await screen.findByRole("heading", { level: 1, name: "7º A" });
    expect(screen.queryByRole("tablist", { name: "Partes da turma" })).toBeNull();
    expect(document.querySelector('section[aria-label="Estações"]')).toBeTruthy();
    expect(rede.fetch.mock.calls.some((c) => String(c[0]).includes("resumo-da-pratica"))).toBe(false);
  });

  it("turma que não é sua ou erro mostra aviso, sem quebrar", async () => {
    rede.fetch.mockResolvedValue(ok({ disponivel: false }));
    render(<TurmaPage turmaId="x" />);
    expect(await screen.findByText(/Não consegui abrir esta turma/)).toBeTruthy();
    cleanup();
    rede.fetch.mockRejectedValue(new Error("fora"));
    render(<TurmaPage turmaId="y" />);
    expect(await screen.findByText(/Não consegui abrir esta turma/)).toBeTruthy();
  });

  it("sem período e sem estações omite a parte e avisa", async () => {
    rede.fetch.mockResolvedValue(ok({ ...pagina, periodo_letivo: null, estacoes: [], alunos: [], total_alunos: 0 }));
    render(<TurmaPage turmaId="ta" />);
    expect(await screen.findByText(/ainda não tem estações/)).toBeTruthy();
    expect(screen.queryByText(/Período letivo/)).toBeNull();
    expect(screen.getByText(/Não encontrei alunos/)).toBeTruthy();
  });
});

describe("Detalhes no widget da turma", () => {
  it("cada turma tem um link para a página dela, separado do botão que seleciona", async () => {
    rede.status.mockResolvedValue({ perfil: "DOCENTE", is_admin: false });
    rede.fetch.mockResolvedValue(ok({
      conta: { id: "u", nome: "M", perfil: "DOCENTE" }, integracao: true,
      ficha: { nome: "M", cargo: "", especialidade: "", demonstracao: false, atual: true, escolas: [],
        turmas: [{ id: "ta", nome: "7º A", etapa: "EF", ano: "9º ano", escola_id: "e", vinculo: "ESP", faixas: [] }] },
    }));
    render(<ContextoDaConversa />);
    const link = await screen.findByLabelText("Detalhes da turma 7º A");
    expect(link.getAttribute("href")).toBe("/turma/ta");
    await waitFor(() => expect(screen.getByText("9º ano")).toBeTruthy()); // sem "º anoº ano"
  });

  it("escolhida a turma com prática, o botão abaixo da caixa de texto leva aos quizzes ou a criar o primeiro; a turma sem prática não tem atalho", async () => {
    rede.status.mockResolvedValue({ perfil: "DOCENTE", is_admin: false });
    const ficha = ok({
      conta: { id: "u", nome: "M", perfil: "DOCENTE" }, integracao: true,
      ficha: { nome: "M", cargo: "", especialidade: "", demonstracao: false, atual: true, escolas: [],
        turmas: [
          { id: "ta", nome: "9º A", etapa: "EF", ano: "9º ano", pratica: true, escola_id: "e", vinculo: "ESP", faixas: [] },
          { id: "tb", nome: "7º B", etapa: "EF", ano: "7º ano", pratica: false, escola_id: "e", vinculo: "ESP", faixas: [] },
        ] },
    });
    let total = 0;
    rede.fetch.mockImplementation(async (u: string) =>
      String(u).includes("resumo-da-pratica")
        ? ok({ tem_pratica: true, pronta: true, quizzes_abertos: total, quizzes_total: total, respostas_7d: 0 })
        : ficha,
    );
    const tela = (emConversa: boolean) => <><ContextoDaConversa /><SeloDeContexto aoTrocar={emConversa ? () => undefined : undefined} /></>;
    const { rerender } = render(tela(false));
    fireEvent.click(await screen.findByRole("button", { name: /9º A/ }));
    // Nenhum quiz na turma: o botão abre o formulário.
    // Na tela inicial há dois, um por largura de tela; o CSS mostra só um.
    const criar = await screen.findAllByRole("link", { name: "Criar quiz" });
    expect(criar.map((a) => a.getAttribute("href"))).toEqual(["/turma/ta?novo_quiz=1", "/turma/ta?novo_quiz=1"]);
    expect(criar.map((a) => /(max-)?md:hidden/.exec(a.className)?.[0])).toEqual(["md:hidden", "max-md:hidden"]);
    // Durante a conversa, continua no mesmo lugar.
    rerender(tela(true));
    expect(screen.getAllByRole("link", { name: "Criar quiz" }).some((a) => !a.className.includes("md:hidden"))).toBe(true);
    rerender(tela(false));
    fireEvent.click(screen.getByRole("button", { name: /9º A: trocar a turma/ }));
    fireEvent.click(await screen.findByRole("button", { name: /7º B/ }));
    await screen.findByRole("button", { name: /7º B: trocar a turma/ });
    expect(screen.queryByRole("link", { name: /quiz/i })).toBeNull();
    // Turma que já tem quiz: o botão abre a lista e mostra os abertos.
    total = 1;
    fireEvent.click(screen.getByRole("button", { name: /7º B: trocar a turma/ }));
    fireEvent.click(await screen.findByRole("button", { name: /9º A/ }));
    const [lista] = await screen.findAllByRole("link", { name: "Quizzes da turma 1 aberto" });
    expect(lista.getAttribute("href")).toBe("/turma/ta?aba=pratica&ver=quizzes");
  });
});

describe("anoPorExtenso", () => {
  it("aceita número puro e texto por extenso", () => {
    expect(anoPorExtenso("5")).toBe("5º ano");
    expect(anoPorExtenso("5º ano")).toBe("5º ano");
    expect(anoPorExtenso("3ª série")).toBe("3ª série");
    expect(anoPorExtenso("")).toBe("");
  });
});

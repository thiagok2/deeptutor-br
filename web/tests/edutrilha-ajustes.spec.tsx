/** Ajustes do acompanhamento (specs/20261227-1532-ajustes-do-acompanhamento): prática recolhível e prazo do quiz. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), replace: vi.fn(), params: new URLSearchParams() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ replace: rede.replace, push: rede.replace }),
  useSearchParams: () => rede.params,
}));
vi.mock("@/components/branding/Logo", () => ({ Logo: () => null }));

import { Quizzes, calcularPrazo } from "@/features/edutrilha/pratica/acompanhamento/Quizzes";

const ok = (corpo: unknown, status = 200) => ({
  ok: status < 400,
  status,
  headers: new Headers(),
  json: async () => corpo,
  text: async () => (typeof corpo === "string" ? corpo : JSON.stringify(corpo)),
});

/** Responde pela rota: a primeira chave contida na URL ganha (função recebe o init). */
function rotas(mapa: Record<string, unknown | ((init?: RequestInit) => unknown)>) {
  rede.fetch.mockImplementation(async (url: string, init?: RequestInit) => {
    const chave = Object.keys(mapa).find((k) => url.includes(k));
    if (!chave) return ok({ detail: `sem rota: ${url}` }, 404);
    const v = mapa[chave];
    return typeof v === "function" ? (v as (i?: RequestInit) => unknown)(init) : ok(v);
  });
}

beforeEach(() => {
  rede.fetch.mockReset();
  localStorage.clear();
});
afterEach(cleanup);

describe("prazo do quiz", () => {
  it("1 dia, 1 semana e 23h59 da data escolhida", () => {
    const abre = new Date(2026, 11, 27, 10, 0);
    expect(calcularPrazo(abre, "dia", "")?.getTime()).toBe(new Date(2026, 11, 28, 10, 0).getTime());
    expect(calcularPrazo(abre, "semana", "")?.getTime()).toBe(new Date(2027, 0, 3, 10, 0).getTime());
    expect(calcularPrazo(abre, "data", "2027-01-05")?.getTime()).toBe(new Date(2027, 0, 5, 23, 59).getTime());
    expect(calcularPrazo(abre, "data", "")).toBeNull();
  });

  function montar() {
    rede.fetch.mockImplementation(async (url: string, init?: RequestInit) => {
      if (url.includes("/descritores")) return ok({ descritores: [{ codigo: "D28", descricao: "Porcentagem", questoes: 40 }] });
      if (url.endsWith("/quizzes") && init?.method === "POST") return ok({ quiz: { id: "q1" } });
      return ok({ quizzes: [], total_alunos: 0 });
    });
    render(<Quizzes turmaId="t1" abrirNovo />);
  }

  it("padrão de 1 dia; '1 semana' manda o prazo de 7 dias", async () => {
    montar();
    expect((await screen.findByRole("radio", { name: "1 dia" })).getAttribute("aria-checked")).toBe("true");
    expect(screen.getByText(/^Fecha em /)).toBeTruthy();
    fireEvent.change(screen.getByPlaceholderText(/Porcentagem/), { target: { value: "Quiz da semana" } });
    fireEvent.click(screen.getByRole("radio", { name: "1 semana" }));
    fireEvent.click(screen.getByText("Sortear e criar quiz"));
    await waitFor(() => {
      const post = rede.fetch.mock.calls.find(([u, i]) => String(u).endsWith("/quizzes") && i?.method === "POST");
      const corpo = JSON.parse(post?.[1].body);
      expect(new Date(corpo.fecha_em).getTime() - new Date(corpo.abre_em).getTime()).toBe(7 * 86400000);
    });
  });

  it("outra data antes da abertura: avisa e não deixa criar", async () => {
    montar();
    fireEvent.click(await screen.findByRole("radio", { name: "Outra data" }));
    fireEvent.change(screen.getByLabelText("Dia do prazo"), { target: { value: "2020-01-01" } });
    expect(screen.getByText("O prazo tem de ser depois da abertura.")).toBeTruthy();
    expect((screen.getByText("Sortear e criar quiz") as HTMLButtonElement).disabled).toBe(true);
  });
});

describe("descritor com detalhe", () => {
  it("abre com a descrição, o acerto do contexto e o atalho para o banco; fecha com Esc", async () => {
    const { Descritor, esquecerDescritores } = await import("@/features/edutrilha/pratica/Descritor");
    esquecerDescritores();
    rede.fetch.mockResolvedValue(
      ok({ descritores: [{ codigo: "D28", descricao: "Resolver problema que envolva porcentagem.", questoes: 41 }] }),
    );
    render(
      <>
        <Descritor codigo="D28" componente="MT" contexto={{ rotulo: "Na turma (últimos 30 dias)", certas: 7, feitas: 20 }} />
        <Descritor codigo="D28" componente="MT" />
        <Descritor codigo="D99" componente="MT" />
      </>,
    );
    const [primeira] = await screen.findAllByTitle("Resolver problema que envolva porcentagem.");
    expect(rede.fetch).toHaveBeenCalledTimes(1); // uma busca por componente, para todas as siglas
    expect(String(rede.fetch.mock.calls[0][0])).toContain("todos=true");
    fireEvent.click(primeira);
    const modal = screen.getByRole("dialog");
    expect(modal.textContent).toContain("Resolver problema que envolva porcentagem.");
    expect(modal.textContent).toContain("Na turma (últimos 30 dias)");
    expect(modal.textContent).toContain("35%");
    expect(modal.textContent).toContain("41 questões no banco");
    expect(screen.getByText("Ver no banco de questões").getAttribute("href")).toBe("/banco-de-questoes?componente=MT&descritor=D28");
    fireEvent.keyDown(window, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
    // Descritor sem descrição: avisa em linguagem simples, sem atalho.
    fireEvent.click(screen.getByText("D99"));
    expect(screen.getByRole("dialog").textContent).toContain("Sem descrição no EduTrilha");
    expect(screen.queryByText("Ver no banco de questões")).toBeNull();
  });

  it("a sigla usa o ano da turma ou o da questão: D1 do 5º não é o D1 do 9º (spec 20261227-1700)", async () => {
    // Sem limpar o cache: as chaves (LP por turma, por ano e sem ano) são só deste teste.
    const { Descritor, DescritoresDaTurma } = await import("@/features/edutrilha/pratica/Descritor");
    rotas({
      "turma_id=t5": { descritores: [{ codigo: "D1", descricao: "Do 5º pela turma.", questoes: 2 }] },
      "ano=5": { descritores: [{ codigo: "D1", descricao: "Do 5º pelo banco.", questoes: 2 }] },
      "todos=true": { descritores: [{ codigo: "D1", descricao: "Do 9º.", questoes: 9 }] },
    });
    render(
      <>
        <DescritoresDaTurma.Provider value="t5">
          <Descritor codigo="D1" componente="LP" />
        </DescritoresDaTurma.Provider>
        <Descritor codigo="D1" componente="LP" ano="5º ano" />
        <Descritor codigo="D1" componente="LP" />
      </>,
    );
    expect(await screen.findByTitle("Do 5º pela turma.")).toBeTruthy();
    expect(await screen.findByTitle("Do 5º pelo banco.")).toBeTruthy();
    expect(await screen.findByTitle("Do 9º.")).toBeTruthy();
    expect(rede.fetch).toHaveBeenCalledTimes(3);
  });
});

describe("EduTrilha na página do aluno", () => {
  const EDU = {
    componentes: [
      {
        componente: "MT",
        ultima: { faixa: 2, nome_da_faixa: "Básico", nivel: 4, proficiencia: 271.5, acertos: 16, itens: 26, avaliacao: "3º ciclo", publicada_em: "2026-11-09T00:00:00Z", demonstracao: true },
        evolucao: [
          { avaliacao: "1º ciclo", publicada_em: "2026-04-01T00:00:00Z", proficiencia: 240, faixa: 1, nome_da_faixa: "Insuficiente", nivel: 2 },
          { avaliacao: "3º ciclo", publicada_em: "2026-11-09T00:00:00Z", proficiencia: 271.5, faixa: 2, nome_da_faixa: "Básico", nivel: 4 },
        ],
        por_descritor: { D28: { itens: 1, acertos: 0 }, D6: { itens: 2, acertos: 2 }, D7: { itens: 1, acertos: 0 } },
      },
    ],
  };
  const PRATICA = [
    { componente: "MT", descritor: "D7", certas: 1, feitas: 4, acerto: 25 },
    { componente: "MT", descritor: "D9", certas: 3, feitas: 3, acerto: 100 },
  ];

  it("a tabela junta as fontes, marca o sinal e põe as de atenção primeiro", async () => {
    const { linhasAvaliacaoXPratica } = await import("@/features/edutrilha/pratica/acompanhamento/NoEduTrilha");
    const linhas = linhasAvaliacaoXPratica("MT", EDU, PRATICA);
    expect(linhas.map((l) => l.descritor)).toEqual(["D7", "D28", "D6", "D9"]);
    expect(linhas[0].sinal).toBe("Errou na avaliação e acerta pouco na prática");
    expect(linhas[1].sinal).toBe("Errou na avaliação e ainda não praticou");
    expect(linhas[2].sinal).toBeNull(); // acertou tudo na avaliação
    expect(linhas[3].avaliacao).toBeNull(); // só na prática
  });

  it("o bloco mostra estação, proficiência, acertos, demonstração e a evolução", async () => {
    const { NoEduTrilha } = await import("@/features/edutrilha/pratica/acompanhamento/NoEduTrilha");
    render(<NoEduTrilha edutrilha={EDU} />);
    expect(screen.getAllByText("Básico").length).toBeGreaterThan(0);
    expect(screen.getByText("demonstração")).toBeTruthy();
    expect(screen.getByText("16 de 26")).toBeTruthy();
    expect(screen.getByRole("img", { name: "Evolução da proficiência" })).toBeTruthy();
  });

  it("sem avaliação, ou com a leitura fora do ar, diz isso em linguagem simples", async () => {
    const { NoEduTrilha } = await import("@/features/edutrilha/pratica/acompanhamento/NoEduTrilha");
    const { rerender } = render(<NoEduTrilha edutrilha={{ componentes: [] }} />);
    expect(screen.getByText("Este aluno ainda não tem avaliação no EduTrilha.")).toBeTruthy();
    rerender(<NoEduTrilha edutrilha={null} />);
    expect(screen.getByText(/Não consegui ler as avaliações do EduTrilha agora/)).toBeTruthy();
  });

  it("a tabela mostra o sinal com texto para o leitor de tela", async () => {
    const { AvaliacaoXPratica } = await import("@/features/edutrilha/pratica/acompanhamento/NoEduTrilha");
    rede.fetch.mockResolvedValue(ok({ descritores: [] }));
    const { container } = render(<AvaliacaoXPratica edutrilha={EDU} pratica={PRATICA} rotuloDaPratica="todo o período" nomeDaAvaliacao={() => "3º ciclo"} />);
    expect(container.querySelectorAll('tr[data-sinal="sim"]')).toHaveLength(2);
    expect(screen.getByLabelText("Errou na avaliação e ainda não praticou")).toBeTruthy();
    expect(screen.getAllByText("não praticou").length).toBe(2); // D28 e D6
  });
});


describe("link e QR Code do quiz", () => {
  const TURMA = { turma: { nome: "9º A", ano_escolar: "9º ano", escola: "E" }, codigo: { codigo: "UA9XJK", vence_em: "2027-01-01" } };

  beforeEach(() => {
    rede.params = new URLSearchParams();
    rede.replace.mockReset();
  });

  it("o professor vê o QR, o link com o código e copia", async () => {
    const { LinkDoQuiz } = await import("@/features/edutrilha/pratica/acompanhamento/LinkDoQuiz");
    const escrever = vi.fn().mockResolvedValue(undefined);
    Object.assign(navigator, { clipboard: { writeText: escrever } });
    rotas({ "/qr.svg": () => ok("<svg xmlns='http://www.w3.org/2000/svg'></svg>"), "/turmas/t1": TURMA });
    render(<LinkDoQuiz turmaId="t1" quizId="qz1" nome="Frações" />);
    fireEvent.click(screen.getByRole("button", { name: "🔗 Link e QR Code" }));
    const img = await screen.findByAltText("QR Code do quiz Frações");
    expect(img.getAttribute("src")).toMatch(/^data:image\/svg\+xml/);
    const link = `${window.location.origin}/aluno?codigo=UA9XJK&quiz=qz1`;
    expect((screen.getByLabelText("Link do quiz") as HTMLInputElement).value).toBe(link);
    const pedidoDoQr = rede.fetch.mock.calls.map((c) => c[0] as string).find((u) => u.includes("qr.svg"))!;
    expect(pedidoDoQr).toContain(`origem=${encodeURIComponent(window.location.origin)}`);
    fireEvent.click(screen.getByRole("button", { name: "Copiar" }));
    await screen.findByRole("button", { name: "Copiado!" });
    expect(escrever).toHaveBeenCalledWith(link);
    fireEvent.click(screen.getByRole("button", { name: "Abrir em tela cheia" }));
    expect(screen.getByRole("dialog", { name: "QR Code do quiz Frações em tela cheia" })).toBeTruthy();
    fireEvent.keyDown(window, { key: "Escape" });
    expect(screen.getByRole("dialog", { name: "Link e QR Code do quiz" })).toBeTruthy();
  });

  it("sem código ativo avisa; sem o pacote do QR mostra só o link", async () => {
    const { LinkDoQuiz } = await import("@/features/edutrilha/pratica/acompanhamento/LinkDoQuiz");
    rotas({ "/turmas/t1": { ...TURMA, codigo: null } });
    render(<LinkDoQuiz turmaId="t1" quizId="qz1" nome="Frações" />);
    fireEvent.click(screen.getByRole("button", { name: "🔗 Link e QR Code" }));
    expect(await screen.findByText(/A turma não tem código ativo/)).toBeTruthy();
    cleanup();
    rotas({ "/qr.svg": () => ok({ detail: "QR Code indisponível neste servidor." }, 501), "/turmas/t1": TURMA });
    render(<LinkDoQuiz turmaId="t1" quizId="qz1" nome="Frações" />);
    fireEvent.click(screen.getByRole("button", { name: "🔗 Link e QR Code" }));
    expect(await screen.findByText(/O QR Code não está disponível agora/)).toBeTruthy();
    expect(screen.getByLabelText("Link do quiz")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Abrir em tela cheia" })).toBeNull();
  });

  it("a entrada pelo link já busca os nomes e leva ao quiz depois do nome", async () => {
    const { EntrarAluno } = await import("@/features/edutrilha/pratica/EntrarAluno");
    rede.params = new URLSearchParams({ codigo: "ua9-xjk", quiz: "qz1" });
    const corpos: string[] = [];
    rotas({
      "/aluno/entrar": (init?: RequestInit) => {
        corpos.push(String(init?.body));
        return ok({ turma: { nome: "9º A", escola: "E" }, alunos: [{ chave: "k1", nome: "Bia" }] });
      },
      "/aluno/escolher": { ok: true },
      "/aluno/inicio": () => ok({ detail: "Sem sessão." }, 401),
    });
    render(<EntrarAluno />);
    fireEvent.click(await screen.findByRole("button", { name: "Bia" }));
    await waitFor(() => expect(rede.replace).toHaveBeenCalledWith("/aluno/pratica?quiz=qz1"));
    expect(JSON.parse(corpos[0])).toEqual({ codigo: "UA9XJK" });
    expect(screen.queryByRole("button", { name: /Continuar como/ })).toBeNull();
  });

  it("com sessão aberta, oferece continuar, mas mostra a lista de nomes", async () => {
    const { EntrarAluno } = await import("@/features/edutrilha/pratica/EntrarAluno");
    rede.params = new URLSearchParams({ codigo: "UA9XJK", quiz: "qz1" });
    rotas({
      "/aluno/entrar": { turma: { nome: "9º A", escola: "E" }, alunos: [{ chave: "k1", nome: "Bia" }, { chave: "k2", nome: "Caio" }] },
      "/aluno/inicio": { nome: "Bia", turma: { nome: "9º A", escola: "E" }, componentes: [], sessao_vence: 0 },
    });
    render(<EntrarAluno />);
    fireEvent.click(await screen.findByRole("button", { name: "Continuar como Bia" }));
    expect(rede.replace).toHaveBeenCalledWith("/aluno/pratica?quiz=qz1");
    expect(screen.getByText("Não é você? Toque no seu nome")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Caio" })).toBeTruthy();
  });

  const INICIO = {
    nome: "Bia",
    turma: { nome: "9º A", escola: "E" },
    componentes: [{ componente: "MT", nome: "Matemática", liberadas: 0, feitas: 0, certas: 0, descritores: [] }],
    sessao_vence: 0,
  };
  const QUIZ = { id: "qz1", nome: "Frações", componente: "MT", descritores: [], abre_em: "", fecha_em: "2099-01-01",
    encerrado_em: null, estado: "aberto", questoes: 5, respondidas: 0, certas: null, terminou: false };

  it("a prática abre o quiz do link", async () => {
    const { PraticaDoAluno } = await import("@/features/edutrilha/pratica/PraticaDoAluno");
    rede.params = new URLSearchParams({ quiz: "qz1" });
    rotas({ "/aluno/inicio": INICIO, "/aluno/quizzes/qz1/proxima": () => new Promise(() => {}), "/aluno/quizzes": { quizzes: [QUIZ] } });
    render(<PraticaDoAluno />);
    await waitFor(() =>
      expect(rede.fetch.mock.calls.some((c) => String(c[0]).includes("/aluno/quizzes/qz1/proxima"))).toBe(true));
    expect(screen.queryByText(/ainda não abriu/)).toBeNull();
  });

  it("quiz agendado ou de outra turma: avisa e segue na prática", async () => {
    const { PraticaDoAluno } = await import("@/features/edutrilha/pratica/PraticaDoAluno");
    rede.params = new URLSearchParams({ quiz: "qz1" });
    rotas({ "/aluno/inicio": INICIO, "/aluno/quizzes": { quizzes: [{ ...QUIZ, estado: "agendado" }] } });
    render(<PraticaDoAluno />);
    expect(await screen.findByText("Este quiz ainda não abriu ou não é da sua turma.")).toBeTruthy();
    expect(screen.getByText(/Seu professor ainda não liberou questões/)).toBeTruthy();
    cleanup();
    rotas({ "/aluno/inicio": INICIO, "/aluno/quizzes": { quizzes: [] } });
    render(<PraticaDoAluno />);
    expect(await screen.findByText("Este quiz ainda não abriu ou não é da sua turma.")).toBeTruthy();
  });
});

describe("ranking do quiz", () => {
  it("a criação manda a escolha do ranking (desligada por padrão; some sem modo jogo)", async () => {
    rede.fetch.mockImplementation(async (url: string, init?: RequestInit) => {
      if (url.includes("/descritores")) return ok({ descritores: [{ codigo: "D28", descricao: "Porcentagem", questoes: 40 }] });
      if (url.endsWith("/quizzes") && init?.method === "POST") return ok({ quiz: { id: "q1" } });
      return ok({ quizzes: [], total_alunos: 0 });
    });
    render(<Quizzes turmaId="t1" abrirNovo />);
    const caixa = (await screen.findByLabelText(/ranking \(top 5\)/)) as HTMLInputElement;
    expect(caixa.checked).toBe(false);
    fireEvent.change(screen.getByPlaceholderText(/Porcentagem/), { target: { value: "Quiz" } });
    fireEvent.click(caixa);
    fireEvent.click(screen.getByText("Sortear e criar quiz"));
    await waitFor(() => {
      const post = rede.fetch.mock.calls.find(([u, i]) => String(u).endsWith("/quizzes") && i?.method === "POST");
      expect(JSON.parse(post?.[1].body).ranking_para_alunos).toBe(true);
    });
    cleanup();
    render(<Quizzes turmaId="t1" abrirNovo />);
    fireEvent.click(await screen.findByLabelText(/Modo jogo/));
    expect(screen.queryByLabelText(/ranking \(top 5\)/)).toBeNull();
  });

  it("a tela cheia mostra o pódio e a lista completa", async () => {
    const { Podio } = await import("@/features/edutrilha/pratica/acompanhamento/Podio");
    const ranking = ["Ana", "Bia", "Caio", "Dani", "Eva"].map((nome, i) => ({
      lugar: i + 1, nome, pontos: 500 - i * 100, certas: 5 - i, maior_sequencia: 1 }));
    rede.fetch.mockResolvedValue(ok({ quiz: { id: "qz1", nome: "Quiz" }, turma: { id: "t1", nome: "9º A" }, jogaram: 5,
      terminaram: 5, podio: ranking.slice(0, 3), ranking }));
    render(<Podio turmaId="t1" quizId="qz1" />);
    const lista = await screen.findByRole("region", { name: "Ranking completo" });
    expect(lista.querySelectorAll("li")).toHaveLength(5);
    expect(lista.textContent).toContain("5º");
    expect(lista.textContent).toContain("Eva");
  });

  it("o aluno vê o top 5 com o próprio lugar destacado, ou só o lugar se ficou fora", async () => {
    const { RankingDaTurma } = await import("@/features/edutrilha/pratica/jogo/RankingDaTurma");
    const primeiros = ["Bia C.", "Caio L.", "Dani R.", "Eva M.", "Fabio D."].map((nome_curto, i) => ({
      lugar: i + 1, nome_curto, pontos: 700 - i * 100 }));
    const { rerender } = render(<RankingDaTurma ranking={{ primeiros, meu_lugar: 2, jogaram: 7 }} />);
    expect(screen.getByText("Caio L. (você)").closest("li")?.getAttribute("aria-current")).toBe("true");
    expect(screen.getByText(/Você ficou em/).textContent).toBe("Você ficou em 2º de 7.");
    rerender(<RankingDaTurma ranking={{ primeiros, meu_lugar: 6, jogaram: 7 }} />);
    expect(screen.queryByText(/\(você\)/)).toBeNull();
    expect(screen.getByText(/Você ficou em/).textContent).toBe("Você ficou em 6º de 7.");
  });
});

describe("assuntos com 'todos' já liberado", () => {
  it("as pílulas aparecem incluídas e o botão dá lugar à explicação", async () => {
    const { PraticaDaTurma } = await import("@/features/edutrilha/pratica/PraticaDaTurma");
    rotas({
      "/descritores": { descritores: [{ codigo: "D28", descricao: "Porcentagem", questoes: 40 }, { codigo: "D30", descricao: "", questoes: 5 }] },
      "/turmas/t1": {
        turma: { nome: "9º A", ano_escolar: "9º ano", escola: "E" }, pode: true,
        codigo: { codigo: "UA9XJK", vence_em: "2027-01-01" },
        liberacoes: [{ id: "l1", componente: "MT", descritor: null, por_estacao: false }],
      },
    });
    render(<PraticaDaTurma turmaId="t1" />);
    const pilula = await screen.findByRole("button", { name: /D28/ });
    expect((pilula as HTMLButtonElement).disabled).toBe(true);
    expect(pilula.getAttribute("aria-pressed")).toBe("true");
    expect(pilula.getAttribute("title")).toBe("Porcentagem · Já incluído em todos os assuntos");
    expect(screen.getByText(/Todos os assuntos já estão liberados/)).toBeTruthy();
    expect(screen.queryByRole("button", { name: /Liberar \d+ assunto|Marque os assuntos/ })).toBeNull();
  });
});

describe("tooltip da sigla do descritor", () => {
  it("com a descrição mandada (aluno), mostra o tooltip sem buscar nada", async () => {
    const { SiglaDoDescritor } = await import("@/features/edutrilha/pratica/SiglaDoDescritor");
    rede.fetch.mockReset();
    render(<SiglaDoDescritor codigo="D28" descricao="Resolver problema que envolva porcentagem." />);
    const sigla = screen.getByText("D28");
    expect(sigla.getAttribute("tabindex")).toBe("0");
    const dica = screen.getByRole("tooltip", { hidden: true });
    expect(dica.textContent).toBe("Resolver problema que envolva porcentagem.");
    expect(sigla.getAttribute("aria-describedby")).toBe(dica.id);
    expect(rede.fetch).not.toHaveBeenCalled();
  });

  it("sem descrição, fica só a sigla; no professor, busca a descrição pelo componente", async () => {
    const { SiglaDoDescritor } = await import("@/features/edutrilha/pratica/SiglaDoDescritor");
    const { esquecerDescritores } = await import("@/features/edutrilha/pratica/Descritor");
    render(<SiglaDoDescritor codigo="D99" descricao="" />);
    expect(screen.queryByRole("tooltip", { hidden: true })).toBeNull();
    cleanup();
    esquecerDescritores();
    rede.fetch.mockResolvedValue(ok({ descritores: [{ codigo: "D6", descricao: "Área de figuras planas.", questoes: 3 }] }));
    render(<SiglaDoDescritor codigo="D6" componente="MT" />);
    expect((await screen.findByRole("tooltip", { hidden: true })).textContent).toBe("Área de figuras planas.");
    expect(String(rede.fetch.mock.calls[0][0])).toContain("todos=true");
  });

  it("o cartão da questão do aluno usa a descrição que veio com a questão", async () => {
    const { CartaoDaQuestao } = await import("@/features/edutrilha/pratica/CartaoDaQuestao");
    rede.fetch.mockReset();
    const questao = { questao: "k1", componente: "MT", descritor: "D28", descricao_do_descritor: "Porcentagem.",
      texto_base: "", enunciado: "Quanto é 10% de 50?", alternativas: [{ letra: "A", texto: "5" }], figura: null,
      figura_descricao: "" };
    render(<CartaoDaQuestao questao={questao} escolha={null} escolher={() => {}} resultado={null} ocupado={false}
      confirmar={() => {}} seguir={() => {}} />);
    expect(screen.getByRole("tooltip", { hidden: true }).textContent).toBe("Porcentagem.");
    expect(rede.fetch).not.toHaveBeenCalled();
  });
});

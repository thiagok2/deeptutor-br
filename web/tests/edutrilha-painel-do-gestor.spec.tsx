/** Painel do gestor (specs/20261226-2350-painel-do-gestor): início, menu, números e ações. */
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { inicioDaConta } from "@/features/edutrilha/painel/inicio";
import { ACOES_DO_GESTOR, acoesVisiveis, AVISO_CURTO_DA_LEITURA, AVISO_DA_LEITURA, numeroCurto, WIDGETS_DO_GESTOR } from "@/features/edutrilha/painel/itens";
import { mostrar, PainelDoGestor } from "@/features/edutrilha/painel/PainelDoGestor";
import { MenuVerComo } from "@/features/edutrilha/VerComo";
import { __reiniciarMeuParceiro } from "@/features/edutrilha/gestor/meuParceiro";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn(), push: vi.fn(), replace: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => null }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: rede.replace, push: rede.push }) }));

const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
  rede.push.mockReset();
  rede.replace.mockReset();
  __reiniciarMeuParceiro();
  window.localStorage.clear();
});
afterEach(cleanup);

describe("início do gestor (D2, P3)", () => {
  it("gestor da rede e escolar começam no painel do gestor", () => {
    expect(inicioDaConta({ authenticated: true, is_admin: false, perfil: "GESTOR_REDE" } as never)).toBe("/painel-do-gestor");
    expect(inicioDaConta({ authenticated: true, is_admin: false, perfil: "GESTOR_ESCOLAR" } as never)).toBe("/painel-do-gestor");
  });

  it("professor começa no painel do professor (spec 20261229-0144, D6)", () => {
    expect(inicioDaConta({ authenticated: true, is_admin: false, perfil: "DOCENTE" } as never)).toBe("/painel-do-professor");
  });

  it("admin como gestor da rede ou vendo uma pessoa gestora vai ao painel do gestor (spec 20261231-1253, D2)", () => {
    const comoRede = { conta_id: null, nome: "Rede", perfil: "GESTOR_REDE", rede: { nome: "Rede" } };
    expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: comoRede } as never)).toBe("/painel-do-gestor");
    for (const perfil of ["GESTOR_REDE", "GESTOR_ESCOLAR"]) {
      const pessoa = { conta_id: "u1", nome: "G", perfil };
      expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: pessoa } as never)).toBe("/painel-do-gestor");
      expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: pessoa } as never, "professor")).toBe(
        "/painel-do-professor",
      );
    }
    const semPerfil = { conta_id: "u2", nome: "X", perfil: "" };
    expect(inicioDaConta({ authenticated: true, is_admin: true, ver_como: semPerfil } as never)).toBe("/chat");
  });
});

describe("menu do usuário", () => {
  it("o gestor vê só o item Painel, que leva ao painel dele", async () => {
    rede.status.mockResolvedValue({ authenticated: true, is_admin: false, perfil: "GESTOR_ESCOLAR" });
    render(<MenuVerComo />);
    const item = await screen.findByText("Painel");
    expect(item.closest("a")?.getAttribute("href")).toBe("/painel-do-gestor");
    expect(screen.queryByText("Acessar como gestor de uma rede")).toBeNull();
  });

  it("o professor não vê nada", async () => {
    rede.status.mockResolvedValue({ authenticated: true, is_admin: false, perfil: "DOCENTE" });
    const { container } = render(<MenuVerComo />);
    await waitFor(() => expect(rede.status).toHaveBeenCalled());
    expect(container.textContent).toBe("");
  });
});

describe("números", () => {
  const tokens = WIDGETS_DO_GESTOR.find((w) => w.chave === "tokens")!;
  const conversas = WIDGETS_DO_GESTOR.find((w) => w.chave === "conversas")!;
  const totais = { cadastrados: 3, ativos: 2, conversas: 31, respostas: 120, tokens: 845_000, parcial: false };

  it("tokens em forma curta", () => {
    expect(numeroCurto(950)).toBe("950");
    expect(numeroCurto(845_000)).toBe("845 mil");
    expect(numeroCurto(1_200_000)).toBe("1,2 milhão");
    expect(numeroCurto(2_100_000)).toBe("2,1 milhões");
  });

  it("— sem dado, ≈ quando parcial, … carregando (P4)", () => {
    expect(mostrar(null, conversas, false)).toBe("—");
    expect(mostrar(totais, conversas, true)).toBe("…");
    expect(mostrar(totais, tokens, false)).toBe("845 mil");
    expect(mostrar({ ...totais, parcial: true }, conversas, false)).toBe("≈ 31");
  });
});

describe("ações (R4.2)", () => {
  it("ação sem permissão não aparece", () => {
    expect(acoesVisiveis(null).map((a) => a.chave)).toEqual(["parceiro", "livros"]);
    expect(acoesVisiveis({ normas: true, modo_professor: false, equipe: false }).map((a) => a.chave)).toEqual([
      "parceiro",
      "normas",
      "livros",
    ]);
    expect(acoesVisiveis({ normas: true, modo_professor: true, equipe: true })).toHaveLength(5);
    expect(acoesVisiveis({ normas: true, modo_professor: true, equipe: true, leitura: true, escrita: true })).toHaveLength(7);
  });

  it("a tela mostra o alcance, o geral e só as ações permitidas", async () => {
    rede.fetch.mockResolvedValue(
      ok({
        dias: 7,
        alcance: { tipo: "escola", nome: "Escola A", professores: 10, turmas: 14, cadastrados: 12, ativos: 4, conversas: 31, respostas: 120, tokens: 845000, parcial: false },
        geral: { cadastrados: 60, ativos: 9, conversas: 70, respostas: 300, tokens: 2100000, parcial: false },
        acoes: { normas: true, modo_professor: false, equipe: false },
      }),
    );
    render(<PainelDoGestor />);
    expect(await screen.findByText("Escola: Escola A")).toBeTruthy();
    expect(screen.getByText("últimos 7 dias")).toBeTruthy();
    expect(screen.getByText("845 mil")).toBeTruthy();
    expect(screen.getByText("em todo o Tutor: 9")).toBeTruthy();
    expect(screen.getByText("Conversar com um parceiro que entende das normas e regras")).toBeTruthy();
    expect(screen.queryByText("Conversar como professor")).toBeNull();
    expect(screen.queryByText("Equipe e cota")).toBeNull();
  });

  it("o botão de informação abre o detalhe do número", async () => {
    rede.fetch.mockResolvedValue(
      ok({
        dias: 7,
        alcance: { tipo: "rede", nome: "Rede X", professores: 3, turmas: 14, cadastrados: 3, ativos: 1, conversas: 5, respostas: 7, tokens: 61969, parcial: false },
        geral: { cadastrados: 5, ativos: 2, conversas: 6, respostas: 8, tokens: 68162, parcial: false },
        acoes: { normas: false, modo_professor: false, equipe: false },
      }),
    );
    render(<PainelDoGestor />);
    fireEvent.click(await screen.findByLabelText("O que é Uso do Tutor"));
    const modal = screen.getByRole("dialog", { name: "Uso do Tutor" });
    expect(modal.textContent).toContain("750 palavras");
    expect(modal.textContent).toContain("Todo o Tutor (todas as redes)");
    expect(modal.textContent).toContain("62 mil");
    for (const nome of ["Conversas", "Respostas", "Tokens"]) expect(screen.getByRole("heading", { name: nome })).toBeTruthy();
    fireEvent.click(screen.getByLabelText("Fechar"));
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});

describe("quem usa e como estão os alunos (pedido de 02/01)", () => {
  const base = { professores: 10, turmas: 14, cadastrados: 12, ativos: 4, conversas: 31, respostas: 120, tokens: 1, parcial: false };
  const acoes = { normas: false, modo_professor: false, equipe: false };
  const item = { componente: "LP", rodada: "3º ciclo", alunos: 203, insuficiente: 11, adequado_pct: 72, adequado_pct_inicial: 52, ano: "5º ano" };
  const meta = { etapa: "ANOS_INICIAIS", edicao: 2025, meta_edicao: 2027, escolas: 86, na_meta: 12, perto: 18, unica: null,
    distantes: [{ escola: "Escola Longe", ideb: 4.2, meta: 6.6, falta: 2.4, link: "https://edutrilha.com.br/observatorio/escola/27000001" }] };

  it("rede: escolas usando, diagnóstico com a mudança no ano e caminho da meta", async () => {
    rede.fetch.mockResolvedValue(ok({ dias: 7, geral: null, acoes, alcance: { ...base, tipo: "rede", nome: "Rede X", escolas: 7, escolas_usando: 2,
      aprendizagem: { diagnostico: { ano_letivo: 2026, demonstracao: true, itens: [item, { ...item, componente: "MT", adequado_pct: 50, insuficiente: 0 }] }, metas: [meta] } } }));
    render(<PainelDoGestor />);
    expect((await screen.findByRole("region", { name: "Escolas usando" })).textContent).toContain("2 de 7");
    expect(screen.getByRole("link", { name: /Escola Longe/ }).getAttribute("href")).toBe("https://edutrilha.com.br/observatorio/escola/27000001");
    const lp = screen.getByRole("region", { name: "Língua Portuguesa · 5º ano" });
    expect(lp.textContent).toContain("72%");
    expect(lp.textContent).toContain("+20 pontos desde o começo do ano");
    expect(lp.textContent).toContain("11 alunos de 203 ainda no Insuficiente");
    expect(screen.getByRole("region", { name: "Matemática · 5º ano" }).textContent).toContain("−2 pontos");
    expect(screen.getByText(/Dados de demonstração/)).toBeTruthy();
    const ideb = screen.getByRole("region", { name: "Ideb dos anos iniciais" });
    expect(ideb.textContent).toContain("12 de 86");
    expect(ideb.textContent).toContain("4,2 → 6,6");
  });

  it("escola: professores ativos e quanto falta para a meta dela", async () => {
    const unica = { escola: "Escola A", ideb: 5.6, meta: 6.4, falta: 0.8 };
    rede.fetch.mockResolvedValue(ok({ dias: 7, geral: null, acoes, alcance: { ...base, tipo: "escola", nome: "Escola A", professores_ativos: 3, escolas: 1, escolas_usando: 1,
      aprendizagem: { diagnostico: null, metas: [{ ...meta, escolas: 1, na_meta: 0, distantes: [unica], unica }] } } }));
    render(<PainelDoGestor />);
    expect((await screen.findByRole("region", { name: "Professores ativos" })).textContent).toContain("3 de 10");
    expect(screen.queryByText("Escolas usando")).toBeNull();
    expect(screen.getByRole("region", { name: "Ideb dos anos iniciais" }).textContent).toContain("Meta de 2027: 6,4; faltam 0,8.");
    expect(screen.queryByText("Aprendizagem dos alunos")).toBeNull();
  });

  it("o gestor da rede vê as questões disponíveis num quadro próprio; o da escola, não", async () => {
    rede.fetch.mockResolvedValue(ok({ dias: 7, geral: null, acoes, questoes: { total: 2721, portugues: 1300, matematica: 1421 }, alcance: { ...base, tipo: "rede", nome: "Rede X" } }));
    render(<PainelDoGestor />);
    await screen.findByText("Rede X");
    const quadro = screen.getByRole("region", { name: "Questões disponíveis" }).textContent;
    expect(quadro).toContain("2.721");
    expect(quadro).toContain("1.300 de Português · 1.421 de Matemática");
    fireEvent.click(screen.getByLabelText("O que é Questões disponíveis"));
    expect(screen.getByRole("dialog").textContent).toContain("Total de hoje.");
    cleanup();
    rede.fetch.mockResolvedValue(ok({ dias: 7, geral: null, acoes, questoes: { total: 2721, portugues: 1300, matematica: 1421 }, alcance: { ...base, tipo: "escola", nome: "Escola A" } }));
    render(<PainelDoGestor />);
    await screen.findByText("Escola: Escola A");
    expect(screen.queryByText("Questões disponíveis")).toBeNull();
  });

  it("sem os dados do servidor, os blocos não aparecem", async () => {
    rede.fetch.mockResolvedValue(ok({ dias: 7, geral: null, acoes, alcance: { ...base, tipo: "rede", nome: "Rede X", aprendizagem: null } }));
    render(<PainelDoGestor />);
    await screen.findByText("Rede X");
    expect(screen.queryByText("Escolas usando")).toBeNull();
    expect(screen.queryByText("Caminho até a meta do Ideb")).toBeNull();
  });
});

describe("modo professor leva ao painel do professor (spec 20261229-0144, D6)", () => {
  const painel = {
    dias: 7,
    alcance: { tipo: "escola", nome: "Escola A", professores: 1, turmas: 2, cadastrados: 1, ativos: 1, conversas: 1, respostas: 1, tokens: 1, parcial: false },
    geral: null,
    acoes: { normas: false, modo_professor: true, equipe: false },
  };
  const meu = { perfil: "GESTOR_ESCOLAR", conta: "g1", papel: { tipo: "gestor", pode_modo_professor: true } };
  const porRota = (u: string) => ok(u.includes("meu-parceiro") ? meu : u.includes("/modo") ? { modo: "professor" } : painel);

  it("'Conversar como professor' grava o modo e abre o painel do professor", async () => {
    rede.fetch.mockImplementation(async (u: string) => porRota(u));
    render(<PainelDoGestor />);
    fireEvent.click(await screen.findByText("Conversar como professor"));
    expect(rede.push).toHaveBeenCalledWith("/painel-do-professor");
    expect(window.localStorage.getItem("edutrilha:modo-do-gestor:g1")).toBe("professor");
  });

  it("no modo professor, o painel do gestor manda ao do professor", async () => {
    window.localStorage.setItem("edutrilha:modo-do-gestor:g1", "professor");
    rede.fetch.mockImplementation(async (u: string) => porRota(u));
    render(<PainelDoGestor />);
    await waitFor(() => expect(rede.replace).toHaveBeenCalledWith("/painel-do-professor"));
  });

  it("no modo gestor, fica", async () => {
    rede.fetch.mockImplementation(async (u: string) => porRota(u));
    render(<PainelDoGestor />);
    await screen.findByText("Escola: Escola A");
    await waitFor(() => expect(rede.fetch.mock.calls.some(([u]) => String(u).includes("meu-parceiro"))).toBe(true));
    expect(rede.replace).not.toHaveBeenCalled();
  });
});

describe("livros, Leitura imersiva e Escrita com IA (spec 20261229-0144, D7)", () => {
  const painel = (acoes: Record<string, boolean>) =>
    ok({
      dias: 7,
      alcance: { tipo: "escola", nome: "Escola B", professores: 1, turmas: 1, cadastrados: 1, ativos: 1, conversas: 1, respostas: 1, tokens: 1, parcial: false },
      geral: null,
      acoes: { normas: false, modo_professor: false, equipe: false, ...acoes },
    });

  it("exemplos palavra por palavra (R5.3, R5.4) e uma linha cada (R5.5)", () => {
    const leitura = ACOES_DO_GESTOR.find((a) => a.chave === "leitura")!;
    const escrita = ACOES_DO_GESTOR.find((a) => a.chave === "escrita")!;
    expect(leitura.exemplos).toEqual([
      'ler uma resolução do PDDE ou do Fundeb e perguntar "o que muda para a minha escola?"',
      "ler o boletim do Saeb ou do Ideb da rede (PDF do Inep) e pedir os 3 pontos de atenção",
      "ler o PPP atual antes de revisá-lo",
      "ler o Plano Municipal de Educação e conferir as metas",
      "ler a BNCC ou o ReCAL de um componente para alinhar o plano",
    ]);
    expect(escrita.exemplos).toEqual([
      "plano de ação depois do resultado do Ideb",
      "ofício ou relatório para a secretaria ou o conselho",
      "revisão do PPP, trecho por trecho",
      "pauta e ata da reunião pedagógica ou do conselho de classe",
      "comunicado às famílias",
    ]);
    for (const e of [...leitura.exemplos!, ...escrita.exemplos!]) expect(e.length).toBeLessThanOrEqual(90);
  });

  it("com as duas liberadas: entradas e o aviso curto à vista; exemplos e frase inteira na dica (spec 20261231-1253, D5)", async () => {
    rede.fetch.mockResolvedValue(painel({ leitura: true, escrita: true }));
    render(<PainelDoGestor />);
    expect(await screen.findByText("Leitura imersiva")).toBeTruthy();
    expect(screen.getByText("Escrita com IA")).toBeTruthy();
    expect(screen.getByText("Livros")).toBeTruthy();
    // No cartão: só o aviso curto; nada de lista de exemplos.
    expect(screen.getByRole("note").textContent).toBe(AVISO_CURTO_DA_LEITURA);
    expect(screen.queryByRole("list", { name: "Exemplos de Leitura imersiva" })).toBeNull();
    expect(screen.queryByText(AVISO_DA_LEITURA)).toBeNull();
    // Livros não tem dica; leitura e escrita têm.
    expect(screen.queryByRole("button", { name: "Mais sobre Livros" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Mais sobre Leitura imersiva" }));
    expect((document.querySelector('[data-et="dica"]') as HTMLElement).textContent).toContain(AVISO_DA_LEITURA);
    expect(screen.getByRole("list", { name: "Exemplos de Leitura imersiva" }).querySelectorAll("li")).toHaveLength(5);
    fireEvent.click(screen.getByRole("button", { name: "Mais sobre Escrita com IA" }));
    expect(screen.getByRole("list", { name: "Exemplos de Escrita com IA" }).querySelectorAll("li")).toHaveLength(5);
  });

  it("os números levam à Equipe e cota quando o gestor pode abri-la; o i continua abrindo a explicação", async () => {
    rede.fetch.mockResolvedValue(painel({ equipe: true }));
    render(<PainelDoGestor />);
    const link = await screen.findByRole("link", { name: "Abrir Uso do Tutor na Equipe e cota" });
    expect(link.getAttribute("href")).toBe("/professores");
    expect(screen.getByRole("button", { name: "O que é Uso do Tutor" }).closest("a")).toBeNull();
    cleanup();
    rede.fetch.mockResolvedValue(painel({}));
    render(<PainelDoGestor />);
    await screen.findByText("Livros");
    expect(screen.queryByRole("link", { name: /na Equipe e cota/ })).toBeNull();
  });

  it("o cartão é um botão só, e o i fica fora dele (sem botão dentro de botão)", async () => {
    rede.fetch.mockResolvedValue(painel({ leitura: true, escrita: true }));
    render(<PainelDoGestor />);
    const dica = await screen.findByRole("button", { name: "Mais sobre Leitura imersiva" });
    expect(dica.parentElement?.closest("button")).toBeNull();
  });

  it("as três ficam logo no começo, antes dos números (pedido de 29/12)", async () => {
    rede.fetch.mockResolvedValue(painel({ leitura: true, escrita: true }));
    render(<PainelDoGestor />);
    const topo = await screen.findByTestId("ferramentas-do-gestor");
    await waitFor(() => expect(topo.textContent).toContain("Escrita com IA"));
    expect(topo.textContent).toContain("Livros");
    expect(topo.textContent).toContain("Leitura imersiva");
    expect(topo.textContent).not.toContain("Conversar com um parceiro");
    const numeros = screen.getByText("Uso do Tutor");
    expect(topo.compareDocumentPosition(numeros) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
  });

  it("sem as ações do servidor, só os livros", async () => {
    rede.fetch.mockResolvedValue(painel({}));
    render(<PainelDoGestor />);
    expect(await screen.findByText("Escola: Escola B")).toBeTruthy();
    expect(screen.getByText("Livros")).toBeTruthy();
    expect(screen.queryByText("Leitura imersiva")).toBeNull();
    expect(screen.queryByText("Escrita com IA")).toBeNull();
    expect(screen.queryByText(AVISO_DA_LEITURA)).toBeNull();
  });

  it.each([
    ["Livros", "/learning/books"],
    ["Leitura imersiva", "/learning/reading"],
    ["Escrita com IA", "/co-writer"],
  ])("%s abre %s sem trocar de modo", async (rotulo, tela) => {
    rede.fetch.mockResolvedValue(painel({ leitura: true, escrita: true }));
    render(<PainelDoGestor />);
    fireEvent.click((await screen.findByText(rotulo)).closest("button")!);
    expect(rede.push).toHaveBeenCalledWith(tela);
    expect(window.localStorage.length).toBe(0);
  });
});

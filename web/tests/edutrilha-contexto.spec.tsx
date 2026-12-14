/** Contexto da conversa na tela: turma no topo, estações só da turma, selo, atalhos e envio só com ids. */
import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { AtalhosDoContexto } from "@/features/edutrilha/contexto/AtalhosDoContexto";
import { ContextoDaConversa } from "@/features/edutrilha/contexto/ContextoDaConversa";
import { estacoesDaTurma, pedidoDoContexto } from "@/features/edutrilha/contexto/modelo";
import { SeloDeContexto } from "@/features/edutrilha/contexto/SeloDeContexto";
import { __reiniciarSelecao, contextoParaEnvio, lerSelecao } from "@/features/edutrilha/contexto/selecao";
import { POR_PERFIL } from "@/features/edutrilha/home-guiada";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));

const faixa = (componente: string, f: string, nome: string, quantidade: number) => ({ componente, faixa: f, nome, nivel: null, quantidade });
const turmaA = { id: "ta", nome: "7º A", etapa: "EF", ano: "7", escola_id: "e1", vinculo: "ESP",
  faixas: [faixa("MT", "1", "Insuficiente", 3), faixa("MT", "2", "Básico", 7), faixa("MT", "3", "Proficiente", 5), faixa("MT", "", "", 1), faixa("LP", "2", "Básico", 9)] };
const turmaB = { id: "tb", nome: "8º B", etapa: "EF", ano: "8", escola_id: "e1", vinculo: "ESP", faixas: [faixa("MT", "4", "Avançado", 11)] };
const ficha = (turmas = [turmaA, turmaB], atual = true) => ({
  conta: { id: "u", nome: "Maria Sentinela", perfil: "DOCENTE" }, integracao: true,
  ficha: { nome: "Maria Sentinela", cargo: "", especialidade: "", demonstracao: false, atual, escolas: [], turmas },
});
const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });
const resumo = { disponivel: true, nome: "Básico", alunos: 7, proxima: "Proficiente",
  descritores: [{ codigo: "D15", descricao: "Inferir o sentido de uma palavra.", acerto_pct: 20 }] };

function monta(perfil = "DOCENTE", corpo: unknown = ficha()) {
  rede.status.mockResolvedValue({ perfil, is_admin: false });
  rede.fetch.mockImplementation(async (url: string) => (String(url).includes("/contexto/estacao") ? ok(resumo) : ok(corpo)));
}

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
  __reiniciarSelecao();
});
afterEach(cleanup);

describe("ContextoDaConversa", () => {
  it("lista as turmas no topo e não mostra estação antes de escolher a turma", async () => {
    monta();
    render(<ContextoDaConversa />);
    expect(await screen.findByText("7º A")).toBeTruthy();
    expect(screen.getByText("8º B")).toBeTruthy();
    expect(screen.queryByText("Básico")).toBeNull();
    expect(rede.fetch.mock.calls.some((c) => String(c[0]).includes("/contexto/estacao"))).toBe(false);
  });

  it("depois de escolher a turma mostra só as estações dela, sem a faixa 'sem resultado'", async () => {
    monta();
    render(<ContextoDaConversa />);
    fireEvent.click(await screen.findByText("7º A"));
    expect(await screen.findAllByText(/próxima:/)).toHaveLength(2); // Insuficiente → Básico, Básico → Proficiente
    expect(screen.getByText("Insuficiente")).toBeTruthy();
    expect(screen.queryByText("Avançado")).toBeNull(); // é da outra turma
    expect(screen.getByText("Matemática · 7 alunos")).toBeTruthy();
    expect(screen.getByText("Língua Portuguesa · 9 alunos")).toBeTruthy();
    expect(screen.getAllByText("estação mais avançada")).toHaveLength(2); // Proficiente (MT) e Básico (LP)
  });

  it("trocar a turma remove a estação; escolher de novo a mesma turma desmarca", async () => {
    monta();
    render(<ContextoDaConversa />);
    fireEvent.click(await screen.findByText("7º A"));
    fireEvent.click(await screen.findByText("Insuficiente"));
    expect(lerSelecao()).toEqual({ turmaId: "ta", componente: "MT", faixa: "1" });
    fireEvent.click(screen.getByText("8º B"));
    expect(lerSelecao()).toEqual({ turmaId: "tb" });
    fireEvent.click(screen.getByText("8º B"));
    expect(lerSelecao()).toEqual({});
  });

  it("escolher uma estação só mostra os dados; a conversa começa no botão Iniciar conversa", async () => {
    monta();
    const inicia = vi.fn();
    render(<ContextoDaConversa aoIniciar={inicia} />);
    fireEvent.click(await screen.findByText("7º A"));
    expect(inicia).not.toHaveBeenCalled();
    expect(screen.queryByText("Iniciar conversa")).toBeNull();
    fireEvent.click(await screen.findByText("Insuficiente"));
    expect(inicia).not.toHaveBeenCalled(); // escolher não dispara
    expect(await screen.findByLabelText(/Dados da estação Insuficiente/)).toBeTruthy();
    fireEvent.click(screen.getByText("Iniciar conversa"));
    expect(inicia).toHaveBeenCalledTimes(1);
    expect(inicia.mock.calls[0][0]).toMatch(/boas-vindas/);
    expect(inicia.mock.calls[0][0]).toMatch(/Insuficiente/);
  });

  it("com estação mostra os descritores frágeis do grupo (busca só então)", async () => {
    monta();
    render(<ContextoDaConversa />);
    fireEvent.click(await screen.findByText("7º A"));
    fireEvent.click(await screen.findByText("Matemática · 7 alunos"));
    expect(await screen.findByText(/D15: Inferir o sentido de uma palavra\. · acerto do grupo 20%/)).toBeTruthy();
    const q = String(rede.fetch.mock.calls.find((c) => String(c[0]).includes("/contexto/estacao"))?.[0]);
    expect(q).toContain("turma_id=ta") ;
    expect(q).toContain("faixa=2");
  });

  it("não aparece para gestor, para quem não tem turmas, e não consulta a ficha fora do Docente", async () => {
    monta("GESTOR_REDE");
    const { container } = render(<ContextoDaConversa />);
    await waitFor(() => expect(rede.status).toHaveBeenCalled());
    expect(container.textContent).toBe("");
    expect(rede.fetch).not.toHaveBeenCalled();
    cleanup();
    monta("DOCENTE", ficha([]));
    const vazio = render(<ContextoDaConversa />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(vazio.container.textContent).toBe("");
  });

  it("avisa de forma discreta quando a ficha é a cópia de reserva", async () => {
    monta("DOCENTE", ficha([turmaA], false));
    render(<ContextoDaConversa />);
    expect(await screen.findByText(/dados guardados da última vez/)).toBeTruthy();
  });

  it("recolhe depois de 6 turmas", async () => {
    const muitas = Array.from({ length: 8 }, (_, i) => ({ ...turmaB, id: `t${i}`, nome: `Turma ${i}` }));
    monta("DOCENTE", ficha(muitas));
    render(<ContextoDaConversa />);
    expect(await screen.findByText("Turma 5")).toBeTruthy();
    expect(screen.queryByText("Turma 6")).toBeNull();
    fireEvent.click(screen.getByText("Ver todas (8)"));
    expect(screen.getByText("Turma 7")).toBeTruthy();
  });
});

describe("SeloDeContexto, envio e atalhos", () => {
  it("mostra o selo com turma e estação e o x remove; o envio leva só ids", async () => {
    monta();
    render(<><ContextoDaConversa /><SeloDeContexto /></>);
    fireEvent.click(await screen.findByText("7º A"));
    expect(await screen.findByText("Conversando sobre: 7º A 7º ano")).toBeTruthy();
    expect(contextoParaEnvio()).toEqual({ turma_id: "ta" });
    fireEvent.click(await screen.findByText("Matemática · 7 alunos"));
    expect(await screen.findByText(/estação Básico/)).toBeTruthy();
    expect(contextoParaEnvio()).toEqual({ turma_id: "ta", componente: "MT", faixa: "2" });
    fireEvent.click(screen.getByLabelText("Remover o contexto da conversa"));
    expect(contextoParaEnvio()).toBeUndefined();
    expect(screen.queryByText(/Conversando sobre/)).toBeNull();
  });

  it("seleção guardada de turma que a ficha não tem não vira selo", async () => {
    window.sessionStorage.setItem("edutrilha:contexto-selecao", JSON.stringify({ turmaId: "fantasma" }));
    monta();
    render(<SeloDeContexto />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(screen.queryByText(/Conversando sobre/)).toBeNull();
  });

  it("atalhos partem da estação e do descritor, sem nome de aluno nem do professor", async () => {
    monta();
    const pick = vi.fn();
    render(<><ContextoDaConversa /><AtalhosDoContexto onPick={pick} /></>);
    expect(screen.queryByText(/Explicar/)).toBeNull(); // sem seleção valem os atalhos genéricos
    fireEvent.click(await screen.findByText("7º A"));
    fireEvent.click(await screen.findByText("Matemática · 7 alunos"));
    const botao = await screen.findByText("Planejar: Matemática · Básico");
    await screen.findByText(/D15:/);
    fireEvent.click(botao);
    const prompt = pick.mock.calls[0][0] as string;
    expect(prompt).toContain("estação Básico em Matemática, da turma 7º A (7º ano)");
    expect(prompt).toContain("D15 (Inferir o sentido de uma palavra.)");
    expect(prompt).toContain("levá-los à estação Proficiente");
    expect(prompt).not.toContain("Maria");
  });

  it("pedido só da turma e a regra de estações", () => {
    expect(pedidoDoContexto("practice", turmaA, null, null).prompt).toContain("turma 7º A (7º ano)");
    const e = estacoesDaTurma(turmaA);
    expect(e.map((x) => `${x.componente}${x.faixa}`)).toEqual(["LP2", "MT1", "MT2", "MT3"]);
    expect(e.find((x) => x.componente === "MT" && x.faixa === "1")?.proxima).toBe("Básico");
  });
});

describe("Lista de liberação", () => {
  it("só o Docente tem o contexto", () => {
    expect(POR_PERFIL.DOCENTE.contexto).toBe(true);
    expect(POR_PERFIL.GESTOR_ESCOLAR.contexto).toBe(false);
    expect(POR_PERFIL.GESTOR_REDE.contexto).toBe(false);
  });
});

describe("Ligação no upstream", () => {
  it("o ChatWorkspace monta os widgets, o selo, os atalhos e envia só os ids (falha se um sync apagar)", async () => {
    const { readFileSync } = await import("node:fs");
    const fonte = readFileSync("features/chat/components/ChatWorkspace.tsx", "utf-8");
    for (const marca of ["<ContextoDaConversa", "aoIniciar", "<SeloDeContexto />", "edutrilha_contexto: contextoEdu"]) {
      expect(fonte).toContain(marca);
    }
  });
});

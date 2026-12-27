/** Gestor no modo professor (spec 20261226-1810): passo da escola, voltar ao início e modo por conta. */
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ContextoDaConversa } from "@/features/edutrilha/contexto/ContextoDaConversa";
import { __reiniciarSelecao, lerSelecao } from "@/features/edutrilha/contexto/selecao";
import { __reiniciarAlcance } from "@/features/edutrilha/contexto/useContexto";
import {
  __reiniciarMeuParceiro,
  definirContaDoModo,
  definirModoDoGestor,
  modoParaEnvio,
} from "@/features/edutrilha/gestor/meuParceiro";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));

const faixa = (componente: string, f: string, nome: string, quantidade: number) => ({ componente, faixa: f, nome, nivel: null, quantidade });
const turma = (id: string, nome: string, escola_id: string) => ({
  id, nome, etapa: "EF", ano: "5", escola_id, vinculo: "GESTAO", faixas: [faixa("MT", "2", "Básico", 6)],
});
const escolas = [
  { id: "e1", nome: "Escola Alfa" },
  { id: "e2", nome: "Escola Beta" },
];
const alcance = (lista = escolas, turmas = [turma("t1", "5º A", "e1"), turma("t2", "5º B", "e1"), turma("t3", "5º C", "e2")]) => ({
  ficha: { nome: "Gestora", cargo: "", especialidade: "", demonstracao: false, atual: true, escolas: lista, turmas },
});
const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });

function monta(perfil = "GESTOR_REDE", corpoAlcance: unknown = alcance(), conta = "g1") {
  rede.status.mockResolvedValue({ perfil, is_admin: false });
  rede.fetch.mockImplementation(async (url: string) => {
    const u = String(url);
    if (u.includes("/meu-parceiro")) return ok({ perfil, parceiro: null, padrao: false, da_aula: true, alcanca_turmas: true, conta });
    if (u.includes("/contexto/turmas")) return ok(corpoAlcance);
    return ok({ disponivel: false });
  });
  definirContaDoModo(conta);
  definirModoDoGestor("professor");
}

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
  window.localStorage.clear();
  __reiniciarSelecao();
  __reiniciarAlcance();
  __reiniciarMeuParceiro();
});
afterEach(cleanup);

describe("gestor no modo professor", () => {
  it("escolhe a escola antes da turma; a pílula da escola volta ao passo", async () => {
    monta();
    render(<ContextoDaConversa />);
    expect(await screen.findByText("Escolha a escola")).toBeTruthy();
    expect(screen.queryByText("5º A")).toBeNull();
    fireEvent.click(screen.getByText("Escola Alfa"));
    expect(await screen.findByText("5º A")).toBeTruthy();
    expect(screen.getByText("5º B")).toBeTruthy();
    expect(screen.queryByText("5º C")).toBeNull(); // é da outra escola
    fireEvent.click(screen.getByText("5º A"));
    expect(lerSelecao()).toMatchObject({ escolaId: "e1", turmaId: "t1" });
    fireEvent.click(screen.getByRole("button", { name: "Escola Alfa: trocar a escola" }));
    expect(lerSelecao().turmaId).toBeUndefined();
    expect(screen.getByText("Escola Beta")).toBeTruthy();
  });

  it("com uma escola só, o passo da escola some (gestor escolar)", async () => {
    monta("GESTOR_ESCOLAR", alcance([escolas[0]], [turma("t1", "5º A", "e1")]));
    render(<ContextoDaConversa />);
    expect(await screen.findByText("5º A")).toBeTruthy();
    expect(screen.queryByText("Escolha a escola")).toBeNull();
  });

  it("com mais de 12 escolas aparece a busca", async () => {
    const muitas = Array.from({ length: 14 }, (_, i) => ({ id: `e${i}`, nome: `Escola ${i}` }));
    monta("GESTOR_REDE", alcance(muitas, muitas.map((e, i) => turma(`t${i}`, `Turma ${i}`, e.id))));
    render(<ContextoDaConversa />);
    const busca = await screen.findByRole("searchbox", { name: "Buscar escola" });
    fireEvent.change(busca, { target: { value: "escola 13" } });
    expect(screen.getByText("Escola 13")).toBeTruthy();
    expect(screen.queryByText("Escola 2")).toBeNull();
  });

  it("voltar ao início limpa a seleção e volta ao modo gestor", async () => {
    monta();
    render(<ContextoDaConversa />);
    fireEvent.click(await screen.findByText("Escola Alfa"));
    fireEvent.click(await screen.findByText("5º A"));
    expect(modoParaEnvio()).toBe("professor");
    fireEvent.click(screen.getByRole("button", { name: /Voltar ao início/ }));
    expect(lerSelecao()).toEqual({});
    expect(modoParaEnvio()).toBeUndefined();
  });
});

describe("modo do gestor por conta", () => {
  it("o modo professor de uma conta não passa para outra", () => {
    definirContaDoModo("g1");
    definirModoDoGestor("professor");
    expect(modoParaEnvio()).toBe("professor");
    definirContaDoModo("g2");
    expect(modoParaEnvio()).toBeUndefined();
    definirContaDoModo("g1");
    expect(modoParaEnvio()).toBe("professor");
  });

  it("sem conta conhecida o modo é gestor e nada é gravado", () => {
    definirModoDoGestor("professor");
    expect(modoParaEnvio()).toBeUndefined();
    expect(window.localStorage.length).toBe(0);
  });
});

describe("docente em duas escolas", () => {
  it("também escolhe a escola antes", async () => {
    rede.status.mockResolvedValue({ perfil: "DOCENTE", is_admin: false });
    rede.fetch.mockImplementation(async () =>
      ok({ conta: { id: "u", nome: "Maria", perfil: "DOCENTE" }, integracao: true, ...alcance() }),
    );
    render(<ContextoDaConversa />);
    expect(await screen.findByText("Escolha a escola")).toBeTruthy();
    fireEvent.click(screen.getByText("Escola Beta"));
    expect(await screen.findByText("5º C")).toBeTruthy();
    expect(screen.queryByText(/Voltar ao início/)).toBeNull();
  });
});

/** Papel da tela, parceiro de normas da rede e administrador como gestor da rede (spec 20261226-1810, D8–D10). */
import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ContextoDaConversa } from "@/features/edutrilha/contexto/ContextoDaConversa";
import { SeloDeContexto } from "@/features/edutrilha/contexto/SeloDeContexto";
import { __reiniciarSelecao, alternarTurma, lerSelecao } from "@/features/edutrilha/contexto/selecao";
import { __reiniciarAlcance } from "@/features/edutrilha/contexto/useContexto";
import { HomeDoGestor } from "@/features/edutrilha/gestor/HomeDoGestor";
import { __reiniciarMeuParceiro, modoParaEnvio, type MeuParceiro } from "@/features/edutrilha/gestor/meuParceiro";
import { EscolhaDaRede } from "@/features/edutrilha/papel/EscolhaDaRede";
import { LinhaDoParceiro } from "@/features/edutrilha/papel/ParceiroDaTela";
import { FaixaVerComo, MenuVerComo } from "@/features/edutrilha/VerComo";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));

const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });
const turma = { id: "t1", nome: "5º A", etapa: "EF", ano: "5", escola_id: "e1", vinculo: "ESP",
  faixas: [{ componente: "MT", faixa: "2", nome: "Básico", nivel: null, quantidade: 6 }] };
const fichaDoDocente = {
  conta: { id: "d1", nome: "Maria", perfil: "DOCENTE" }, integracao: true,
  ficha: { nome: "Maria", cargo: "", especialidade: "", demonstracao: false, atual: true, escolas: [], turmas: [turma] },
};
const papel = (tipo: string, extra: Record<string, unknown> = {}) => ({
  tipo, como_rede: false, rede_id: null, pode_modo_professor: tipo !== "docente", normas: false, ...extra,
});
const meuDocente = (normas: boolean): MeuParceiro => ({
  perfil: "DOCENTE", parceiro: null, padrao: false, da_aula: false, conta: "d1", papel: papel("docente", { normas }) as MeuParceiro["papel"],
});
const meuGestor = (normas: boolean): MeuParceiro => ({
  perfil: "GESTOR_REDE", padrao: false, da_aula: true, alcanca_turmas: true, conta: "g1",
  parceiro: { id: "parceiro-do-gestor-maceio", nome: "Parceiro do Gestor · Maceió", rede: "rede municipal de Maceió", observatorio_url: "" },
  papel: papel("gestor_rede", { normas }) as MeuParceiro["papel"],
});

function monta(perfil: string, meu: MeuParceiro, extra: (u: string) => unknown = () => undefined) {
  rede.status.mockResolvedValue({ perfil, is_admin: false });
  rede.fetch.mockImplementation(async (url: string) => {
    const u = String(url);
    const outro = extra(u);
    if (outro !== undefined) return outro;
    if (u.includes("/meu-parceiro")) return ok(meu);
    if (u.includes("/contexto/estacao")) return ok({ disponivel: false });
    return ok(fichaDoDocente);
  });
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

describe("parceiro de normas da rede", () => {
  it("o docente abre as normas por um link: sem turma, e o turno pede 'normas'", async () => {
    monta("DOCENTE", meuDocente(true));
    render(<ContextoDaConversa />);
    expect(await screen.findByText("5º A")).toBeTruthy();
    // Com a turma escolhida o link some (só no primeiro nível da home, ajuste de 27/12).
    act(() => alternarTurma("t1"));
    await waitFor(() => expect(screen.queryByRole("button", { name: "Normas e regras da rede" })).toBeNull());
    act(() => alternarTurma("t1"));
    fireEvent.click(await screen.findByRole("button", { name: "Normas e regras da rede" }));
    expect(modoParaEnvio()).toBe("normas");
    expect(lerSelecao()).toEqual({});
    expect(await screen.findByRole("region", { name: "Normas e regras da rede" })).toBeTruthy();
    expect(screen.queryByText("5º A")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: /Voltar ao início/ }));
    expect(modoParaEnvio()).toBeUndefined();
    expect(await screen.findByText("5º A")).toBeTruthy();
  });

  it("sem parceiro de normas na rede, o link não aparece", async () => {
    monta("DOCENTE", meuDocente(false));
    render(<ContextoDaConversa />);
    expect(await screen.findByText("5º A")).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Normas e regras da rede" })).toBeNull();
  });

  it("na conversa em andamento, o selo mostra as normas", async () => {
    monta("DOCENTE", meuDocente(true));
    render(<ContextoDaConversa />);
    fireEvent.click(await screen.findByRole("button", { name: "Normas e regras da rede" }));
    cleanup();
    render(<SeloDeContexto aoTrocar={() => undefined} />);
    expect(await screen.findByText(/Conversando sobre: Normas e regras da rede/)).toBeTruthy();
  });

  it("o gestor vê o link na home dele, e a home troca para as normas", async () => {
    monta("GESTOR_REDE", meuGestor(true));
    render(<HomeDoGestor dados={meuGestor(true)} />);
    expect(screen.getByText("Parceiro do Gestor · Maceió")).toBeTruthy();
    fireEvent.click(await screen.findByRole("button", { name: "Normas e regras da rede" }));
    expect(modoParaEnvio()).toBe("normas");
    expect(await screen.findByRole("region", { name: "Normas e regras da rede" })).toBeTruthy();
    expect(screen.queryByText("Parceiro do Gestor · Maceió")).toBeNull();
  });

  it("o gestor sem normas na rede não vê o link", async () => {
    monta("GESTOR_REDE", meuGestor(false));
    render(<HomeDoGestor dados={meuGestor(false)} />);
    await waitFor(() => expect(rede.fetch).toHaveBeenCalled());
    expect(screen.queryByRole("button", { name: "Normas e regras da rede" })).toBeNull();
  });
});

describe("administrador como gestor da rede", () => {
  const maceio = { rede_id: "r1", nome: "Rede Municipal de Maceió", uf: "AL", municipio: "Maceió", esfera: "MUNICIPAL", escolas: 7, turmas: 14 };

  it("no menu, o atalho abre a tela separada; a tela dele não muda", async () => {
    rede.status.mockResolvedValue({ is_admin: true, ver_como: null });
    render(<MenuVerComo />);
    const link = await screen.findByRole("link", { name: "Acessar como gestor de uma rede" });
    expect(link.getAttribute("href")).toBe("/como-gestor");
  });

  it("a escolha lista as redes com turma e pede a rede ao servidor", async () => {
    rede.fetch.mockImplementation(async (url: string, init?: { method?: string }) =>
      String(url).endsWith("/ver-como/redes") ? ok({ redes: [maceio], disponivel: true }) : ok({ rede: maceio, metodo: init?.method }),
    );
    render(<EscolhaDaRede />);
    fireEvent.click(await screen.findByText("Rede Municipal de Maceió"));
    expect(screen.getByText("AL · 7 escolas · 14 turmas")).toBeTruthy();
    await waitFor(() =>
      expect(rede.fetch).toHaveBeenCalledWith("/api/edutrilha/ver-como/rede", expect.objectContaining({ method: "POST", body: JSON.stringify({ rede_id: "r1" }) })),
    );
  });

  it("quem não é administrador não escolhe rede", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 403, json: async () => ({}) });
    render(<EscolhaDaRede />);
    expect(await screen.findByRole("alert")).toBeTruthy();
  });

  it("a faixa do alto diz a rede e oferece trocar ou voltar", async () => {
    rede.status.mockResolvedValue({
      is_admin: true,
      ver_como: { conta_id: null, nome: "Rede Municipal de Maceió", perfil: "GESTOR_REDE", rede: maceio },
    });
    render(<FaixaVerComo />);
    expect(await screen.findByText("Rede Municipal de Maceió")).toBeTruthy();
    expect(screen.getByRole("link", { name: "Trocar a rede" }).getAttribute("href")).toBe("/como-gestor");
    expect(screen.getByRole("button", { name: "Voltar à minha tela" })).toBeTruthy();
    expect(screen.queryByText("Sortear outro")).toBeNull();
  });
});

describe("quem responde, abaixo da caixa de texto", () => {
  it("mostra o parceiro que o servidor escolheria para o próximo turno", async () => {
    monta("GESTOR_REDE", meuGestor(false), (u) =>
      u.includes("/contexto/parceiro") ? ok({ parceiro: { id: "parceiro-do-gestor-maceio", nome: "Parceiro do Gestor · Maceió" } }) : undefined,
    );
    render(<LinhaDoParceiro />);
    expect(await screen.findByText("Parceiro do Gestor · Maceió")).toBeTruthy();
    expect(screen.getByText(/Quem responde/)).toBeTruthy();
  });

  it("sem parceiro, nada aparece", async () => {
    monta("DOCENTE", meuDocente(false), (u) => (u.includes("/contexto/parceiro") ? ok({ parceiro: null }) : undefined));
    render(<LinhaDoParceiro />);
    await waitFor(() => expect(rede.fetch.mock.calls.some((c) => String(c[0]).includes("/contexto/parceiro"))).toBe(true));
    expect(screen.queryByText(/Quem responde/)).toBeNull();
  });
});

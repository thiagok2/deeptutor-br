// Fale com a equipe (specs/20270102-1410-fale-com-a-equipe).
import { readFileSync } from "node:fs";
import { join } from "node:path";

import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const t = vi.hoisted(() => ({ fetch: vi.fn(), lista: {} as object | null, papel: {} as Record<string, boolean> }));
vi.mock("@/lib/api", () => ({ apiFetch: t.fetch, apiUrl: (p: string) => p }));
vi.mock("@/features/edutrilha/useListaGuiada", () => ({ useListaGuiada: () => t.lista }));
vi.mock("@/features/edutrilha/papel/usePapel", () => ({ usePapel: () => t.papel }));
vi.mock("next/navigation", () => ({ usePathname: () => "/chat", useRouter: () => ({ replace: vi.fn() }) }));

import { FaleComAEquipe } from "@/features/edutrilha/mensagens/FaleComAEquipe";
import { ListaDeMensagens } from "@/features/edutrilha/mensagens/ListaDeMensagens";

const ok = (corpo: unknown, status = 200) => ({ ok: true, status, json: async () => corpo });
const falha = (status: number, detail: string) => ({ ok: false, status, json: async () => ({ detail }) });
const pedidos = (metodo: string) => t.fetch.mock.calls.filter(([, o]) => o.method === metodo);
let servidor: Record<string, () => unknown>;

beforeEach(() => {
  t.lista = {};
  t.papel = { carregando: false, docente: true, gestor: false };
  servidor = { "GET /aviso": () => ok({ numero: 0 }) };
  t.fetch.mockReset();
  t.fetch.mockImplementation(async (url: string, o: { method: string }) => {
    const caminho = url.replace("/api/edutrilha/mensagens", "");
    return (servidor[`${o.method} ${caminho}`] ?? (() => falha(500, "x")))();
  });
});
afterEach(cleanup);

const resposta = { id: 1, tipo: "ERRO", texto: "O quiz não abre", criada_em: "2027-01-02T17:30:00Z", resposta: "Já corrigimos.", respondida_em: "2027-01-02T18:00:00Z", nao_lida: true };

describe("quem escreve", () => {
  it("escolhe o tipo, escreve e envia com a tela e a versão", async () => {
    servidor["POST "] = () => ok({ id: 1 }, 201);
    render(<FaleComAEquipe />);
    fireEvent.click(screen.getByRole("button", { name: "Fale com a equipe" }));
    const enviar = screen.getByRole("button", { name: "Enviar" }) as HTMLButtonElement;
    expect(enviar.disabled).toBe(true);
    fireEvent.click(screen.getByLabelText("Sugestão"));
    fireEvent.change(screen.getByLabelText("Sua mensagem"), { target: { value: " Mais livros " } });
    fireEvent.click(enviar);
    await screen.findByText("Mensagem enviada. Obrigado!");
    expect(JSON.parse(pedidos("POST")[0][1].body)).toMatchObject({ tipo: "SUGESTAO", texto: "Mais livros", tela: "/chat" });
  });

  it("se falhar, mostra a frase do servidor e guarda o texto, mesmo fechando a janela", async () => {
    servidor["POST "] = () => falha(429, "Você já enviou 10 mensagens hoje. Tente amanhã.");
    render(<FaleComAEquipe />);
    fireEvent.click(screen.getByRole("button", { name: "Fale com a equipe" }));
    fireEvent.click(screen.getByLabelText("Erro"));
    fireEvent.change(screen.getByLabelText("Sua mensagem"), { target: { value: "Não abre" } });
    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));
    expect((await screen.findByRole("alert")).textContent).toContain("10 mensagens hoje");
    fireEvent.keyDown(document, { key: "Escape" });
    expect(screen.queryByRole("dialog")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Fale com a equipe" }));
    expect((screen.getByLabelText("Sua mensagem") as HTMLTextAreaElement).value).toBe("Não abre");
  });

  it("com resposta nova, o número aparece, a janela abre nela e o número some", async () => {
    let n = 1;
    servidor["GET /aviso"] = () => ok({ numero: n });
    servidor["GET /minhas"] = () => ok({ mensagens: [resposta], lido_em: "2027-01-02T19:00:00Z", pode_enviar: true });
    servidor["POST /minhas/lidas"] = () => ((n = 0), ok(null, 204));
    render(<FaleComAEquipe />);
    fireEvent.click(await screen.findByRole("button", { name: "Fale com a equipe: 1 resposta nova" }));
    expect(await screen.findByText("Já corrigimos.")).toBeTruthy();
    expect(screen.getByText("O quiz não abre")).toBeTruthy();
    expect(screen.getByText("Nova")).toBeTruthy();
    await waitFor(() => expect(screen.queryByTestId("mensagens-aviso")).toBeNull());
    expect(JSON.parse(pedidos("POST")[0][1].body)).toEqual({ ate: "2027-01-02T19:00:00Z" });
  });

  it("conta sem perfil não vê o botão; o administrador vai para a lista", async () => {
    t.papel = { carregando: false, docente: false, gestor: false };
    const { container } = render(<FaleComAEquipe />);
    expect(container.textContent).toBe("");
    expect(t.fetch).not.toHaveBeenCalled();
    cleanup();
    t.lista = null;
    servidor["GET /aviso"] = () => ok({ numero: 3 });
    render(<FaleComAEquipe />);
    const link = await screen.findByRole("link", { name: "Mensagens dos usuários: 3 sem resposta" });
    expect(link.getAttribute("href")).toBe("/mensagens");
  });

  it("está na moldura de todas as telas", () => {
    expect(readFileSync(join(process.cwd(), "components/layout/AppShell.tsx"), "utf-8")).toContain("<FaleComAEquipe />");
  });
});

describe("administrador", () => {
  const m = { id: 7, nome: "Maria", perfil: "DOCENTE", rede_nome: "Rede X", escola_nome: "Escola A", tipo: "ERRO", texto: "O quiz não abre", tela: "/chat", versao: "1.1", criada_em: "2027-01-02T17:30:00Z", resposta: null, respondida_em: null, situacao: "NOVA" };
  beforeEach(() => {
    t.lista = null;
    servidor["GET "] = () => ok({ mensagens: [m], ha_mais: false });
  });

  it("lista com data, pessoa, rede e situação; responde e arquiva", async () => {
    servidor["PUT /7/resposta"] = () => ok({ ...m, resposta: "Corrigido", respondida_em: "2027-01-02T18:00:00Z", situacao: "RESPONDIDA" });
    servidor["PUT /7/arquivo"] = () => ok({ ...m, situacao: "ARQUIVADA" });
    render(<ListaDeMensagens />);
    const item = await screen.findByRole("button", { name: /Maria/ });
    for (const parte of ["Nova", "Rede X", "02/01/2027 às 14:30", "O quiz não abre"]) expect(item.textContent).toContain(parte);
    fireEvent.click(item);
    fireEvent.change(screen.getByLabelText("Responder"), { target: { value: "Corrigido" } });
    fireEvent.click(screen.getByRole("button", { name: "Enviar resposta" }));
    expect((await screen.findByRole("status")).textContent).toBe("Resposta enviada.");
    expect(screen.getByRole("button", { name: /Maria/ }).textContent).toContain("Respondida");
    fireEvent.click(screen.getByRole("button", { name: "Arquivar" }));
    expect(await screen.findByRole("button", { name: "Desarquivar" })).toBeTruthy();
  });

  it("filtra por situação e tipo", async () => {
    servidor["GET ?situacao=ARQUIVADA"] = () => ok({ mensagens: [], ha_mais: false });
    render(<ListaDeMensagens />);
    await screen.findByRole("button", { name: /Maria/ });
    fireEvent.change(screen.getByLabelText("Situação"), { target: { value: "ARQUIVADA" } });
    expect(await screen.findByText("Nenhuma mensagem aqui.")).toBeTruthy();
  });
});

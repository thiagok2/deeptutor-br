/** Modo do gestor no servidor e ferramentas da conta (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor,
 * tarefa 7). Sem rede: `apiFetch` falso. */
import { act, cleanup, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { readFileSync } from "node:fs";
import path from "node:path";

import { companheiroDoFork, SEM_ESCRITA_IA } from "@/features/edutrilha/ferramentas/companheiro";
import type { NoteCompanionProps } from "@/features/notes/components/note-companion-props";
import { buscarFerramentas, useFerramentas } from "@/features/edutrilha/ferramentas/ferramentas";
import {
  __reiniciarMeuParceiro,
  definirModoDoGestor,
  modoNoServidor,
  useMeuParceiro,
} from "@/features/edutrilha/gestor/meuParceiro";

const rede = vi.hoisted(() => ({ fetch: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));

const ok = (corpo: unknown) => ({ ok: true, status: 200, json: async () => corpo });
const enviados = () =>
  rede.fetch.mock.calls
    .filter(([url, init]) => String(url).endsWith("/api/edutrilha/modo") && init?.method === "POST")
    .map(([, init]) => JSON.parse(String(init.body)).modo);

let ferramentas = { leitura: true, escrita_ia: true };

function servidor(perfil: string, conta = "c1") {
  rede.fetch.mockImplementation(async (url: string, init?: { method?: string; body?: string }) => {
    const u = String(url);
    if (u.includes("/meu-parceiro")) return ok({ perfil, parceiro: null, padrao: false, da_aula: true, conta });
    if (u.endsWith("/api/edutrilha/modo") && init?.method === "POST") {
      const { modo } = JSON.parse(String(init.body));
      ferramentas = modo === "professor" ? { leitura: false, escrita_ia: false } : { leitura: true, escrita_ia: true };
      return ok({ modo });
    }
    if (u.endsWith("/api/edutrilha/ferramentas")) return ok(ferramentas);
    return ok({});
  });
}

function Carrega() {
  const dados = useMeuParceiro();
  return <span data-testid="carregou">{dados === undefined ? "não" : "sim"}</span>;
}

function Mostra() {
  const f = useFerramentas();
  return <span data-testid="f">{f === null ? "…" : `${f.leitura}/${f.escrita_ia}`}</span>;
}

beforeEach(() => {
  rede.fetch.mockReset();
  window.localStorage.clear();
  __reiniciarMeuParceiro();
  ferramentas = { leitura: true, escrita_ia: true };
});
afterEach(cleanup);

describe("modo do gestor no servidor", () => {
  it("gestor: envia uma vez ao abrir e a cada troca, na ordem", async () => {
    servidor("GESTOR_REDE");
    render(<Carrega />);
    await waitFor(() => expect(screen.getByTestId("carregou")).toHaveTextContent("sim"));
    await modoNoServidor();
    expect(enviados()).toEqual(["gestor"]);
    definirModoDoGestor("professor");
    definirModoDoGestor("gestor");
    await modoNoServidor();
    expect(enviados()).toEqual(["gestor", "professor", "gestor"]);
  });

  it("ao abrir, envia o modo que já estava guardado no navegador", async () => {
    window.localStorage.setItem("edutrilha:modo-do-gestor:c1", "professor");
    servidor("GESTOR_ESCOLAR");
    render(<Carrega />);
    await waitFor(() => expect(screen.getByTestId("carregou")).toHaveTextContent("sim"));
    await modoNoServidor();
    expect(enviados()).toEqual(["professor"]);
  });

  it("docente não envia (o servidor recusaria)", async () => {
    servidor("DOCENTE");
    render(<Carrega />);
    await waitFor(() => expect(screen.getByTestId("carregou")).toHaveTextContent("sim"));
    definirModoDoGestor("professor");
    await modoNoServidor();
    expect(enviados()).toEqual([]);
  });

  it("falha no envio não quebra a tela", async () => {
    servidor("GESTOR_REDE");
    render(<Carrega />);
    await waitFor(() => expect(screen.getByTestId("carregou")).toHaveTextContent("sim"));
    rede.fetch.mockRejectedValue(new Error("fora do ar"));
    definirModoDoGestor("professor");
    await expect(modoNoServidor()).resolves.toBeUndefined();
  });
});

describe("ferramentas da conta", () => {
  it("pergunta de novo quando o gestor troca de modo, depois do envio", async () => {
    servidor("GESTOR_REDE");
    render(
      <>
        <Carrega />
        <Mostra />
      </>,
    );
    await waitFor(() => expect(screen.getByTestId("f")).toHaveTextContent("true/true"));
    act(() => definirModoDoGestor("professor"));
    await waitFor(() => expect(screen.getByTestId("f")).toHaveTextContent("false/false"));
  });

  it("sem resposta do servidor, nenhuma ferramenta", async () => {
    rede.fetch.mockResolvedValue({ ok: false, status: 500, json: async () => ({}) });
    expect(await buscarFerramentas()).toEqual({ leitura: false, escrita_ia: false });
    rede.fetch.mockRejectedValue(new Error("fora do ar"));
    expect(await buscarFerramentas()).toEqual({ leitura: false, escrita_ia: false });
  });
});

describe("companheiro do Caderno (tarefa 12, D3)", () => {
  const Falso = (p: { pageId: string }) => <div>companheiro de {p.pageId}</div>;
  const props = (onClose = vi.fn()) => ({ pageId: "p1", onClose }) as unknown as NoteCompanionProps;

  it("com a Escrita com IA, o companheiro de sempre", async () => {
    rede.fetch.mockResolvedValue(ok({ leitura: true, escrita_ia: true }));
    const C = companheiroDoFork(Falso as never);
    render(<C {...props()} />);
    expect(await screen.findByText("companheiro de p1")).toBeTruthy();
  });

  it("sem a Escrita com IA, o aviso no lugar, e ele fecha", async () => {
    rede.fetch.mockResolvedValue(ok({ leitura: false, escrita_ia: false }));
    const fechar = vi.fn();
    const C = companheiroDoFork(Falso as never);
    render(<C {...props(fechar)} />);
    expect(await screen.findByText(SEM_ESCRITA_IA)).toBeTruthy();
    expect(screen.queryByText("companheiro de p1")).toBeNull();
    screen.getByLabelText("Fechar").click();
    expect(fechar).toHaveBeenCalled();
  });

  it("servidor fora: o aviso (na dúvida, não oferece)", async () => {
    rede.fetch.mockRejectedValue(new Error("fora"));
    const C = companheiroDoFork(Falso as never);
    render(<C {...props()} />);
    expect(await screen.findByText(SEM_ESCRITA_IA)).toBeTruthy();
  });

  it("o texto é o mesmo da recusa do servidor", () => {
    const turno = readFileSync(path.resolve(__dirname, "../../deeptutor/edutrilha/ferramentas/turno.py"), "utf8");
    expect(turno).toContain(SEM_ESCRITA_IA);
  });

  it("a página do Caderno passa o companheiro pelo fork (guarda de sync)", () => {
    const pagina = readFileSync(path.resolve(__dirname, "../app/(workspace)/co-writer/[docId]/page.tsx"), "utf8");
    expect(pagina).toContain("companion={companheiroDoFork(Companion)}");
  });

  it("chamado a cada render, devolve o mesmo componente (não remonta)", () => {
    const Falso2 = () => null;
    expect(companheiroDoFork(Falso2 as never)).toBe(companheiroDoFork(Falso2 as never));
  });
});

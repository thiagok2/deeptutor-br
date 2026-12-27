/** Spec 20261227-1700-especialistas-por-ano, D3: turma sem estação escolhe só o componente. */
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ContextoDaConversa } from "@/features/edutrilha/contexto/ContextoDaConversa";
import { boasVindasDoComponente } from "@/features/edutrilha/contexto/modelo";
import { __reiniciarSelecao, alternarComponente, alternarTurma, contextoParaEnvio, lerSelecao } from "@/features/edutrilha/contexto/selecao";

const rede = vi.hoisted(() => ({ fetch: vi.fn(), status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: rede.fetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: rede.status }));

const leve = { id: "t4", nome: "4º A", etapa: "EF", ano: "4º ano", tipo: "leve" as const, escola_id: "e1", vinculo: "ESP", faixas: [] };
const conteudo = { ...leve, id: "t1", nome: "1º A", ano: "1º ano", tipo: "conteudo" as const };
const ficha = {
  conta: { id: "u", nome: "Maria", perfil: "DOCENTE" }, integracao: true,
  ficha: { nome: "Maria", cargo: "", especialidade: "", demonstracao: false, atual: true, escolas: [], turmas: [leve, conteudo] },
};

beforeEach(() => {
  rede.fetch.mockReset();
  rede.status.mockReset();
  rede.status.mockResolvedValue({ perfil: "DOCENTE", is_admin: false });
  rede.fetch.mockResolvedValue({ ok: true, status: 200, json: async () => ficha });
  __reiniciarSelecao();
});
afterEach(cleanup);

describe("turma sem estação", () => {
  it("mostra Matemática e Língua Portuguesa e, escolhido um, o botão Iniciar conversa", async () => {
    const iniciar = vi.fn();
    render(<ContextoDaConversa aoIniciar={iniciar} />);
    fireEvent.click(await screen.findByText("4º A"));
    expect(screen.queryByText("Iniciar conversa")).toBeNull();
    fireEvent.click(await screen.findByRole("button", { name: "Matemática" }));
    expect(await screen.findByRole("button", { name: "Matemática: trocar o componente" })).toBeTruthy();
    fireEvent.click(screen.getByText("Iniciar conversa"));
    expect(iniciar).toHaveBeenCalledWith(expect.stringContaining("Matemática da turma 4º A"));
    expect(iniciar.mock.calls[0][0]).toContain("cada nível");
  });

  it("o envio leva turma e componente, sem faixa; escolher de novo desmarca", () => {
    alternarTurma("t4");
    alternarComponente("LP");
    expect(contextoParaEnvio()).toEqual({ turma_id: "t4", componente: "LP" });
    alternarComponente("LP");
    expect(lerSelecao().componente).toBeUndefined();
    expect(contextoParaEnvio()).toEqual({ turma_id: "t4" });
  });

  it("ano de conteúdo: boas-vindas sem níveis e sem folhas", () => {
    const texto = boasVindasDoComponente(conteudo, "LP");
    expect(texto).toContain("turma toda");
    expect(texto).not.toContain("Folha do aluno");
  });
});

import { UsoPorAno } from "@/features/edutrilha/painel/UsoPorAno";

describe("UsoPorAno (R6)", () => {
  it("mostra uma linha por ano, com o tipo, sem nome de professor", () => {
    render(
      <UsoPorAno
        carregando={false}
        uso={{ dias: 30, professores: 3, anos: [
          { ano: "5º ano", tipo: "prova", professores: 2, conversa: 4, conteudo: 0, folha: 3, quiz: 1, pratica: 2 },
          { ano: "4º ano", tipo: "leve", professores: 1, conversa: 1, conteudo: 2, folha: 1, quiz: 0, pratica: 0 },
        ] }}
      />,
    );
    expect(screen.getByText("3 professores usaram nos últimos 30 dias.")).toBeTruthy();
    expect(screen.getByRole("rowheader", { name: /5º ano/ }).textContent).toContain("ano de prova");
    expect(screen.getByRole("rowheader", { name: /4º ano/ }).textContent).toContain("ano leve");
  });

  it("sem dados não quebra", () => {
    render(<UsoPorAno carregando={false} uso={null} />);
    expect(screen.getByText("Sem dados agora.")).toBeTruthy();
  });
});

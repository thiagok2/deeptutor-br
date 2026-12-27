// specs/20261223-0859-acesso-por-perfil: a home de acordo com o perfil.
import { fireEvent, render, screen } from "@testing-library/react";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";

import { HomeDoGestor, TrocaDeModo } from "@/features/edutrilha/gestor/HomeDoGestor";
import {
  definirContaDoModo,
  definirModoDoGestor,
  modoParaEnvio,
  type MeuParceiro,
} from "@/features/edutrilha/gestor/meuParceiro";

const MACEIO: MeuParceiro = {
  perfil: "GESTOR_ESCOLAR",
  parceiro: {
    id: "parceiro-do-gestor-maceio",
    nome: "Parceiro do Gestor · Maceió",
    rede: "rede municipal de Maceió",
    observatorio_url: "https://edutrilha.com.br/observatorio/municipio/2704302",
  },
  padrao: false,
  da_aula: false,
};

afterEach(() => definirModoDoGestor("gestor"));

describe("home do gestor", () => {
  it("mostra o parceiro da rede e o link da rede no Observatório", () => {
    render(<HomeDoGestor dados={MACEIO} />);
    expect(screen.getByRole("heading", { name: "Parceiro do Gestor · Maceió" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Ver a rede no Observatório/ })).toHaveAttribute(
      "href",
      "https://edutrilha.com.br/observatorio/municipio/2704302",
    );
    expect(screen.queryByText(/ainda não tem um parceiro próprio/)).not.toBeInTheDocument();
  });

  it("avisa quando quem atende é o parceiro de Alagoas, por a rede não ter um próprio", () => {
    const alagoas: MeuParceiro = {
      ...MACEIO,
      padrao: true,
      parceiro: { ...MACEIO.parceiro!, id: "parceiro-do-gestor-alagoas", nome: "Parceiro do Gestor · Alagoas" },
    };
    render(<HomeDoGestor dados={alagoas} />);
    expect(screen.getByText(/ainda não tem um parceiro próprio/)).toBeInTheDocument();
  });

  it("sem parceiro, diz que não está disponível e aponta o Observatório", () => {
    render(<HomeDoGestor dados={{ ...MACEIO, parceiro: null }} />);
    expect(screen.getByRole("heading", { name: /não está disponível/ })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Observatório/ })).toHaveAttribute("href", "https://edutrilha.com.br/observatorio");
  });

  it("docente, administrador e espera não veem nada", () => {
    for (const dados of [{ ...MACEIO, perfil: "DOCENTE", parceiro: null }, { ...MACEIO, perfil: null }, null, undefined]) {
      const { container, unmount } = render(<HomeDoGestor dados={dados} />);
      expect(container).toBeEmptyDOMElement();
      unmount();
    }
  });
});

describe("modo do gestor que dá aula", () => {
  it("a troca grava o pedido do modo professor, que vai no turno", () => {
    definirContaDoModo("g1"); // o modo é guardado por conta (spec 20261226-1810, R10)
    expect(modoParaEnvio()).toBeUndefined();
    const { rerender } = render(<TrocaDeModo modo="gestor" />);
    fireEvent.click(screen.getByRole("radio", { name: "Como professor" }));
    expect(modoParaEnvio()).toBe("professor");
    rerender(<TrocaDeModo modo="professor" />);
    expect(screen.getByRole("radio", { name: "Como professor" })).toHaveAttribute("aria-checked", "true");
    fireEvent.click(screen.getByRole("radio", { name: "Como gestor" }));
    expect(modoParaEnvio()).toBeUndefined();
  });

  it("a tela do chat usa a home do gestor, a troca e o modo no turno", () => {
    const chat = readFileSync(join(process.cwd(), "features/chat/components/ChatWorkspace.tsx"), "utf8");
    for (const marca of ["<HomeDoGestor", "<TrocaDeModo", "edutrilha_modo: modoEdu", "CONVITE_DO_GESTOR"]) {
      expect(chat, marca).toContain(marca);
    }
  });
});

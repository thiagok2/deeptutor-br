/**
 * Home guiada do professor (spec 20261209-1500-home-guiada). Se um sync com o
 * upstream apagar uma das ligações do fork, um destes falha.
 */
import { readFileSync } from "node:fs";
import path from "node:path";
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { PageCustomizationProvider, usePageCustomization } from "@/context/PageCustomizationContext";
import { FaixaPrevia, PreviaProfessor, RecursosOuAnexar } from "@/features/edutrilha/GuiadaComposer";
import {
  listaDoAcesso,
  MODOS_CONHECIDOS,
  POR_PERFIL,
  telaDoProfessor,
} from "@/features/edutrilha/home-guiada";
import { ESTACOES_EXEMPLO, NIVEIS, pedidoDaEstacao } from "@/features/edutrilha/contexto-professor";
import { IDEIAS, proximaIdeia } from "@/features/edutrilha/ideias";
import { PREVIA_KEY } from "@/features/edutrilha/useListaGuiada";
import { DEFAULT_PAGE_CUSTOMIZATION } from "@/lib/page-customization";

const api = vi.hoisted(() => ({ apiFetch: vi.fn() }));
const auth = vi.hoisted(() => ({ status: vi.fn() }));
vi.mock("@/lib/api", () => ({ apiFetch: api.apiFetch, apiUrl: (p: string) => p }));
vi.mock("@/lib/auth", () => ({ fetchAuthStatus: auth.status }));
vi.mock("react-i18next", () => ({ useTranslation: () => ({ t: (key: string) => key }) }));

const docente = { enabled: true, authenticated: true, is_admin: false, perfil: "DOCENTE" };
const admin = { enabled: true, authenticated: true, is_admin: true, perfil: "ADMINISTRADOR" };

beforeEach(() => {
  window.localStorage.clear();
  api.apiFetch.mockReset();
  api.apiFetch.mockResolvedValue({ ok: true, json: async () => DEFAULT_PAGE_CUSTOMIZATION });
  auth.status.mockReset();
});

describe("lista de liberação", () => {
  it("o administrador vê tudo, e só vê a tela do professor com a prévia ligada", () => {
    expect(listaDoAcesso({ isAdmin: true })).toBeNull();
    expect(listaDoAcesso({ isAdmin: true, previa: true })).toBe(POR_PERFIL.DOCENTE);
  });

  it("docente e gestores partem iguais (menos o contexto da conversa, só do docente), e perfil desconhecido cai no docente", () => {
    expect(POR_PERFIL.GESTOR_ESCOLAR).toEqual({ ...POR_PERFIL.DOCENTE, contexto: false });
    expect(POR_PERFIL.GESTOR_REDE).toEqual({ ...POR_PERFIL.DOCENTE, contexto: false });
    expect(listaDoAcesso({ isAdmin: false, perfil: "GESTOR_REDE" })).toBe(POR_PERFIL.GESTOR_REDE);
    expect(listaDoAcesso({ isAdmin: false, perfil: "OUTRO" })).toBe(POR_PERFIL.DOCENTE);
    expect(listaDoAcesso({ isAdmin: false, perfil: null })).toBe(POR_PERFIL.DOCENTE);
  });

  it("o professor ignora o que salvou e só vê o que a lista libera", () => {
    const salvo = {
      ...DEFAULT_PAGE_CUSTOMIZATION,
      chat: { ...DEFAULT_PAGE_CUSTOMIZATION.chat, hidden_modes: [], controls: { ...DEFAULT_PAGE_CUSTOMIZATION.chat.controls, voice: true } },
    };
    const tela = telaDoProfessor(salvo, POR_PERFIL.DOCENTE);
    expect(Object.values(tela.chat.controls).every((v) => v === false)).toBe(true);
    const visiveis = MODOS_CONHECIDOS.filter((m) => !tela.chat.hidden_modes.includes(m));
    expect(visiveis).toEqual(["chat", "deep_question", "mastery_path"]);
    for (const guardado of ["solve", "research"] as const) expect(tela.chat.starters[guardado]).toEqual([]);
    for (const fica of ["explain", "plan", "practice"] as const) {
      expect(tela.chat.starters[fica]).toHaveLength(4);
    }
  });

  it("para o administrador a personalização não muda", () => {
    expect(telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, null)).toBe(DEFAULT_PAGE_CUSTOMIZATION);
  });

  it("liberar um recurso é mexer numa linha da lista", () => {
    const lista = { ...POR_PERFIL.DOCENTE, modos: [...POR_PERFIL.DOCENTE.modos, "deep_solve"] };
    const tela = telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, lista);
    expect(tela.chat.hidden_modes).not.toContain("deep_solve");
  });
});

describe("estações e pedidos", () => {
  it("cada atalho parte de uma estação, com as habilidades em texto oficial", () => {
    expect(ESTACOES_EXEMPLO.length).toBeGreaterThanOrEqual(4);
    const [fracoes] = ESTACOES_EXEMPLO;
    expect(fracoes.habilidades.map((h) => h.codigo)).toContain("5N2.5");
    const plano = pedidoDaEstacao("plan", fracoes);
    expect(plano.label).toContain("Frações");
    expect(plano.prompt).toContain("5N2.5");
    expect(plano.prompt).toContain("fração como resultado de uma divisão");
    expect(pedidoDaEstacao("practice", fracoes).prompt).toContain("gabarito comentado");
    expect(pedidoDaEstacao("explain", fracoes).prompt).toContain("5º ano");
  });

  it("cada pedido cita o nível do aluno e orienta de acordo com ele", () => {
    const [fracoes] = ESTACOES_EXEMPLO;
    expect(NIVEIS).toEqual(["insuficiente", "básico", "proficiente", "avançado"]);
    const textos = NIVEIS.map((nivel) => pedidoDaEstacao("practice", fracoes, nivel));
    NIVEIS.forEach((nivel, i) => expect(textos[i].label).toContain(`nível ${nivel}`));
    expect(new Set(textos.map((t) => t.prompt)).size).toBe(4); // cada nível pede coisa diferente
    expect(textos[0].prompt).toContain("pré-requisitos");
    expect(textos[3].prompt).toContain("desafiadores");
  });

  it("na tela, a mesma estação aparece com níveis diferentes em cada atalho", () => {
    const tela = telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, POR_PERFIL.DOCENTE);
    const nivelDe = (grupo: "explain" | "plan" | "practice") => tela.chat.starters[grupo]?.[0].label.split("nível ")[1];
    expect(new Set([nivelDe("explain"), nivelDe("plan"), nivelDe("practice")]).size).toBe(3);
  });

  it("o menu Modo fica escondido para o professor", () => {
    expect(telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, POR_PERFIL.DOCENTE).chat.controls.mode).toBe(false);
    expect(telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, null).chat.controls.mode).toBeUndefined();
  });

  it("os pedidos não dizem 'sua turma': hoje são exemplos, não as estações da pessoa", () => {
    for (const estacao of ESTACOES_EXEMPLO) {
      for (const grupo of ["explain", "plan", "practice"] as const) {
        expect(pedidoDaEstacao(grupo, estacao).prompt.toLowerCase()).not.toMatch(/sua turma|suas turmas/);
      }
    }
  });

  it("estações novas (as do EduTrilha) viram pedidos sem mexer na tela", () => {
    const delas = [{ id: "x", titulo: "Leitura", ano: "3º ano", habilidades: [{ codigo: "L1", texto: "Ler." }] }];
    const tela = telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, POR_PERFIL.DOCENTE, delas);
    expect(tela.chat.starters.plan?.[0].label).toContain("Leitura");
    // sem estações, os exemplos mantêm os atalhos
    const vazia = telaDoProfessor(DEFAULT_PAGE_CUSTOMIZATION, POR_PERFIL.DOCENTE, []);
    expect(vazia.chat.starters.plan).toHaveLength(4);
  });
});

describe("ideias fixas", () => {
  it("são 30 frases em português, sem repetir a anterior e sem usar a rede", () => {
    expect(IDEIAS).toHaveLength(30);
    expect(new Set(IDEIAS).size).toBe(30);
    expect(IDEIAS.every((f) => f.trim().length > 10)).toBe(true);
    let anterior: string | undefined;
    for (let i = 0; i < 200; i++) {
      const proxima = proximaIdeia(anterior);
      expect(proxima).not.toBe(anterior);
      anterior = proxima;
    }
    expect(api.apiFetch).not.toHaveBeenCalled();
  });
});

function Leitor() {
  const { value } = usePageCustomization();
  return (
    <div>
      <span data-testid="voz">{String(value.chat.controls.voice)}</span>
      <span data-testid="modos">{value.chat.hidden_modes.length}</span>
    </div>
  );
}

describe("a tela segue quem é a pessoa", () => {
  it("professor recebe a tela guiada; administrador, a de sempre; prévia liga e desliga", async () => {
    auth.status.mockResolvedValue(docente);
    const prof = render(<PageCustomizationProvider><Leitor /></PageCustomizationProvider>);
    await waitFor(() => expect(prof.getByTestId("voz")).toHaveTextContent("false"));
    expect(Number(prof.getByTestId("modos").textContent)).toBe(MODOS_CONHECIDOS.length - 3);
    prof.unmount();

    auth.status.mockResolvedValue(admin);
    api.apiFetch.mockResolvedValue({
      ok: true,
      json: async () => ({ ...DEFAULT_PAGE_CUSTOMIZATION, chat: { ...DEFAULT_PAGE_CUSTOMIZATION.chat, controls: { ...DEFAULT_PAGE_CUSTOMIZATION.chat.controls, voice: true } } }),
    });
    const adm = render(<PageCustomizationProvider><Leitor /></PageCustomizationProvider>);
    await waitFor(() => expect(adm.getByTestId("voz")).toHaveTextContent("true"));
    expect(adm.getByTestId("modos")).toHaveTextContent("0");
    adm.unmount();

    window.localStorage.setItem(PREVIA_KEY, "1");
    const previa = render(<PageCustomizationProvider><Leitor /></PageCustomizationProvider>);
    await waitFor(() => expect(previa.getByTestId("voz")).toHaveTextContent("false"));
  });
});

describe("o + da caixa de mensagem", () => {
  it("o professor só vê Anexar arquivo; o administrador, o menu completo", async () => {
    auth.status.mockResolvedValue(docente);
    const anexar = vi.fn();
    const prof = render(<RecursosOuAnexar anexar={anexar}><span>menu completo</span></RecursosOuAnexar>);
    fireEvent.click(await prof.findByRole("button", { name: "Anexar arquivo" }));
    expect(anexar).toHaveBeenCalledTimes(1);
    expect(prof.queryByText("menu completo")).toBeNull();
    prof.unmount();

    auth.status.mockResolvedValue(admin);
    const adm = render(<RecursosOuAnexar anexar={anexar}><span>menu completo</span></RecursosOuAnexar>);
    await waitFor(() => expect(adm.getByText("menu completo")).toBeInTheDocument());
    expect(adm.queryByRole("button", { name: "Anexar arquivo" })).toBeNull();
  });
});

describe("prévia do administrador", () => {
  it("só o administrador vê o item; clicar liga, a faixa aparece e dá para voltar", async () => {
    auth.status.mockResolvedValue(docente);
    const prof = render(<><PreviaProfessor /><FaixaPrevia /></>);
    await act(async () => {});
    expect(prof.queryByText("Ver como professor")).toBeNull();
    prof.unmount();

    auth.status.mockResolvedValue(admin);
    const adm = render(<><PreviaProfessor /><FaixaPrevia /></>);
    fireEvent.click(await adm.findByText("Ver como professor"));
    expect(window.localStorage.getItem(PREVIA_KEY)).toBe("1");
    expect(await adm.findByRole("status")).toHaveTextContent("Você está vendo como professor");
    fireEvent.click(adm.getByRole("button", { name: "Voltar" }));
    await waitFor(() => expect(adm.queryByRole("status")).toBeNull());
    expect(window.localStorage.getItem(PREVIA_KEY)).toBeNull();
  });
});

describe("ligações com o upstream", () => {
  const ler = (arquivo: string) => readFileSync(path.resolve(__dirname, "..", arquivo), "utf8");
  it.each([
    ["context/PageCustomizationContext.tsx", "telaDoProfessor"],
    ["components/customization/PageCustomizeButton.tsx", "useListaGuiada"],
    ["components/chat/home/ChatComposer.tsx", "RecursosOuAnexar"],
    ["components/chat/home/ChatComposer.tsx", "seletorDeModelo"],
    ["components/chat/home/StarterSuggestions.tsx", "proximaIdeia"],
    ["components/chat/home/ComposerTray.tsx", "controls?.mode"],
    ["components/auth/ProfileLink.tsx", "PreviaProfessor"],
    ["components/layout/AppShell.tsx", "FaixaPrevia"],
  ])("%s continua chamando %s", (arquivo, marca) => {
    expect(ler(arquivo)).toContain(marca);
  });
});

describe("ideias na tela do professor", () => {
  it("mostram uma frase fixa, trocam ao pedir outra e nunca chamam o servidor", async () => {
    auth.status.mockResolvedValue(docente);
    const { default: StarterSuggestions } = await import("@/components/chat/home/StarterSuggestions");
    const onPick = vi.fn();
    render(<StarterSuggestions onPick={onPick} />);
    const botao = await screen.findByRole("button", { name: /Suggest something else/i });
    const frase = () => IDEIAS.find((f) => screen.queryAllByText(f).length > 0);
    const primeira = frase();
    expect(primeira).toBeTruthy();
    fireEvent.click(botao);
    await waitFor(() => expect(frase()).not.toBe(primeira));
    const apiChamadas = api.apiFetch.mock.calls.filter(([url]) => String(url).includes("/api/dashboard/suggestions"));
    expect(apiChamadas).toHaveLength(0);
  });
});

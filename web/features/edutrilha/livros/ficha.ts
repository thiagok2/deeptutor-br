/**
 * Fork (EduTrilha): ficha do livro — autor, revisor, tipo, componente e ano (specs/20261228-1540-vitrine-dos-livros).
 * Mora em `book.metadata.edutrilha_ficha` (D1). Os livros de questões montados por script sem ficha têm tipo,
 * componente e ano deduzidos da marca `edutrilha_livro_montado` (D3); a ficha preenchida sempre vence.
 */

import { apiFetch, apiUrl } from "@/lib/api";

export type TipoDoLivro = "serie" | "questoes" | "livreto" | "gestor";
export type ComponenteDoLivro = "LP" | "MT";

export interface FichaDoLivro {
  autor?: string;
  revisor?: string;
  tipo?: TipoDoLivro;
  componente?: ComponenteDoLivro;
  ano?: string;
  /** "1ª". */
  edicao?: string;
  /** AAAA-MM-DD. */
  lancamento?: string;
  /** Separadas por vírgula. */
  palavras_chave?: string;
}

export const ROTULO_DO_TIPO: Record<TipoDoLivro, string> = {
  serie: "Série",
  questoes: "Questões e resoluções",
  livreto: "Livreto",
  gestor: "Gestor",
};

const TIPOS = new Set<string>(["serie", "questoes", "livreto", "gestor"]);
const COMPONENTES = new Set<string>(["LP", "MT"]);
const MARCA_MONTADO = /^questoes-(lp|mt)-(\d+)ano$/;

function texto(valor: unknown): string | undefined {
  return typeof valor === "string" && valor.trim() ? valor.trim() : undefined;
}

/** A ficha gravada, limpa: só campos conhecidos e válidos. */
export function fichaGravada(metadata: Record<string, unknown> | null | undefined): FichaDoLivro {
  const bruto = metadata?.edutrilha_ficha;
  if (!bruto || typeof bruto !== "object") return {};
  const f = bruto as Record<string, unknown>;
  const ficha: FichaDoLivro = {};
  const autor = texto(f.autor);
  const revisor = texto(f.revisor);
  const ano = texto(f.ano);
  if (autor) ficha.autor = autor;
  if (revisor) ficha.revisor = revisor;
  if (typeof f.tipo === "string" && TIPOS.has(f.tipo)) ficha.tipo = f.tipo as TipoDoLivro;
  if (typeof f.componente === "string" && COMPONENTES.has(f.componente)) ficha.componente = f.componente as ComponenteDoLivro;
  if (ano) ficha.ano = ano;
  const edicao = texto(f.edicao);
  const lancamento = texto(f.lancamento);
  const palavras = texto(f.palavras_chave);
  if (edicao) ficha.edicao = edicao;
  if (lancamento) ficha.lancamento = lancamento;
  if (palavras) ficha.palavras_chave = palavras;
  return ficha;
}

/** A ficha que a tela mostra: a gravada, completada pela marca dos livros montados (D3). */
export function fichaDoLivro(metadata: Record<string, unknown> | null | undefined): FichaDoLivro {
  const ficha = fichaGravada(metadata);
  const marca = metadata?.edutrilha_livro_montado;
  const achado = typeof marca === "string" ? MARCA_MONTADO.exec(marca) : null;
  if (!achado) return ficha;
  return {
    tipo: "questoes",
    componente: achado[1].toUpperCase() as ComponenteDoLivro,
    ano: `${achado[2]}º`,
    ...ficha,
  };
}

/** "MT · 9º" (ou só um dos dois; vazio sem nenhum). */
export function etiquetaDaFicha(ficha: FichaDoLivro): string {
  return [ficha.componente, ficha.ano].filter(Boolean).join(" · ");
}

/** "Autor: … · Revisão: …" (só o que existir; vazio sem nenhum). */
export function linhaDaFicha(ficha: FichaDoLivro): string {
  return [ficha.autor && `Autor: ${ficha.autor}`, ficha.revisor && `Revisão: ${ficha.revisor}`].filter(Boolean).join(" · ");
}

const NOME_DO_COMPONENTE: Record<ComponenteDoLivro, string> = { LP: "Língua Portuguesa", MT: "Matemática" };

/** "2027-01-02" → "02/01/2027", sem passar por Date (que mudaria o dia pelo fuso). */
export function dataDoLancamento(ficha: FichaDoLivro): string {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(ficha.lancamento ?? "");
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "";
}

export function palavrasChave(ficha: FichaDoLivro): string[] {
  return (ficha.palavras_chave ?? "").split(",").map((p) => p.trim()).filter(Boolean);
}

/** Os dados do livro para o modal: rótulo e valor, só os que existem. */
export function linhasDeInfo(ficha: FichaDoLivro): [string, string][] {
  const linhas: [string, string | undefined][] = [
    ["Autor", ficha.autor],
    ["Revisão", ficha.revisor],
    ["Edição", ficha.edicao],
    ["Lançamento", dataDoLancamento(ficha)],
    ["Tipo", ficha.tipo && ROTULO_DO_TIPO[ficha.tipo]],
    ["Componente", ficha.componente && NOME_DO_COMPONENTE[ficha.componente]],
    ["Ano", ficha.ano],
  ];
  return linhas.filter((l): l is [string, string] => Boolean(l[1]));
}

/** O resumo da dica: autoria, edição, lançamento e palavras-chave em uma linha só. */
export function resumoDaFicha(ficha: FichaDoLivro): string {
  const lancamento = dataDoLancamento(ficha);
  return [
    linhaDaFicha(ficha),
    ficha.edicao && `${ficha.edicao} edição`,
    lancamento && `Lançamento: ${lancamento}`,
    palavrasChave(ficha).length > 0 && `Palavras-chave: ${palavrasChave(ficha).join(", ")}`,
  ]
    .filter(Boolean)
    .join(" · ");
}

export interface NumerosDeLivros {
  disponiveis: number;
  emLeitura: number;
  concluidos: number;
}

/** Disponíveis, em leitura (progresso entre 0 e 100) e concluídos (100). */
export function contarLivros(livros: { reading?: { percent?: number } }[]): NumerosDeLivros {
  let emLeitura = 0;
  let concluidos = 0;
  for (const livro of livros) {
    const pct = livro.reading?.percent ?? 0;
    if (pct >= 100) concluidos += 1;
    else if (pct > 0) emLeitura += 1;
  }
  return { disponiveis: livros.length, emLeitura, concluidos };
}

/** Avisa a tela aberta que a ficha mudou. */
export const EVENTO_FICHA = "edutrilha:ficha";

/** Grava a ficha (só admin; a rota recusa os outros). Devolve a ficha como ficou gravada. */
export async function salvarFicha(bookId: string, ficha: FichaDoLivro): Promise<FichaDoLivro> {
  const corpo = {
    autor: ficha.autor ?? "",
    revisor: ficha.revisor ?? "",
    tipo: ficha.tipo ?? "",
    componente: ficha.componente ?? "",
    ano: ficha.ano ?? "",
    edicao: ficha.edicao ?? "",
    lancamento: ficha.lancamento ?? "",
    palavras_chave: ficha.palavras_chave ?? "",
  };
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/ficha`), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
    skipAuthRedirect: true,
  });
  if (!r.ok) {
    let detalhe = "";
    try {
      const j = (await r.json()) as { detail?: unknown };
      detalhe = typeof j.detail === "string" ? j.detail : "";
    } catch {
      /* sem corpo */
    }
    throw new Error(detalhe || "Não consegui salvar a ficha agora.");
  }
  const j = (await r.json()) as { ficha?: Record<string, unknown> };
  const gravada = fichaGravada({ edutrilha_ficha: j.ficha ?? {} });
  window.dispatchEvent(new CustomEvent(EVENTO_FICHA, { detail: { bookId, ficha: gravada } }));
  return gravada;
}


/** Avisa a barra lateral que o título do livro mudou. */
export const EVENTO_TITULO = "edutrilha:titulo";

/** Muda o título do livro (só admin). Devolve o título gravado, já limpo. */
export async function salvarTitulo(bookId: string, titulo: string): Promise<string> {
  const r = await apiFetch(apiUrl(`/api/edutrilha/livros/${encodeURIComponent(bookId)}/titulo`), {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ titulo }),
    skipAuthRedirect: true,
  });
  if (!r.ok) {
    let detalhe = "";
    try {
      const j = (await r.json()) as { detail?: unknown };
      detalhe = typeof j.detail === "string" ? j.detail : "";
    } catch {
      /* sem corpo */
    }
    throw new Error(detalhe || "Não consegui mudar o título agora.");
  }
  const { titulo: gravado } = (await r.json()) as { titulo: string };
  window.dispatchEvent(new CustomEvent(EVENTO_TITULO, { detail: { bookId, titulo: gravado } }));
  return gravado;
}

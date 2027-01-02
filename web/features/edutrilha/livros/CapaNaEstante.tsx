/**
 * Capa do livro na biblioteca (pedido de 28/12): a estante mostra livros, não cartões. A cor e a ilustração saem do
 * título, que segue o catálogo (livros/catalogo.md): componente (Matemática, Língua Portuguesa), tipo (série,
 * questões e resoluções, gestor) e ano. Sem imagem gerada: só CSS e ícones, para não pesar nem custar nada.
 */
import {
  BookOpenText,
  Calculator,
  Landmark,
  ListChecks,
  type LucideIcon,
  PenLine,
  Shapes,
  BookMarked,
} from "lucide-react";

import { corDoAno } from "./coresDoAno";

type Tipo = "questoes" | "livreto" | "gestor" | "serie";
const TIPOS: readonly string[] = ["questoes", "livreto", "gestor", "serie"];
type Componente = "MT" | "LP" | "outro";

export interface Capa {
  tipo: Tipo;
  componente: Componente;
  ano: string | null;
  rotulo: string;
  fundo: string;
  lombada: string;
  Icone: LucideIcon;
  IconeFundo: LucideIcon;
}

/** Ficha do livro (spec da vitrine, `metadata.edutrilha_ficha`): quando existe, vence o que o título sugere. */
export interface FichaResumida {
  tipo?: string;
  componente?: string;
  ano?: string;
}

export function capaNaEstante(titulo: string, ficha?: FichaResumida | null): Capa {
  const t = (titulo || "").toLowerCase();
  const tipoDaFicha = ficha?.tipo && TIPOS.includes(ficha.tipo) ? (ficha.tipo as Tipo) : null;
  const tipo: Tipo = tipoDaFicha ?? (t.includes("questões") || t.includes("questoes")
    ? "questoes"
    : t.startsWith("livreto")
    ? "livreto"
    : /gestor|da rede|educação como meta/.test(t)
      ? "gestor"
      : "serie");
  const componenteDaFicha = ficha?.componente === "MT" || ficha?.componente === "LP" ? ficha.componente : null;
  const componente: Componente = componenteDaFicha ?? (t.includes("matemática") || t.includes("matematica")
    ? "MT"
    : t.includes("língua portuguesa") || t.includes("lingua portuguesa")
      ? "LP"
      : "outro");
  const ano = (ficha?.ano?.replace(/º.*$/, "").trim() || null) ?? titulo.match(/(\d+)\s*º\s*ano/i)?.[1] ?? titulo.match(/(\d)ª\s*série/i)?.[1] ?? null;

  const cores: Record<Componente, [string, string]> = {
    MT: ["linear-gradient(150deg, #1d4ed8 0%, #2563eb 45%, #4f46e5 100%)", "#1e3a8a"],
    LP: ["linear-gradient(150deg, #047857 0%, #059669 45%, #0d9488 100%)", "#064e3b"],
    outro: ["linear-gradient(150deg, #334155 0%, #475569 50%, #64748b 100%)", "#1e293b"],
  };
  let [fundo, lombada] = cores[componente];
  if (tipo === "gestor") [fundo, lombada] = ["linear-gradient(150deg, #7c2d12 0%, #b45309 50%, #d97706 100%)", "#7c2d12"];

  // Uma cor por ano (spec 20270102-1141, 16a): lombada, selo, etiqueta e a capa desenhada.
  const doAno = tipo === "gestor" ? undefined : corDoAno(ano);
  if (doAno) [fundo, lombada] = [`linear-gradient(150deg, ${doAno} 0%, ${doAno}cc 100%), #ffffff`, doAno];

  const Icone: LucideIcon =
    tipo === "gestor" ? Landmark : tipo === "questoes" ? ListChecks : componente === "MT" ? Calculator : componente === "LP" ? BookOpenText : BookMarked;
  const IconeFundo: LucideIcon = componente === "MT" ? Shapes : componente === "LP" ? PenLine : BookMarked;
  const rotulo =
    tipo === "gestor"
      ? "Gestor"
      : tipo === "questoes"
        ? "Questões e resoluções"
        : tipo === "livreto"
          ? "Livreto"
          : "Livro do professor";
  return { tipo, componente, ano, rotulo, fundo, lombada, Icone, IconeFundo };
}

/** A capa em si: lombada à esquerda, ilustração grande ao fundo, ícone e selo do ano. */
export function CapaNaEstante({
  titulo,
  progresso = 0,
  ficha,
  imagem,
}: {
  titulo: string;
  progresso?: number;
  ficha?: FichaResumida | null;
  /** URL da capa gerada (spec 20261228-1625). Sem ela, a capa é desenhada. */
  imagem?: string | null;
}) {
  const c = capaNaEstante(titulo, ficha);
  const { Icone, IconeFundo } = c;
  const nomeComponente = c.componente === "MT" ? "Matemática" : c.componente === "LP" ? "Língua Portuguesa" : "";
  return (
    <div
      aria-hidden="true"
      data-capa={imagem ? "imagem" : "desenhada"}
      className="relative aspect-[3/4] w-full overflow-hidden rounded-r-lg rounded-l-sm shadow-[0_10px_24px_-10px_rgba(30,58,138,0.45),0_2px_4px_rgba(30,58,138,0.12)] transition-transform duration-200 group-hover:-translate-y-1 group-hover:rotate-[-0.6deg]"
      style={{ background: c.fundo }}
    >
      {/* Lombada e o vinco da capa. */}
      <div className="absolute inset-y-0 left-0 z-[1] w-3" style={{ background: c.lombada }} />
      <div className="absolute inset-y-0 left-3 z-[1] w-px bg-white/25" />
      <div className="absolute inset-y-0 left-[14px] z-[1] w-2 bg-gradient-to-r from-black/15 to-transparent" />
      {imagem ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={imagem} alt="" className="absolute inset-0 h-full w-full object-cover" loading="lazy" />
      ) : (
        /* Ilustração grande, bem apagada, ao fundo. */
        <IconeFundo className="absolute -bottom-6 -right-6 h-32 w-32 text-white/10" strokeWidth={1.25} />
      )}
      <div className="relative flex h-full flex-col justify-between py-4 pl-7 pr-4 text-white">
        {/* Sem espaço para os dois na mesma linha, o selo do ano desce, à direita: a capa corta o que passa da borda. */}
        <div data-capa-topo="" className="flex flex-wrap items-start gap-2">
          {/* Sobre a capa gerada (clara), o branco translúcido sumia: a etiqueta leva a cor da lombada. */}
          <span
            data-capa-rotulo=""
            className={`max-w-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wider ${imagem ? "rounded-lg text-center max-sm:px-1 max-sm:tracking-normal" : "rounded-full bg-white/15"}`}
            style={imagem ? { background: c.lombada } : undefined}
          >
            {c.rotulo}
          </span>
          {c.ano ? (
            <span data-capa-ano="" className="ml-auto flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-white text-sm font-bold" style={{ color: c.lombada }}>
              {c.ano}º
            </span>
          ) : null}
        </div>
        {imagem ? null : (
          <>
            <Icone className="h-14 w-14 self-center text-white/95 drop-shadow" strokeWidth={1.5} />
            <div className="text-[13px] font-semibold leading-tight">
              {nomeComponente}
              {c.ano ? <span className="block text-[11px] font-normal text-white/80">{c.ano}º ano</span> : null}
            </div>
          </>
        )}
      </div>
      {/* Progresso de leitura como uma fita na base. */}
      {progresso > 0 ? (
        <div className="absolute inset-x-0 bottom-0 h-1 bg-black/20">
          <div className="h-full bg-amber-300" style={{ width: `${Math.min(100, progresso)}%` }} />
        </div>
      ) : null}
    </div>
  );
}

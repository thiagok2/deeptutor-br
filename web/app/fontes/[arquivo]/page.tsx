// Fork (EduTrilha): a página de uma fonte do parceiro do gestor (spec 20261224-0154-fontes-rastreaveis, design D3 e D4).
// Gerada na construção do site a partir de features/edutrilha/fontes/geradas/; só para quem está logado (o proxy exige
// login em toda rota fora das exceções) e sem indexação.
import { readFileSync } from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import { notFound } from "next/navigation";

import { PaginaDaBase } from "@/features/edutrilha/fontes/PaginaDaBase";
import { PaginaDaFonteView } from "@/features/edutrilha/fontes/PaginaDaFonteView";
import { arquivosComPagina, nomeDaPagina, temPaginaEstatica, type PaginaDaFonte } from "@/features/edutrilha/fontes/fontes";

// Spec 20261226-2359: arquivo sem página revisada é lido na hora pelo servidor (PaginaDaBase).
export const dynamicParams = true;

export function generateStaticParams() {
  return arquivosComPagina().map((arquivo) => ({ arquivo: nomeDaPagina(arquivo) }));
}

function ler(nome: string): PaginaDaFonte | null {
  if (!/^[\w.-]+$/.test(nome) || !temPaginaEstatica(`${nome}.md`)) return null;
  const caminho = path.join(process.cwd(), "features", "edutrilha", "fontes", "geradas", `${nome}.json`);
  return JSON.parse(readFileSync(caminho, "utf-8")) as PaginaDaFonte;
}

export async function generateMetadata({ params }: { params: Promise<{ arquivo: string }> }): Promise<Metadata> {
  const pagina = ler((await params).arquivo);
  return {
    title: pagina ? `${pagina.titulo} · Fontes · EduTrilha Tutor` : "Fonte · EduTrilha Tutor",
    robots: { index: false, follow: false },
  };
}

export default async function FontePage({ params }: { params: Promise<{ arquivo: string }> }) {
  const nome = (await params).arquivo;
  if (!/^[\w.-]+$/.test(nome)) notFound();
  const pagina = ler(nome);
  return pagina ? <PaginaDaFonteView pagina={pagina} /> : <PaginaDaBase arquivo={`${nome}.md`} />;
}

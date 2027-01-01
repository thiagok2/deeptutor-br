"use client";

import { CarregandoPagina } from "@/features/edutrilha/brand/CarregandoPagina";
import { PAINEL_DA_PAGINA } from "@/features/edutrilha/brand/painel";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { BotaoVerComo } from "@/features/edutrilha/VerComo";
import { formatarCpf } from "@/features/edutrilha/display-name";
import { ZerarUso } from "@/features/edutrilha/equipe/ZerarUso";
import { apiFetch, apiUrl } from "@/lib/api";

import { CabecalhoDaPagina, Etiqueta } from "../brand/CabecalhoDaPagina";
import { Dica } from "../brand/Dica";
import { DETALHE_DO_QUADRO, NUMERO_DO_QUADRO, QUADRO_DO_NUMERO, ROTULO_DO_QUADRO } from "../brand/tela";
import { ROTULO_PERFIL } from "./useFicha";

export type Situacao = "usou" | "entrou" | "nao_entrou";
export type Acesso = "todos" | "acessaram" | "nao_entraram";

export interface ItemDaEquipe {
  id: string;
  nome: string;
  perfil: string;
  escola: string;
  rede: string;
  outras_escolas: number;
  /** Tem conta no Tutor. Ausente (servidor antigo) = tem. */
  conta?: boolean;
  situacao?: Situacao;
  ultimo_uso?: string | null;
  entrou_em?: string | null;
  uso?: { janela_pct: number | null; semana_pct: number | null; bloqueado: boolean | null } | null;
  /** Só chega para o administrador. */
  cpf?: string;
}
interface Resumo {
  pessoas: number;
  acessaram: number;
  usaram_7_dias: number;
}
interface Lista {
  integracao: boolean;
  administrador?: boolean;
  total: number;
  resumo?: Resumo;
  itens: ItemDaEquipe[];
}
const POR_PAGINA = 20;

const FILTROS: { valor: Acesso; rotulo: string }[] = [
  { valor: "todos", rotulo: "Todos" },
  { valor: "acessaram", rotulo: "Acessaram" },
  { valor: "nao_entraram", rotulo: "Ainda não entraram" },
];

const SELO: Record<Situacao, string> = {
  usou: "bg-emerald-50 text-emerald-700 ring-1 ring-inset ring-emerald-200 dark:bg-emerald-500/10 dark:text-emerald-300 dark:ring-emerald-500/30",
  entrou: "bg-[#eef4ff] text-[#1e40af] ring-1 ring-inset ring-[#dbe6fb] dark:bg-[#1e3a8a]/30 dark:text-[#bfd3ff] dark:ring-[#1e3a8a]/50",
  nao_entrou: "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-400",
};

const temConta = (p: ItemDaEquipe) => p.conta !== false;

/** "Usou hoje", "Usou ontem", "Usou há N dias"; "Entrou, ainda sem conversa"; "Ainda não entrou". */
export function textoDaSituacao(p: ItemDaEquipe, agora: Date = new Date()): string | null {
  if (p.situacao === "nao_entrou") return "Ainda não entrou";
  if (p.situacao === "entrou") return "Entrou, ainda sem conversa";
  if (p.situacao !== "usou" || !p.ultimo_uso) return null;
  const quando = new Date(p.ultimo_uso);
  if (Number.isNaN(quando.getTime())) return "Usou o Tutor";
  const dia = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  const dias = Math.max(0, Math.round((dia(agora) - dia(quando)) / 86_400_000));
  if (dias === 0) return "Usou hoje";
  if (dias === 1) return "Usou ontem";
  return `Usou há ${dias} dias`;
}

function Pct({ v }: { v: number | null | undefined }) {
  return <span className={`tabular-nums ${(v ?? 0) >= 80 ? "text-amber-500" : ""}`}>{v ?? 0}%</span>;
}

function Numero({ rotulo, valor, detalhe }: { rotulo: string; valor: number; detalhe: string }) {
  return (
    <section aria-label={rotulo} className={QUADRO_DO_NUMERO}>
      <span className={ROTULO_DO_QUADRO}>{rotulo}</span>
      <span className={NUMERO_DO_QUADRO}>{valor}</span>
      <span className={`et-equipe-detalhe ${DETALHE_DO_QUADRO}`}>{detalhe}</span>
    </section>
  );
}

/**
 * Equipe e cota (specs/20261223-1130-tela-de-professores e specs/20261231-1710-equipe-com-todos-os-professores):
 * todos os docentes e gestores escolares do EduTrilha no alcance, com ou sem conta no Tutor; quem acessou vem
 * primeiro. Escola e rede vêm do EduTrilha; uso da cota, Ficha e ações só para quem tem conta. Busca, filtros e
 * paginação no servidor. CPF e "Ver como" só para o administrador.
 */
export function ProfessoresPage() {
  const [q, setQ] = useState("");
  const [escola, setEscola] = useState("");
  const [rede, setRede] = useState("");
  const [acesso, setAcesso] = useState<Acesso>("todos");
  const [pagina, setPagina] = useState(1);
  const [lista, setLista] = useState<Lista | null>(null);
  const [erro, setErro] = useState("");

  const carregar = useCallback(async () => {
    const params = new URLSearchParams({ q, escola, rede, acesso, pagina: String(pagina), por_pagina: String(POR_PAGINA) });
    try {
      const r = await apiFetch(apiUrl(`/api/edutrilha/usuarios?${params}`), { skipAuthRedirect: true });
      if (r.status === 403) return setErro("Esta tela é do administrador e do gestor da rede.");
      if (!r.ok) return setErro("Não consegui carregar agora.");
      setLista((await r.json()) as Lista);
      setErro("");
    } catch {
      setErro("Não consegui carregar agora.");
    }
  }, [q, escola, rede, acesso, pagina]);

  // espera um instante após digitar para não consultar a cada tecla
  useEffect(() => {
    const id = window.setTimeout(() => void carregar(), 250);
    return () => window.clearTimeout(id);
  }, [carregar]);

  const mudar = (set: (v: string) => void) => (e: { target: { value: string } }) => {
    set(e.target.value);
    setPagina(1);
  };
  const paginas = Math.max(1, Math.ceil((lista?.total ?? 0) / POR_PAGINA));
  const campo = "rounded-md border border-[var(--border)] bg-transparent px-2.5 py-1.5 text-[13px]";
  const resumo = lista?.resumo;
  const naoEntraram = resumo ? resumo.pessoas - resumo.acessaram : 0;
  const primeiroSemConta = acesso === "todos" ? (lista?.itens.findIndex((p) => !temConta(p)) ?? -1) : -1;

  return (
    <div className="h-full overflow-y-auto"><div className={`mx-auto max-w-5xl ${PAINEL_DA_PAGINA}`}>
      <CabecalhoDaPagina
        titulo="Equipe e cota"
        etiquetas={
          <>
            {resumo ? <Etiqueta destaque>{resumo.acessaram} de {resumo.pessoas} acessaram o Tutor</Etiqueta> : null}
            {/* na mesma linha da etiqueta: no celular não ganha uma linha só para o "i" */}
            <Dica rotulo="Sobre esta tela">
              Aparecem todos os docentes e gestores escolares da rede no EduTrilha, mesmo quem ainda não entrou no
              Tutor; quem acessou vem primeiro, do uso mais recente. Escola e rede vêm do EduTrilha. Uso é quanto cada
              um já usou do limite (semana · janela de horas); zerar libera sem apagar o histórico.
            </Dica>
          </>
        }
      />
      {resumo ? (
        <div className="mt-3 grid grid-cols-3 gap-2 sm:gap-3">
          <Numero rotulo="Pessoas" valor={resumo.pessoas} detalhe="docentes e gestores escolares" />
          <Numero rotulo="Acessaram" valor={resumo.acessaram} detalhe="têm conta no Tutor" />
          <Numero rotulo="Usaram em 7 dias" valor={resumo.usaram_7_dias} detalhe="conversaram na última semana" />
        </div>
      ) : null}
      <div className="mt-4 flex flex-wrap gap-2">
        <input className={`${campo} min-w-[14rem] flex-1`} placeholder="Buscar por nome, escola ou rede" value={q} onChange={mudar(setQ)} aria-label="Buscar" />
        <input className={`${campo} max-sm:w-[calc(50%-0.25rem)]`} placeholder="Escola" value={escola} onChange={mudar(setEscola)} aria-label="Filtrar por escola" />
        <input className={`${campo} max-sm:w-[calc(50%-0.25rem)]`} placeholder="Rede" value={rede} onChange={mudar(setRede)} aria-label="Filtrar por rede" />
      </div>
      <div role="group" aria-label="Quem mostrar" className="mt-2 flex flex-wrap gap-1.5">
        {FILTROS.map((f) => (
          <button
            key={f.valor}
            type="button"
            aria-pressed={acesso === f.valor}
            onClick={() => {
              setAcesso(f.valor);
              setPagina(1);
            }}
            className={`rounded-full border px-3 py-1 text-[12.5px] transition-colors ${
              acesso === f.valor
                ? "border-[#2563eb] bg-[#2563eb] text-white"
                : "border-[var(--border)] text-[var(--muted-foreground)] hover:border-[#2563eb]/40 hover:text-[var(--foreground)]"
            }`}
          >
            {f.rotulo}
          </button>
        ))}
      </div>
      {lista === null && !erro ? <CarregandoPagina dentro /> : null}
      {erro ? <p className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">{erro}</p> : null}
      {lista && !lista.integracao ? (
        <p className="mt-4 rounded-md bg-amber-500/10 p-3 text-[12.5px]">
          EduTrilha indisponível agora: a lista mostra só quem tem conta no Tutor, sem escola e rede.
        </p>
      ) : null}
      {lista ? (
        <>
          <table className="et-equipe mt-4 w-full text-left text-[13px]">
            <thead className="text-[11.5px] uppercase text-[var(--muted-foreground)]">
              <tr>
                <th className="py-2">Pessoa</th>
                <th>Acesso</th>
                <th>Perfil</th>
                <th>Escola · Rede</th>
                <th title="Semana · janela de horas">Uso</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {lista.itens.map((p, i) => {
                const conta = temConta(p);
                const situacao = textoDaSituacao(p);
                return [
                  i === primeiroSemConta && i > 0 ? (
                    <tr key={`${p.id}-separador`} className="et-equipe-separador">
                      <td colSpan={6} className="pb-1 pt-4 text-[11.5px] font-semibold uppercase tracking-wide text-[var(--muted-foreground)]">
                        Ainda não entraram ({naoEntraram})
                      </td>
                    </tr>
                  ) : null,
                  <tr
                    key={p.id}
                    data-situacao={p.situacao ?? "usou"}
                    className={`et-equipe-linha border-t border-[var(--border)] ${
                      conta ? "" : "text-[var(--muted-foreground)]"
                    }`}
                  >
                    <td className="et-equipe-nome py-2">
                      {conta ? (
                        <Link href={`/ficha/${p.id}`} prefetch={false} className="font-medium text-[var(--foreground)] underline-offset-2 hover:underline">
                          {p.nome}
                        </Link>
                      ) : (
                        <span>{p.nome}</span>
                      )}
                      {lista.administrador && conta ? (
                        <div className="text-[11.5px] text-[var(--muted-foreground)]">{p.cpf ? `CPF ${formatarCpf(p.cpf)}` : "CPF não informado"}</div>
                      ) : null}
                    </td>
                    <td className="et-equipe-acesso">
                      {situacao && p.situacao ? (
                        <span className={`inline-flex whitespace-nowrap rounded-full px-2 py-0.5 text-[11.5px] font-medium ${SELO[p.situacao]}`}>{situacao}</span>
                      ) : null}
                    </td>
                    <td className="et-equipe-miudo">{ROTULO_PERFIL[p.perfil] ?? p.perfil}</td>
                    <td className="et-equipe-miudo">
                      {p.escola || "—"}
                      {p.outras_escolas > 0 ? <span className="text-[var(--muted-foreground)]"> +{p.outras_escolas}</span> : null}
                      {p.rede ? <div className="et-equipe-rede text-[11.5px] text-[var(--muted-foreground)]">{p.rede}</div> : null}
                    </td>
                    <td className="et-equipe-miudo whitespace-nowrap">
                      {conta && p.uso ? (
                        <>
                          <Pct v={p.uso.semana_pct} /> · <Pct v={p.uso.janela_pct} />
                          {p.uso.bloqueado ? <div className="text-[11.5px] text-amber-600">No limite</div> : null}
                        </>
                      ) : conta ? "—" : null}
                    </td>
                    <td className="et-equipe-acoes text-right">
                      {conta ? (
                        <div className="flex items-center justify-end gap-1">
                          {lista.administrador ? <BotaoVerComo contaId={p.id} nome={p.nome} /> : null}
                          <ZerarUso contaId={p.id} nome={p.nome} aoZerar={(e) => (e ? setErro(e) : void carregar())} />
                        </div>
                      ) : null}
                    </td>
                  </tr>,
                ];
              })}
            </tbody>
          </table>
          {lista.itens.length === 0 ? <p className="mt-4 text-[13px]">Ninguém encontrado com esses filtros.</p> : null}
          <div className="mt-4 flex items-center justify-between text-[12.5px]">
            <span>{lista.total} {lista.total === 1 ? "pessoa" : "pessoas"}</span>
            <div className="flex items-center gap-2">
              <button type="button" disabled={pagina <= 1} onClick={() => setPagina(pagina - 1)} className="rounded border border-[var(--border)] px-2 py-1 disabled:opacity-40">Anterior</button>
              <span>{pagina} de {paginas}</span>
              <button type="button" disabled={pagina >= paginas} onClick={() => setPagina(pagina + 1)} className="rounded border border-[var(--border)] px-2 py-1 disabled:opacity-40">Próxima</button>
            </div>
          </div>
        </>
      ) : null}
    </div></div>
  );
}

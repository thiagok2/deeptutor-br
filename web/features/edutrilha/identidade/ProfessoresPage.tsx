"use client";

import { CarregandoPagina } from "@/features/edutrilha/brand/CarregandoPagina";
import { PAINEL_DA_PAGINA } from "@/features/edutrilha/brand/painel";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

import { BotaoVerComo } from "@/features/edutrilha/VerComo";
import { formatarCpf } from "@/features/edutrilha/display-name";
import { ZerarUso } from "@/features/edutrilha/equipe/ZerarUso";
import { apiFetch, apiUrl } from "@/lib/api";
import { ROTULO_PERFIL } from "./useFicha";

interface Item {
  id: string;
  nome: string;
  perfil: string;
  escola: string;
  rede: string;
  outras_escolas: number;
  uso?: { janela_pct: number | null; semana_pct: number | null; bloqueado: boolean | null } | null;
  /** Só chega para o administrador. */
  cpf?: string;
}
interface Lista {
  integracao: boolean;
  administrador?: boolean;
  total: number;
  itens: Item[];
}
const POR_PAGINA = 20;

function Pct({ v }: { v: number | null | undefined }) {
  return <span className={`tabular-nums ${(v ?? 0) >= 80 ? "text-amber-500" : ""}`}>{v ?? 0}%</span>;
}

/**
 * Tela única de professores (specs/20261223-1130-tela-de-professores): escola e rede do EduTrilha, uso da cota,
 * e as ações. Busca e paginação no servidor. Clicar no nome abre a ficha. CPF e "Ver como" só para o administrador.
 */
export function ProfessoresPage() {
  const [q, setQ] = useState("");
  const [escola, setEscola] = useState("");
  const [rede, setRede] = useState("");
  const [pagina, setPagina] = useState(1);
  const [lista, setLista] = useState<Lista | null>(null);
  const [erro, setErro] = useState("");

  const carregar = useCallback(async () => {
    const params = new URLSearchParams({ q, escola, rede, pagina: String(pagina), por_pagina: String(POR_PAGINA) });
    try {
      const r = await apiFetch(apiUrl(`/api/edutrilha/usuarios?${params}`), { skipAuthRedirect: true });
      if (r.status === 403) return setErro("Esta tela é do administrador e do gestor da rede.");
      if (!r.ok) return setErro("Não consegui carregar agora.");
      setLista((await r.json()) as Lista);
      setErro("");
    } catch {
      setErro("Não consegui carregar agora.");
    }
  }, [q, escola, rede, pagina]);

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

  return (
    <div className="h-full overflow-y-auto"><div className={`mx-auto max-w-5xl ${PAINEL_DA_PAGINA}`}>
      <h1 className="text-lg font-semibold">Professores</h1>
      <p className="mt-1 text-[12.5px] text-[var(--muted-foreground)]">
        Escola e rede vêm do EduTrilha. Uso é quanto cada um já usou do limite; zerar libera sem apagar o histórico.
      </p>
      <div className="mt-4 flex flex-wrap gap-2">
        <input className={`${campo} min-w-[14rem] flex-1`} placeholder="Buscar por nome, escola ou rede" value={q} onChange={mudar(setQ)} aria-label="Buscar" />
        <input className={campo} placeholder="Escola" value={escola} onChange={mudar(setEscola)} aria-label="Filtrar por escola" />
        <input className={campo} placeholder="Rede" value={rede} onChange={mudar(setRede)} aria-label="Filtrar por rede" />
      </div>
      {lista === null && !erro ? <CarregandoPagina dentro /> : null}
      {erro ? <p className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">{erro}</p> : null}
      {lista && !lista.integracao ? (
        <p className="mt-4 rounded-md bg-amber-500/10 p-3 text-[12.5px]">
          Escola e rede indisponíveis agora (EduTrilha não respondeu); a lista segue sem esses dados.
        </p>
      ) : null}
      {lista ? (
        <>
          <table className="mt-4 w-full text-left text-[13px]">
            <thead className="text-[11.5px] uppercase text-[var(--muted-foreground)]">
              <tr>
                <th className="py-2">Professor</th>
                <th>Perfil</th>
                <th>Escola · Rede</th>
                <th title="Semana · janela de horas">Uso</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {lista.itens.map((p) => (
                <tr key={p.id} className="border-t border-[var(--border)]">
                  <td className="py-2">
                    <Link href={`/ficha/${p.id}`} prefetch={false} className="font-medium underline-offset-2 hover:underline">
                      {p.nome}
                    </Link>
                    {lista.administrador ? (
                      <div className="text-[11.5px] text-[var(--muted-foreground)]">{p.cpf ? `CPF ${formatarCpf(p.cpf)}` : "CPF não informado"}</div>
                    ) : null}
                  </td>
                  <td>{ROTULO_PERFIL[p.perfil] ?? p.perfil}</td>
                  <td>
                    {p.escola || "—"}
                    {p.outras_escolas > 0 ? <span className="text-[var(--muted-foreground)]"> +{p.outras_escolas}</span> : null}
                    {p.rede ? <div className="text-[11.5px] text-[var(--muted-foreground)]">{p.rede}</div> : null}
                  </td>
                  <td className="whitespace-nowrap">
                    {p.uso ? (
                      <>
                        <Pct v={p.uso.semana_pct} /> · <Pct v={p.uso.janela_pct} />
                        {p.uso.bloqueado ? <div className="text-[11.5px] text-amber-600">No limite</div> : null}
                      </>
                    ) : "—"}
                  </td>
                  <td className="text-right">
                    <div className="flex items-center justify-end gap-1">
                      {lista.administrador ? <BotaoVerComo contaId={p.id} nome={p.nome} /> : null}
                      <ZerarUso contaId={p.id} nome={p.nome} aoZerar={(e) => (e ? setErro(e) : void carregar())} />
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {lista.itens.length === 0 ? <p className="mt-4 text-[13px]">Nenhum professor encontrado.</p> : null}
          <div className="mt-4 flex items-center justify-between text-[12.5px]">
            <span>{lista.total} {lista.total === 1 ? "professor" : "professores"}</span>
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

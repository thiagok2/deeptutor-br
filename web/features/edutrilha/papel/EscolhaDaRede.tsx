"use client";

/**
 * fork (EduTrilha): a tela separada do administrador para usar o papel de gestor de uma rede (spec 20261226-1810, D9).
 * Escolhida a rede, a tela inteira recarrega como a do gestor dela: home do gestor, "Como professor" com escola → turma
 * → estação e o parceiro de normas, se houver. "Voltar à minha tela" (na faixa do alto) devolve tudo como antes.
 */

import { Search } from "lucide-react";
import { useEffect, useState } from "react";

import { CarregandoPagina } from "../brand/CarregandoPagina";
import { PAINEL_DA_PAGINA } from "../brand/painel";
import { lerRedes, usarComoGestorDaRede, type RedeComTurma } from "../acoesDoVerComo";

/** Acima disto, a busca aparece. */
const BUSCA_A_PARTIR = 8;

const plural = (n: number, um: string, varios: string) => `${n} ${n === 1 ? um : varios}`;

export function EscolhaDaRede() {
  const [redes, setRedes] = useState<RedeComTurma[] | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [busca, setBusca] = useState("");

  useEffect(() => {
    let vivo = true;
    void lerRedes().then((r) => {
      if (!vivo) return;
      if (r === null) setErro("Esta tela é do administrador.");
      else if (!r.disponivel) setErro("O EduTrilha não respondeu agora. Tente de novo daqui a pouco.");
      setRedes(r?.redes ?? []);
    });
    return () => {
      vivo = false;
    };
  }, []);

  const termo = busca.trim().toLocaleLowerCase("pt-BR");
  const lista = (redes ?? []).filter(
    (r) => !termo || `${r.nome} ${r.municipio} ${r.uf}`.toLocaleLowerCase("pt-BR").includes(termo),
  );

  return (
    <div className="h-full overflow-y-auto">
      <div className={`mx-auto max-w-3xl ${PAINEL_DA_PAGINA}`}>
        <h1 className="text-lg font-semibold">Acessar como gestor de uma rede</h1>
        <p className="mt-1 text-[12.5px] text-[var(--muted-foreground)]">
          Escolha a rede. A sua tela passa a ser a do gestor dela, com o modo professor e as turmas da rede. Para voltar,
          use &ldquo;Voltar à minha tela&rdquo;, no alto.
        </p>
        {(redes?.length ?? 0) > BUSCA_A_PARTIR ? (
          <label className="mt-4 flex items-center gap-2 rounded-xl border border-[var(--border)] px-3 py-2 text-[13px]">
            <Search size={14} aria-hidden="true" className="text-[var(--muted-foreground)]" />
            <input
              type="search"
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
              placeholder="Buscar rede ou município"
              aria-label="Buscar rede"
              className="min-w-0 flex-1 bg-transparent outline-none"
            />
          </label>
        ) : null}
        {redes === null ? <CarregandoPagina dentro /> : null}
        {erro ? (
          <p role="alert" className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">
            {erro}
          </p>
        ) : null}
        {redes && !erro && redes.length === 0 ? (
          <p className="mt-4 text-[13px] text-[var(--muted-foreground)]">Nenhuma rede tem turmas ainda.</p>
        ) : null}
        <div className="mt-4 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          {lista.map((r) => (
            <button
              key={r.rede_id}
              type="button"
              onClick={() => void usarComoGestorDaRede(r.rede_id).then(setErro)}
              className="flex flex-col gap-0.5 rounded-xl border border-[var(--border)] bg-[var(--card)] px-4 py-3 text-left transition hover:border-[#1e3a8a]/40 hover:bg-[#1e3a8a]/[0.04]"
            >
              <span className="text-[14.5px] font-semibold text-[var(--foreground)]">{r.nome}</span>
              <span className="text-[12.5px] text-[var(--muted-foreground)]">
                {[r.uf, plural(r.escolas, "escola", "escolas"), plural(r.turmas, "turma", "turmas")].filter(Boolean).join(" · ")}
              </span>
            </button>
          ))}
          {redes && termo && lista.length === 0 ? (
            <p className="text-[12.5px] text-[var(--muted-foreground)]">Nenhuma rede com esse nome.</p>
          ) : null}
        </div>
      </div>
    </div>
  );
}

"use client";

import { CarregandoPagina } from "@/features/edutrilha/brand/CarregandoPagina";
import { PAINEL_DA_PAGINA } from "@/features/edutrilha/brand/painel";
import { useCallback, useEffect, useState } from "react";

import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { apiFetch, apiUrl } from "@/lib/api";

interface Linha {
  id: string;
  nome: string;
  funcao: string;
  janela_pct: number | null;
  semana_pct: number | null;
  bloqueado: boolean | null;
}
type Alvo = "janela" | "semana" | "ambas";
const ROTULO: Record<Alvo, string> = { janela: "a janela de horas", semana: "a semana", ambas: "a janela e a semana" };

function Pct({ v }: { v: number | null }) {
  return <span className={`tabular-nums ${(v ?? 0) >= 80 ? "text-amber-500" : ""}`}>{v ?? 0}%</span>;
}

/** Tela da equipe (admin e gestor de rede): uso de cada professor e ação de zerar. O servidor decide a permissão. */
export function EquipePage() {
  const [linhas, setLinhas] = useState<Linha[] | null>(null);
  const [erro, setErro] = useState("");
  const [zerar, setZerar] = useState<{ linha: Linha; alvo: Alvo } | null>(null);
  const [ocupado, setOcupado] = useState(false);

  const carregar = useCallback(async () => {
    try {
      const r = await apiFetch(apiUrl("/api/edutrilha/cota/equipe"), { skipAuthRedirect: true });
      if (r.status === 403) return setErro("Esta tela é do administrador e do gestor da rede.");
      if (!r.ok) return setErro("Não consegui carregar a equipe agora.");
      setLinhas(((await r.json()) as { professores: Linha[] }).professores ?? []);
      setErro("");
    } catch {
      setErro("Não consegui carregar a equipe agora.");
    }
  }, []);

  useEffect(() => {
    void carregar();
  }, [carregar]);

  const confirmar = async () => {
    if (!zerar) return;
    setOcupado(true);
    try {
      const r = await apiFetch(apiUrl(`/api/edutrilha/cota/${zerar.linha.id}/zerar`), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ alvo: zerar.alvo }),
      });
      if (!r.ok) setErro("Não consegui zerar. Tente de novo.");
    } finally {
      setOcupado(false);
      setZerar(null);
      void carregar();
    }
  };

  return (
    <div className="h-full overflow-y-auto"><div className={`mx-auto max-w-3xl px-6 ${PAINEL_DA_PAGINA}`}>
      <h1 className="text-lg font-semibold text-[var(--foreground)]">Uso da equipe</h1>
      <p className="mt-1 text-[13px] text-[var(--muted-foreground)]">
        Quanto cada professor já usou do limite. Zerar libera o professor sem apagar o histórico de uso.
      </p>
      {erro ? <p className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">{erro}</p> : null}
      {linhas === null && !erro ? <CarregandoPagina dentro /> : null}
      {linhas && linhas.length === 0 ? <p className="mt-6 text-[13px]">Nenhum professor com conta ainda.</p> : null}
      {linhas && linhas.length > 0 ? (
        <table className="mt-5 w-full text-left text-[13px]">
          <thead className="text-[11.5px] uppercase text-[var(--muted-foreground)]">
            <tr>
              <th className="py-2">Professor</th>
              <th>Janela</th>
              <th>Semana</th>
              <th>Estado</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {linhas.map((l) => (
              <tr key={l.id} className="border-t border-[var(--border)]">
                <td className="py-2">
                  {l.nome}
                  <span className="ml-2 text-[11px] text-[var(--muted-foreground)]">{l.funcao}</span>
                </td>
                <td><Pct v={l.janela_pct} /></td>
                <td><Pct v={l.semana_pct} /></td>
                <td>{l.bloqueado ? "No limite" : "Livre"}</td>
                <td className="text-right">
                  <select
                    aria-label={`Zerar ${l.nome}`}
                    defaultValue=""
                    onChange={(e) => {
                      if (e.target.value) setZerar({ linha: l, alvo: e.target.value as Alvo });
                      e.target.value = "";
                    }}
                    className="rounded-md border border-[var(--border)] bg-transparent px-2 py-1 text-[12px]"
                  >
                    <option value="">Zerar…</option>
                    <option value="janela">A janela de horas</option>
                    <option value="semana">A semana</option>
                    <option value="ambas">As duas</option>
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : null}
      <ConfirmDialog
        open={!!zerar}
        title="Zerar o uso?"
        confirmLabel="Zerar"
        cancelLabel="Cancelar"
        busy={ocupado}
        busyLabel="Zerando…"
        onConfirm={confirmar}
        onCancel={() => setZerar(null)}
      >
        {zerar ? `Isto libera ${zerar.linha.nome} zerando ${ROTULO[zerar.alvo]}. O histórico de uso continua guardado.` : null}
      </ConfirmDialog>
    </div></div>
  );
}

"use client";

/**
 * fork (EduTrilha): as três peças de tela do "ver como" (specs/20261223-1021-ver-como-pessoa).
 *
 * - `MenuVerComo`: no menu do usuário, "Ver como professor" e "Ver como gestor" (sorteiam), "Acessar como gestor da
 *   rede" (abre a escolha da rede, spec 20261226-1810 D9), ou "Voltar à minha tela".
 * - `FaixaVerComo`: no alto, "Vendo como Helena · Docente", com "Sortear outro" e "Voltar"; ou "Como gestor da rede ·
 *   Maceió", com "Trocar a rede" e "Voltar".
 * - `BotaoVerComo`: na lista de usuários do administrador, para escolher a pessoa.
 *
 * Quem está sendo visto vem só do status de login (`ver_como`); as ações estão em `acoesDoVerComo.ts`.
 */

import Link from "next/link";
import { useEffect, useState } from "react";
import { Eye, EyeOff, LayoutDashboard, Landmark, Shuffle } from "lucide-react";

import { fetchAuthStatus, type AuthStatus } from "@/lib/auth";

import { ROTULO_PERFIL } from "./identidade/useFicha";
import { eGestorNoStatus, TELA_DO_PAINEL, TELA_DO_PAINEL_DO_GESTOR } from "./painel/inicio";
import {
  encerrarVerComo,
  SORTEIOS,
  sortearVerComo,
  TELA_DA_REDE,
  verComo,
  type GrupoParaSortear,
  type VistoNaTela,
} from "./acoesDoVerComo";

function useStatus(): AuthStatus | null {
  const [status, setStatus] = useState<AuthStatus | null>(null);
  useEffect(() => {
    let vivo = true;
    void fetchAuthStatus().then((s) => vivo && setStatus(s));
    return () => {
      vivo = false;
    };
  }, []);
  return status;
}

/** Erro da última ação, mostrado onde ela foi pedida. */
function useAcao(): [string | null, (acao: () => Promise<string | null>) => void] {
  const [erro, setErro] = useState<string | null>(null);
  return [erro, (acao) => void acao().then(setErro)];
}

const ITEM =
  "flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-[13.5px] text-[var(--muted-foreground)] transition-colors hover:bg-[var(--background)]/50 hover:text-[var(--foreground)]";


/** O item "Painel" do gestor (e do administrador "como gestor da rede"), spec 20261226-2350 D2. */
function ItemPainelDoGestor() {
  return (
    <Link href={TELA_DO_PAINEL_DO_GESTOR} prefetch={false} className={ITEM}>
      <LayoutDashboard size={16} strokeWidth={1.7} />
      <span className="truncate">Painel</span>
    </Link>
  );
}

/** Itens do menu do usuário: os do administrador; para o gestor, só o "Painel". */
export function MenuVerComo() {
  const status = useStatus();
  const [erro, agir] = useAcao();
  if (!status?.is_admin) return eGestorNoStatus(status) ? <ItemPainelDoGestor /> : null;
  if (status.ver_como) {
    return (
      <>
        {eGestorNoStatus(status) ? <ItemPainelDoGestor /> : null}
        <button type="button" onClick={() => agir(encerrarVerComo)} className={ITEM}>
          <EyeOff size={16} strokeWidth={1.7} />
          <span className="truncate">Voltar à minha tela</span>
        </button>
      </>
    );
  }
  return (
    <>
      <Link href={TELA_DO_PAINEL} prefetch={false} className={ITEM}>
        <LayoutDashboard size={16} strokeWidth={1.7} />
        <span className="truncate">Painel</span>
      </Link>
      {SORTEIOS.map(({ grupo, rotulo }) => (
        <button key={grupo} type="button" onClick={() => agir(() => sortearVerComo(grupo))} className={ITEM}>
          <Eye size={16} strokeWidth={1.7} />
          <span className="truncate">{rotulo}</span>
        </button>
      ))}
      <Link href={TELA_DA_REDE} prefetch={false} className={ITEM}>
        <Landmark size={16} strokeWidth={1.7} />
        <span className="truncate">Acessar como gestor de uma rede</span>
      </Link>
      {erro && <p role="alert" className="px-3 pb-1 text-[12px] text-red-600">{erro}</p>}
    </>
  );
}

/** Faixa no alto enquanto o administrador vê como alguém. */
export function FaixaVerComo() {
  const status = useStatus();
  const [erro, agir] = useAcao();
  const pessoa = (status?.is_admin ? status.ver_como : null) as VistoNaTela | null;
  if (!pessoa) return null;
  if (pessoa.rede) {
    return (
      <div
        role="status"
        className="flex flex-wrap items-center justify-center gap-x-3 gap-y-0.5 bg-[var(--accent)] px-3 py-1 text-[12.5px] text-[var(--accent-foreground)]"
      >
        <span>
          Como gestor da rede · <strong className="font-semibold">{pessoa.rede.nome}</strong>
        </span>
        <Link href={TELA_DA_REDE} prefetch={false} className="underline">
          Trocar a rede
        </Link>
        <button type="button" onClick={() => agir(encerrarVerComo)} className="font-semibold underline">
          Voltar à minha tela
        </button>
        {erro && <span role="alert">{erro}</span>}
      </div>
    );
  }
  const grupo: GrupoParaSortear = pessoa.perfil === "DOCENTE" ? "professor" : "gestor";
  return (
    <div
      role="status"
      className="flex flex-wrap items-center justify-center gap-x-3 gap-y-0.5 bg-[var(--accent)] px-3 py-1 text-[12.5px] text-[var(--accent-foreground)]"
    >
      <span>
        Vendo como <strong className="font-semibold">{pessoa.nome}</strong> · {ROTULO_PERFIL[pessoa.perfil] ?? pessoa.perfil}
      </span>
      <button type="button" onClick={() => agir(() => sortearVerComo(grupo))} className="inline-flex items-center gap-1 underline">
        <Shuffle size={12} strokeWidth={2} />
        Sortear outro
      </button>
      <button type="button" onClick={() => agir(encerrarVerComo)} className="font-semibold underline">
        Voltar à minha tela
      </button>
      {erro && <span role="alert">{erro}</span>}
    </div>
  );
}

/** Na lista de usuários do administrador: ver o Tutor como esta conta (só contas ligadas ao EduTrilha). */
export function BotaoVerComo({ contaId, nome }: { contaId: string; nome: string }) {
  const [erro, agir] = useAcao();
  return (
    <button
      type="button"
      title={erro ?? `Ver o Tutor como ${nome}`}
      aria-label={`Ver como ${nome}`}
      onClick={() => agir(() => verComo(contaId))}
      className="inline-flex items-center gap-1 whitespace-nowrap rounded-md px-2 py-1 text-[12px] text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)] hover:text-[var(--foreground)]"
    >
      <Eye size={14} strokeWidth={1.8} />
      Ver como
    </button>
  );
}

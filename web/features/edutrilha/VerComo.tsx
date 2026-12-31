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
import { ArrowLeftRight, Eye, EyeOff, LayoutDashboard, Landmark, Shuffle, Undo2 } from "lucide-react";

import { fetchAuthStatus, type AuthStatus } from "@/lib/auth";
import { Tooltip } from "@/shared/ui/Tooltip";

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

/**
 * "Rede Municipal de Maceió" → "Maceió"; "Rede Estadual de Alagoas" → "Alagoas". A faixa curta do celular usa o nome
 * curto (spec 20261231-1253 D4); sem o prefixo conhecido, o nome fica como veio.
 */
export function nomeCurtoDaRede(nome: string): string {
  const curto = nome.trim().replace(/^rede\s+(municipal|estadual)(\s+de\s+ensino)?\s+(de|do|da|dos|das)\s+/i, "");
  return curto || nome.trim();
}

/**
 * Faixa no alto enquanto o administrador vê como alguém. Abaixo de 640 px fica numa linha só (spec 20261231-1253 D4):
 * o nome curto e as ações só com ícone; o texto das ações continua como nome acessível (`sr-only`) e na dica (`Tooltip`).
 */
const FAIXA =
  "flex flex-wrap items-center justify-center gap-x-3 gap-y-0.5 bg-[var(--accent)] px-3 py-1 text-[12.5px] text-[var(--accent-foreground)] max-sm:flex-nowrap max-sm:gap-x-2 max-sm:py-0.5";
const ACAO = "inline-flex shrink-0 items-center gap-1 underline max-sm:rounded max-sm:p-1 max-sm:no-underline";
const SO_NO_CELULAR = "sm:hidden";
const DICA_DA_ACAO = "inline-flex shrink-0";
const TEXTO_DA_ACAO = "max-sm:sr-only";

export function FaixaVerComo() {
  const status = useStatus();
  const [erro, agir] = useAcao();
  const pessoa = (status?.is_admin ? status.ver_como : null) as VistoNaTela | null;
  if (!pessoa) return null;
  if (pessoa.rede) {
    return (
      <div role="status" data-et-faixa="" className={FAIXA}>
        <span className="min-w-0 truncate">
          <span className="max-sm:hidden">Como gestor da rede · </span>
          <Landmark size={13} strokeWidth={2} aria-hidden="true" className={`mr-1 inline align-[-2px] ${SO_NO_CELULAR}`} />
          <strong className="font-semibold max-sm:hidden">{pessoa.rede.nome}</strong>
          <strong className={`font-semibold ${SO_NO_CELULAR}`}>
            {nomeCurtoDaRede(pessoa.rede.nome)}
          </strong>
        </span>
        <Tooltip label="Trocar a rede" className={DICA_DA_ACAO}>
          <Link href={TELA_DA_REDE} prefetch={false} className={ACAO}>
            <ArrowLeftRight size={14} strokeWidth={2} aria-hidden="true" className={SO_NO_CELULAR} />
            <span className={TEXTO_DA_ACAO}>Trocar a rede</span>
          </Link>
        </Tooltip>
        <Tooltip label="Voltar à minha tela" className={DICA_DA_ACAO}>
          <button type="button" onClick={() => agir(encerrarVerComo)} className={`${ACAO} font-semibold`}>
            <Undo2 size={14} strokeWidth={2} aria-hidden="true" className={SO_NO_CELULAR} />
            <span className={TEXTO_DA_ACAO}>Voltar à minha tela</span>
          </button>
        </Tooltip>
        {erro && <span role="alert">{erro}</span>}
      </div>
    );
  }
  const grupo: GrupoParaSortear = pessoa.perfil === "DOCENTE" ? "professor" : "gestor";
  return (
    <div role="status" data-et-faixa="" className={FAIXA}>
      <span className="min-w-0 truncate">
        <span className="max-sm:hidden">Vendo como </span>
        <Eye size={13} strokeWidth={2} aria-hidden="true" className={`mr-1 inline align-[-2px] ${SO_NO_CELULAR}`} />
        <strong className="font-semibold">{pessoa.nome}</strong> · {ROTULO_PERFIL[pessoa.perfil] ?? pessoa.perfil}
      </span>
      <Tooltip label="Sortear outro" className={DICA_DA_ACAO}>
        <button type="button" onClick={() => agir(() => sortearVerComo(grupo))} className={ACAO}>
          <Shuffle size={12} strokeWidth={2} aria-hidden="true" />
          <span className={TEXTO_DA_ACAO}>Sortear outro</span>
        </button>
      </Tooltip>
      <Tooltip label="Voltar à minha tela" className={DICA_DA_ACAO}>
        <button type="button" onClick={() => agir(encerrarVerComo)} className={`${ACAO} font-semibold`}>
          <Undo2 size={14} strokeWidth={2} aria-hidden="true" className={SO_NO_CELULAR} />
          <span className={TEXTO_DA_ACAO}>Voltar à minha tela</span>
        </button>
      </Tooltip>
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

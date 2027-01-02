"use client";

/**
 * fork (EduTrilha): o botão flutuante de novidades (specs/20270102-1340-novidades-da-versao). No computador fica na
 * borda direita, acima da assinatura vertical; no celular, na barra do alto, para não cobrir o texto. A bolinha some
 * depois que a pessoa abre a lista desta versão (guardado no navegador).
 */

import { Sparkles, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";

import { usePapel } from "../papel/usePapel";
import { useListaGuiada } from "../useListaGuiada";
import { novidadesPara, VERSAO, type GrupoDeNovidades, type Publico } from "./versao";

export const CHAVE_VISTA = "edutrilha:novidades-vistas";

function jaViu(): boolean {
  try {
    return window.localStorage.getItem(CHAVE_VISTA) === VERSAO.numero;
  } catch {
    return true;
  }
}

function marcarVista(): void {
  try {
    window.localStorage.setItem(CHAVE_VISTA, VERSAO.numero);
  } catch {
    // Navegador sem armazenamento: a bolinha só não fica guardada.
  }
}

export function NovidadesDaVersao() {
  const lista = useListaGuiada();
  const papel = usePapel();
  const [aberto, setAberto] = useState(false);
  const [nova, setNova] = useState(false);
  const botao = useRef<HTMLButtonElement>(null);
  useEffect(() => setNova(!jaViu()), []);

  // Sem saber quem é, não mostra: a lista muda com o perfil.
  if (lista === undefined || (lista !== null && papel.carregando)) return null;
  const publicos = new Set<Publico>();
  if (lista === null) publicos.add("admin");
  if (papel.gestor) publicos.add("gestor");
  if (!papel.gestor || papel.podeModoProfessor) publicos.add("professor");

  return (
    <>
      <button
        ref={botao}
        type="button"
        aria-haspopup="dialog"
        aria-label={`Novidades da versão ${VERSAO.numero}${nova ? " (ainda não vistas)" : ""}`}
        title={`Novidades da versão ${VERSAO.numero}`}
        onClick={() => {
          setAberto(true);
          setNova(false);
          marcarVista();
        }}
        className="absolute right-2 top-1 z-[25] inline-flex h-9 w-9 items-center justify-center rounded-full border border-[#2563eb]/30 bg-white text-[#1d4ed8] shadow-md transition hover:border-[#2563eb] hover:bg-[#eef4ff] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2563eb] dark:bg-[#1e293b] dark:text-[#bfd3ff] md:right-1 md:top-[40%]"
      >
        <Sparkles size={17} strokeWidth={1.9} aria-hidden="true" />
        {nova ? (
          <span data-testid="novidade-nao-vista" aria-hidden="true" className="absolute -right-0.5 -top-0.5 h-3 w-3 rounded-full border-2 border-white bg-[#f59e0b]" />
        ) : null}
      </button>
      {aberto
        ? createPortal(
            <ListaDeNovidades
              grupos={novidadesPara(publicos)}
              fechar={() => {
                setAberto(false);
                botao.current?.focus();
              }}
            />,
            document.body,
          )
        : null}
    </>
  );
}

function ListaDeNovidades({ grupos, fechar }: { grupos: GrupoDeNovidades[]; fechar: () => void }) {
  const botaoFechar = useRef<HTMLButtonElement>(null);
  const fecharAtual = useRef(fechar);
  useEffect(() => {
    fecharAtual.current = fechar;
  }, [fechar]);
  useEffect(() => {
    botaoFechar.current?.focus();
    const tecla = (e: KeyboardEvent) => {
      if (e.key === "Escape") fecharAtual.current();
    };
    document.addEventListener("keydown", tecla);
    return () => document.removeEventListener("keydown", tecla);
  }, []);
  const [ano, mes, dia] = VERSAO.data.split("-");

  return (
    <div
      className="fixed inset-0 z-[80] flex items-center justify-center bg-[var(--overlay,rgba(15,23,42,0.35))] px-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="novidades-titulo"
      onClick={fechar}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        className="flex max-h-[88vh] w-full max-w-lg flex-col rounded-2xl border border-[#dbe6fb] bg-[var(--card)] text-left shadow-xl"
      >
        <div className="flex items-start justify-between gap-3 border-b border-[var(--border)] px-5 py-4">
          <div>
            <h2 id="novidades-titulo" className="text-lg font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">
              Novidades da versão {VERSAO.numero}
            </h2>
            <p className="mt-0.5 text-[12.5px] text-[var(--muted-foreground)]">
              {`${dia}/${mes}/${ano}`} · o que mudou desde a última versão
            </p>
          </div>
          <button
            ref={botaoFechar}
            type="button"
            onClick={fechar}
            aria-label="Fechar"
            className="shrink-0 rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--muted)]"
          >
            <X size={18} aria-hidden="true" />
          </button>
        </div>
        <div className="space-y-5 overflow-y-auto px-5 py-4">
          {grupos.map((g) => (
            <section key={g.area} aria-label={g.area}>
              <h3 className="mb-2 text-[13px] font-semibold text-[#2563eb] dark:text-[#93b4ff]">{g.area}</h3>
              <ul className="space-y-2.5">
                {g.itens.map((n) => (
                  <li key={n.titulo}>
                    <p className="text-[14px] font-semibold text-[var(--foreground)]">{n.titulo}</p>
                    <p className="text-[13px] leading-snug text-[var(--muted-foreground)]">{n.texto}</p>
                  </li>
                ))}
              </ul>
            </section>
          ))}
        </div>
      </div>
    </div>
  );
}

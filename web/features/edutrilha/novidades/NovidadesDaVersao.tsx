"use client";

/**
 * fork (EduTrilha): o botão flutuante de novidades (specs/20270102-1340-novidades-da-versao). No computador fica na
 * borda direita, acima da assinatura vertical; no celular, na barra do alto, para não cobrir o texto. A bolinha some
 * depois que a pessoa abre a lista desta versão (guardado no navegador).
 */

import { Sparkles } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { BOTAO_FLUTUANTE } from "../brand/botaoFlutuante";
import { Janela } from "../brand/Janela";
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
        className={`${BOTAO_FLUTUANTE} right-2 md:top-[40%]`}
      >
        <Sparkles size={17} strokeWidth={1.9} aria-hidden="true" />
        {nova ? (
          <span data-testid="novidade-nao-vista" aria-hidden="true" className="absolute -right-0.5 -top-0.5 h-3 w-3 rounded-full border-2 border-white bg-[#f59e0b]" />
        ) : null}
      </button>
      {aberto ? (
        <ListaDeNovidades
          grupos={novidadesPara(publicos)}
          fechar={() => {
            setAberto(false);
            botao.current?.focus();
          }}
        />
      ) : null}
    </>
  );
}

function ListaDeNovidades({ grupos, fechar }: { grupos: GrupoDeNovidades[]; fechar: () => void }) {
  const [ano, mes, dia] = VERSAO.data.split("-");
  return (
    <Janela
      titulo={`Novidades da versão ${VERSAO.numero}`}
      apoio={`${dia}/${mes}/${ano} · o que mudou desde a última versão`}
      fechar={fechar}
    >
      <div className="space-y-5">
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
    </Janela>
  );
}

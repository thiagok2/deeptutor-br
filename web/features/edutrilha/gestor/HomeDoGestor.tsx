"use client";

/**
 * fork (EduTrilha): a home do gestor (specs/20261223-0859-acesso-por-perfil, requisitos 1 a 3).
 * Mostra com quem ele fala (o parceiro da rede, ou o de Alagoas quando a rede não tem um próprio) e o link da rede no
 * Observatório. Para quem também dá aula, a troca "Como gestor / Como professor".
 * Docente, administrador e conta sem resposta do servidor: nada aparece.
 */

import { LinkDasNormas, NormasNaHome } from "../papel/Normas";
import { usePapel } from "../papel/usePapel";
import { definirModoDoGestor, eGestor, type MeuParceiro, type ModoDoGestor } from "./meuParceiro";

export const CONVITE_DO_GESTOR = "Pergunte sobre os indicadores, o financiamento ou as metas da sua rede";

export function TrocaDeModo({ modo }: { modo: ModoDoGestor }) {
  const opcoes: { valor: ModoDoGestor; rotulo: string }[] = [
    { valor: "gestor", rotulo: "Como gestor" },
    { valor: "professor", rotulo: "Como professor" },
  ];
  return (
    <div role="radiogroup" aria-label="Conversar como" className="mx-auto flex w-fit rounded-full border border-[var(--border)] bg-[var(--card)] p-1 text-[13px]">
      {opcoes.map((o) => (
        <button
          key={o.valor}
          type="button"
          role="radio"
          aria-checked={modo === o.valor}
          onClick={() => definirModoDoGestor(o.valor)}
          className={`rounded-full px-3.5 py-1 font-medium transition-colors ${
            modo === o.valor ? "bg-[#2563eb]/12 text-[#1e3a8a] dark:text-[#bfd3ff]" : "text-[var(--muted-foreground)] hover:text-[var(--foreground)]"
          }`}
        >
          {o.rotulo}
        </button>
      ))}
    </div>
  );
}

export function HomeDoGestor({ dados }: { dados: MeuParceiro | null | undefined }) {
  const papel = usePapel();
  if (!eGestor(dados) || !dados) return null;
  if (papel.emNormas) return <NormasNaHome />;
  const { parceiro, padrao } = dados;
  return (
    <>
    <section
      aria-labelledby="home-do-gestor-titulo"
      className="mx-auto mt-3 w-full max-w-[640px] rounded-2xl border border-[var(--border)] bg-[var(--card)] px-5 py-4 text-center shadow-[0_8px_24px_-18px_rgba(30,58,138,0.5)]"
    >
      {parceiro ? (
        <>
          <p className="text-xs font-semibold uppercase tracking-wide text-[#1e3a8a] dark:text-[#93b4ff]">Você conversa com</p>
          <h2 id="home-do-gestor-titulo" className="mt-1 text-lg font-semibold text-[var(--foreground)]">
            {parceiro.nome}
          </h2>
          {padrao && (
            <p className="mt-1.5 text-[13px] text-[var(--muted-foreground)]">
              A sua rede ainda não tem um parceiro próprio; o de Alagoas atende você e compara as redes do estado.
            </p>
          )}
          <p className="mt-1.5 text-[14px] leading-relaxed text-[var(--muted-foreground)]">
            Ideb, Saeb, aprovação, metas e financiamento da {parceiro.rede}, com a fonte de cada número.
            {parceiro.observatorio_url && (
              <>
                {" "}
                <a
                  href={parceiro.observatorio_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="whitespace-nowrap font-medium text-[var(--primary)] hover:underline"
                >
                  Ver a rede no Observatório ↗
                </a>
              </>
            )}
          </p>
        </>
      ) : (
        <>
          <h2 id="home-do-gestor-titulo" className="text-lg font-semibold text-[var(--foreground)]">
            O parceiro do gestor não está disponível agora
          </h2>
          <p className="mt-2 text-[14px] text-[var(--muted-foreground)]">
            Tente entrar de novo daqui a pouco. Enquanto isso, os dados da sua rede estão no{" "}
            <a
              href="https://edutrilha.com.br/observatorio"
              target="_blank"
              rel="noopener noreferrer"
              className="font-medium text-[var(--primary)] hover:underline"
            >
              Observatório ↗
            </a>
            .
          </p>
        </>
      )}
    </section>
    <div className="flex justify-center">
      <LinkDasNormas />
    </div>
    </>
  );
}

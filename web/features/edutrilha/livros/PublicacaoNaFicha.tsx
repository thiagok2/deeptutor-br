"use client";

/**
 * Fork (EduTrilha): a seção "Publicação" do modal da ficha (specs/20261228-0008-livros-publicados, D3). Só o modal do
 * administrador chega aqui. Publicar não chama IA: só libera a leitura para professores e gestores.
 */

import { EyeOff, Send } from "lucide-react";
import { useState } from "react";

import { useVeTudo } from "../SoAdmin";

import { mudarPublicacao, usePublicacao } from "./publicacao";

export function PublicacaoNaFicha({ bookId }: { bookId: string }) {
  const { publicado, falhou } = usePublicacao(bookId);
  const [mudando, setMudando] = useState(false);
  const [erro, setErro] = useState("");

  async function alternar() {
    if (publicado === null) return;
    setMudando(true);
    setErro("");
    try {
      await mudarPublicacao(bookId, !publicado);
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não deu certo agora.");
    } finally {
      setMudando(false);
    }
  }

  return (
    <section data-testid="publicacao-na-ficha" className="mt-4 border-t border-[var(--border)] pt-4">
      <h3 className="mb-2 text-[12.5px] font-medium text-[#3b5590]">Publicação</h3>
      <label className="flex cursor-pointer items-start gap-2.5 text-[12.5px] text-[var(--foreground)]">
        <input
          type="checkbox"
          role="switch"
          checked={Boolean(publicado)}
          disabled={publicado === null || mudando}
          onChange={() => void alternar()}
          className="mt-0.5 h-4 w-4 accent-[#2563eb]"
        />
        <span>
          Publicado para professores e gestores
          <span className="block text-[11.5px] text-[var(--muted-foreground)]">
            {falhou
              ? "Não consegui ler se o livro está publicado."
              : publicado
                ? "Eles leem este livro, sem poder mudar."
                : "Só a equipe vê este livro."}
          </span>
        </span>
      </label>
      {erro ? (
        <p role="alert" className="mt-2 text-[12px] text-[var(--destructive)]">
          {erro}
        </p>
      ) : null}
    </section>
  );
}

/** O botão "Publicar" da barra lateral do livro (só admin): publica ou despublica num clique. */
export function BotaoDePublicar({ bookId }: { bookId: string }) {
  // Quem não é admin nem lê a publicação.
  return useVeTudo() ? <BotaoDoAdmin bookId={bookId} /> : null;
}

function BotaoDoAdmin({ bookId }: { bookId: string }) {
  const { publicado, falhou } = usePublicacao(bookId);
  const [mudando, setMudando] = useState(false);
  const [erro, setErro] = useState("");

  async function alternar() {
    if (publicado === null) return;
    setMudando(true);
    setErro("");
    try {
      await mudarPublicacao(bookId, !publicado);
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não deu certo agora.");
    } finally {
      setMudando(false);
    }
  }

  return (
    <div className="flex flex-col gap-1">
      <button
        type="button"
        data-testid="botao-de-publicar"
        disabled={publicado === null || mudando}
        onClick={() => void alternar()}
        className={`dt-quiet-button h-8 justify-start text-xs font-medium ${publicado ? "text-emerald-700" : ""}`}
      >
        {publicado ? <EyeOff className="h-3.5 w-3.5" aria-hidden="true" /> : <Send className="h-3.5 w-3.5" aria-hidden="true" />}
        {mudando ? "Mudando…" : publicado ? "Publicado · despublicar" : "Publicar para professores"}
      </button>
      {falhou ? <p className="px-1 text-[11px] text-[var(--muted-foreground)]">Não consegui ler a publicação.</p> : null}
      {erro ? (
        <p role="alert" className="px-1 text-[11.5px] leading-snug text-[var(--destructive)]">
          {erro}
        </p>
      ) : null}
    </div>
  );
}

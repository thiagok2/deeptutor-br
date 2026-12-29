"use client";

/**
 * Fork (EduTrilha): a seção "Capa" do modal da ficha (specs/20261228-1625-capa-por-ia, D5, R2). Só o modal do
 * administrador chega aqui; a rota recusa os outros de qualquer forma.
 */

import { ImageIcon, Loader2 } from "lucide-react";
import { useState } from "react";

import { apagarCapa, enderecoDaCapa, gerarCapa, type CapaGerada } from "./capa";

export function CapaNaFicha({
  bookId,
  capa,
  onMudou,
  onOcupado,
}: {
  bookId: string;
  capa: CapaGerada | null;
  onMudou: (capa: CapaGerada | null) => void;
  /** Avisa o modal para não fechar no meio da geração. */
  onOcupado?: (ocupado: boolean) => void;
}) {
  const [fazendo, setFazendo] = useState<"gerar" | "apagar" | null>(null);
  const [erro, setErro] = useState("");
  const [quebrada, setQuebrada] = useState<string | null>(null);
  const endereco = enderecoDaCapa(bookId, capa);
  // Imagem que não carrega (rota fora do ar, arquivo ausente) mostra o ícone, não a imagem quebrada.
  const imagem = endereco && quebrada !== endereco ? endereco : null;

  async function executar(acao: "gerar" | "apagar") {
    setFazendo(acao);
    onOcupado?.(true);
    setErro("");
    try {
      if (acao === "gerar") onMudou(await gerarCapa(bookId));
      else {
        await apagarCapa(bookId);
        onMudou(null);
      }
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não deu certo agora.");
    } finally {
      setFazendo(null);
      onOcupado?.(false);
    }
  }

  return (
    <section data-testid="capa-na-ficha" className="mt-4 border-t border-[var(--border)] pt-4">
      <h3 className="mb-2 text-[12.5px] font-medium text-[#3b5590]">Capa</h3>
      <div className="flex items-start gap-3">
        <div className="flex h-[88px] w-[66px] shrink-0 items-center justify-center overflow-hidden rounded-md border border-[var(--border)] bg-[var(--background)]">
          {fazendo === "gerar" ? (
            <Loader2 className="h-5 w-5 animate-spin text-[#2563eb]" aria-hidden="true" />
          ) : imagem ? (
            <img src={imagem} alt="Capa do livro" onError={() => setQuebrada(imagem)} className="h-full w-full object-cover" />
          ) : (
            <ImageIcon className="h-5 w-5 text-[var(--muted-foreground)]" aria-hidden="true" />
          )}
        </div>
        <div className="flex min-w-0 flex-1 flex-col gap-2">
          <p className="text-[12px] leading-snug text-[var(--muted-foreground)]">
            {fazendo === "gerar"
              ? "Gerando a capa… leva uns 30 segundos."
              : endereco
                ? "Capa gerada por IA. Sem ela, o livro usa a capa desenhada."
                : "Sem capa gerada: o livro usa a capa desenhada. Isso gasta IA (centavos)."}
          </p>
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              disabled={fazendo !== null}
              onClick={() => void executar("gerar")}
              className="rounded-lg border border-[#2563eb]/40 px-2.5 py-1 text-[12.5px] font-medium text-[#1d4ed8] hover:bg-[#2563eb]/10 disabled:opacity-50"
            >
              {endereco ? "Gerar de novo" : "Gerar capa"}
            </button>
            {endereco ? (
              <button
                type="button"
                disabled={fazendo !== null}
                onClick={() => void executar("apagar")}
                className="rounded-lg px-2.5 py-1 text-[12.5px] text-[var(--muted-foreground)] hover:bg-[var(--muted)] hover:text-[var(--destructive)] disabled:opacity-50"
              >
                {fazendo === "apagar" ? "Apagando…" : "Apagar capa"}
              </button>
            ) : null}
          </div>
          {endereco && fazendo === null ? (
            <p className="text-[11px] text-[var(--muted-foreground)]">Gerar de novo também gasta IA (centavos).</p>
          ) : null}
          {erro ? (
            <p role="alert" className="text-[12px] text-[var(--destructive)]">
              {erro}
            </p>
          ) : null}
        </div>
      </div>
    </section>
  );
}

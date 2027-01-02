"use client";

/**
 * Fork (EduTrilha): botão "Ficha do livro" e o modal com os campos da ficha (specs/20261228-1540-vitrine-dos-livros, D4).
 * Só aparece para quem vê tudo (administrador); a rota recusa os outros de qualquer forma.
 */

import { PenLine, X } from "lucide-react";
import { useState, type FormEvent } from "react";

import { useVeTudo } from "../SoAdmin";
import type { CapaGerada } from "./capa";
import { CapaNaFicha } from "./CapaNaFicha";
import { PublicacaoNaFicha } from "./PublicacaoNaFicha";
import { ROTULO_DO_TIPO, salvarFicha, salvarTitulo, type FichaDoLivro } from "./ficha";

const CAMPO =
  "h-9 w-full rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 text-[13.5px] text-[var(--foreground)] focus:border-[#2563eb] focus:outline-none";

export function BotaoDaFicha({
  bookId,
  ficha,
  onSalvo,
  variante = "icone",
  capa,
  onCapa,
  titulo,
}: {
  bookId: string;
  ficha: FichaDoLivro;
  onSalvo: (ficha: FichaDoLivro) => void;
  variante?: "icone" | "texto";
  /** Spec 20261228-1625-capa-por-ia: com `capa` (mesmo null), o modal ganha a seção da capa. */
  capa?: CapaGerada | null;
  onCapa?: (capa: CapaGerada | null) => void;
  /** Com `titulo`, o modal ganha o campo do título do livro. */
  titulo?: string;
}) {
  const admin = useVeTudo();
  const [aberta, setAberta] = useState(false);
  if (!admin) return null;
  return (
    <>
      {variante === "icone" ? (
        <button
          type="button"
          onClick={() => setAberta(true)}
          aria-label="Ficha do livro"
          title="Ficha do livro"
          className="rounded-lg p-1.5 text-[#64748b] transition hover:bg-[#2563eb]/10 hover:text-[#1e3a8a]"
        >
          <PenLine size={15} aria-hidden="true" />
        </button>
      ) : (
        <button
          type="button"
          onClick={() => setAberta(true)}
          className="dt-quiet-button h-8 justify-start text-xs font-medium"
        >
          <PenLine className="h-3.5 w-3.5" aria-hidden="true" />
          Ficha do livro
        </button>
      )}
      {aberta ? (
        <ModalDaFicha
          bookId={bookId}
          ficha={ficha}
          capa={capa}
          onCapa={onCapa}
          titulo={titulo}
          fechar={() => setAberta(false)}
          onSalvo={(nova) => {
            onSalvo(nova);
            setAberta(false);
          }}
        />
      ) : null}
    </>
  );
}

function ModalDaFicha({
  bookId,
  ficha,
  fechar,
  onSalvo,
  capa,
  onCapa,
  titulo,
}: {
  bookId: string;
  ficha: FichaDoLivro;
  titulo?: string;
  capa?: CapaGerada | null;
  onCapa?: (capa: CapaGerada | null) => void;
  fechar: () => void;
  onSalvo: (ficha: FichaDoLivro) => void;
}) {
  const [campos, setCampos] = useState<FichaDoLivro>(ficha);
  const [novoTitulo, setNovoTitulo] = useState(titulo ?? "");
  const [salvando, setSalvando] = useState(false);
  const [erro, setErro] = useState("");
  const [gerandoCapa, setGerandoCapa] = useState(false);
  const ocupado = salvando || gerandoCapa;
  const mudar = (nome: keyof FichaDoLivro) => (valor: string) =>
    setCampos((atual) => ({ ...atual, [nome]: valor || undefined }));

  async function enviar(evento: FormEvent) {
    evento.preventDefault();
    setSalvando(true);
    setErro("");
    try {
      if (titulo !== undefined && novoTitulo.trim() !== titulo.trim()) await salvarTitulo(bookId, novoTitulo);
      onSalvo(await salvarFicha(bookId, campos));
    } catch (e) {
      setErro(e instanceof Error ? e.message : "Não consegui salvar a ficha agora.");
    } finally {
      setSalvando(false);
    }
  }

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[var(--overlay)] px-4"
      role="dialog"
      aria-modal="true"
      aria-label="Ficha do livro"
      onClick={() => {
        if (!ocupado) fechar();
      }}
    >
      <form
        onSubmit={enviar}
        onClick={(e) => e.stopPropagation()}
        className="max-h-[92vh] w-full max-w-md overflow-y-auto rounded-2xl border border-[#dbe6fb] bg-[var(--card)] p-5 text-left shadow-xl"
      >
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-base font-semibold text-[#1e3a8a]">Ficha do livro</h2>
          <button
            type="button"
            onClick={fechar}
            disabled={ocupado}
            aria-label="Fechar"
            className="rounded-md p-1 text-[var(--muted-foreground)] hover:bg-[var(--background)] disabled:opacity-40"
          >
            <X size={16} />
          </button>
        </div>
        <div className="grid gap-3 text-[12.5px] font-medium text-[#3b5590]">
          {titulo !== undefined ? (
            <label className="grid gap-1">
              Título
              <textarea
                className={`${CAMPO} h-auto min-h-[60px] resize-y py-2 leading-snug`}
                value={novoTitulo}
                maxLength={200}
                rows={2}
                onChange={(e) => setNovoTitulo(e.target.value)}
              />
            </label>
          ) : null}
          <label className="grid gap-1">
            Autor
            <input className={CAMPO} value={campos.autor ?? ""} maxLength={160} placeholder="Nome de quem escreveu" onChange={(e) => mudar("autor")(e.target.value)} />
          </label>
          <label className="grid gap-1">
            Revisão
            <input className={CAMPO} value={campos.revisor ?? ""} maxLength={160} placeholder="Nomes separados por vírgula" onChange={(e) => mudar("revisor")(e.target.value)} />
          </label>
          <div className="grid grid-cols-[1.4fr_1fr_1fr] gap-2">
            <label className="grid gap-1">
              Tipo
              <select className={CAMPO} value={campos.tipo ?? ""} onChange={(e) => mudar("tipo")(e.target.value)}>
                <option value="">—</option>
                {(Object.keys(ROTULO_DO_TIPO) as (keyof typeof ROTULO_DO_TIPO)[]).map((tipo) => (
                  <option key={tipo} value={tipo}>
                    {ROTULO_DO_TIPO[tipo]}
                  </option>
                ))}
              </select>
            </label>
            <label className="grid gap-1">
              Componente
              <select className={CAMPO} value={campos.componente ?? ""} onChange={(e) => mudar("componente")(e.target.value)}>
                <option value="">—</option>
                <option value="LP">LP</option>
                <option value="MT">MT</option>
              </select>
            </label>
            <label className="grid gap-1">
              Ano
              <input className={CAMPO} value={campos.ano ?? ""} maxLength={12} placeholder="9º" onChange={(e) => mudar("ano")(e.target.value)} />
            </label>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <label className="grid gap-1">
              Edição
              <input className={CAMPO} value={campos.edicao ?? ""} maxLength={20} placeholder="1ª" onChange={(e) => mudar("edicao")(e.target.value)} />
            </label>
            <label className="grid gap-1">
              Lançamento
              <input type="date" className={CAMPO} value={campos.lancamento ?? ""} onChange={(e) => mudar("lancamento")(e.target.value)} />
            </label>
          </div>
          <label className="grid gap-1">
            Palavras-chave
            <input className={CAMPO} value={campos.palavras_chave ?? ""} maxLength={300} placeholder="Separadas por vírgula" onChange={(e) => mudar("palavras_chave")(e.target.value)} />
          </label>
        </div>
        {capa !== undefined ? (
          <CapaNaFicha bookId={bookId} capa={capa} onMudou={(nova) => onCapa?.(nova)} onOcupado={setGerandoCapa} />
        ) : null}
        {/* Spec 20261228-0008-livros-publicados (D3): publicar para professores e gestores. */}
        <PublicacaoNaFicha bookId={bookId} />
        {erro ? (
          <p role="alert" className="mt-3 text-[12.5px] text-[var(--destructive)]">
            {erro}
          </p>
        ) : null}
        <div className="mt-5 flex justify-end gap-2">
          <button type="button" onClick={fechar} disabled={ocupado} className="rounded-lg px-3 py-1.5 text-[13px] text-[var(--muted-foreground)] hover:bg-[var(--muted)]">
            Cancelar
          </button>
          <button type="submit" disabled={salvando} className="rounded-lg bg-[#2563eb] px-3 py-1.5 text-[13px] font-semibold text-white hover:bg-[#1d4ed8] disabled:opacity-60">
            {salvando ? "Salvando…" : "Salvar"}
          </button>
        </div>
      </form>
    </div>
  );
}

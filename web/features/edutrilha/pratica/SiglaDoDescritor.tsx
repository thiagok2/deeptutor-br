"use client";

/**
 * fork (EduTrilha): a sigla do descritor com um tooltip da descrição (spec 20261227-1608, R5). Vale onde a sigla
 * aparece sozinha, sem o modal do `<Descritor>`: aparece ao passar o mouse ou ao focar pelo teclado.
 *
 * - Com `descricao`, usa esse texto (é o caso do aluno: o servidor manda a descrição junto com a questão).
 * - Sem ela, e com `componente`, busca pelas descrições do professor (`useDescritor`, uma busca por componente).
 *   Só use assim em tela do professor.
 */

import { useId } from "react";

import { useDescritor } from "./Descritor";

export function SiglaDoDescritor({
  codigo,
  componente,
  descricao,
  className = "",
}: {
  codigo: string;
  componente?: string;
  descricao?: string;
  className?: string;
}) {
  if (descricao !== undefined || !componente)
    return <ComTooltip codigo={codigo} texto={descricao ?? ""} className={className} />;
  return <DoProfessor codigo={codigo} componente={componente} className={className} />;
}

function DoProfessor({ codigo, componente, className }: { codigo: string; componente: string; className: string }) {
  const info = useDescritor(componente, codigo);
  const texto = info === "carregando" ? "" : (info?.descricao ?? "");
  return <ComTooltip codigo={codigo} texto={texto} className={className} />;
}

function ComTooltip({ codigo, texto, className }: { codigo: string; texto: string; className: string }) {
  const id = useId();
  if (!texto) return <span className={className}>{codigo}</span>;
  return (
    <span className={`group relative inline-block ${className}`}>
      <span
        tabIndex={0}
        aria-describedby={id}
        className="cursor-help underline decoration-dotted decoration-1 underline-offset-2 outline-none focus-visible:rounded focus-visible:ring-2 focus-visible:ring-[#2563eb]/40"
      >
        {codigo}
      </span>
      <span
        id={id}
        role="tooltip"
        className="pointer-events-none invisible absolute bottom-full left-1/2 z-50 mb-1.5 w-max max-w-[18rem] -translate-x-1/2 rounded-lg bg-slate-900 px-2.5 py-1.5 text-left text-[12px] font-normal leading-snug text-white opacity-0 shadow-lg transition-opacity group-focus-within:visible group-focus-within:opacity-100 group-hover:visible group-hover:opacity-100"
      >
        {texto}
      </span>
    </span>
  );
}

/** Uma `<option>` de descritor com a descrição no `title` (o `<select>` não aceita tooltip próprio). Só do professor. */
export function OpcaoDoDescritor({ codigo, componente, children }: { codigo: string; componente: string; children: React.ReactNode }) {
  const info = useDescritor(componente, codigo);
  const texto = info === "carregando" ? undefined : info?.descricao || undefined;
  return (
    <option value={codigo} title={texto}>
      {children}
    </option>
  );
}

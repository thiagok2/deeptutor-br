/**
 * fork (EduTrilha): o cabeçalho de página do padrão único (specs/20261231-1253-ajustes-de-layout-e-ux, D3).
 *
 * Título grande (`<h1>`), etiquetas pequenas na mesma linha (rede, período) e ações à direita. No celular, as
 * etiquetas descem para a linha de baixo quando não cabem.
 */
import type { ReactNode } from "react";

import { ETIQUETA, ETIQUETA_SUAVE, TITULO_DA_PAGINA } from "./tela";

export function CabecalhoDaPagina({
  titulo,
  etiquetas,
  acoes,
}: {
  titulo: ReactNode;
  etiquetas?: ReactNode;
  acoes?: ReactNode;
}) {
  return (
    <header className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
      <h1 className={TITULO_DA_PAGINA}>{titulo}</h1>
      {etiquetas ? <div className="flex flex-wrap items-center gap-1.5">{etiquetas}</div> : null}
      {acoes ? <div className="ml-auto flex items-center gap-2">{acoes}</div> : null}
    </header>
  );
}

/** Uma etiqueta do cabeçalho; `destaque` para a principal (a rede), as outras ficam mais apagadas. */
export function Etiqueta({ children, icone, destaque = false }: { children: ReactNode; icone?: ReactNode; destaque?: boolean }) {
  return (
    <span className={destaque ? ETIQUETA : ETIQUETA_SUAVE}>
      {icone}
      {children}
    </span>
  );
}

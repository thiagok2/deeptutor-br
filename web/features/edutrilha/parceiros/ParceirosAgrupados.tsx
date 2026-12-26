"use client";

/**
 * Parceiros do seletor em dois blocos, "Professor" e "Gestor da rede"
 * (spec 20261226-1738, D4). Com um só grupo, nenhum título aparece.
 */
import { Fragment, type ReactNode } from "react";
import { useTranslation } from "react-i18next";

import { grupoDoParceiro, type GrupoDoParceiro } from "./nome";

export const TITULO_DO_GRUPO: Record<GrupoDoParceiro, string> = {
  professor: "Teacher partners",
  gestor: "Network manager partners",
};

const ORDEM: GrupoDoParceiro[] = ["professor", "gestor"];

export function separarPorGrupo<T extends { name: string }>(itens: T[]) {
  return ORDEM.map((grupo) => ({
    grupo,
    itens: itens.filter((item) => grupoDoParceiro(item) === grupo),
  })).filter((bloco) => bloco.itens.length > 0);
}

export function ParceirosAgrupados<T extends { name: string; partner_id: string }>({
  itens,
  linha,
}: {
  itens: T[];
  linha: (item: T) => ReactNode;
}) {
  const { t } = useTranslation();
  const blocos = separarPorGrupo(itens);
  const comTitulo = blocos.length > 1;
  return (
    <>
      {blocos.map((bloco) => (
        <Fragment key={bloco.grupo}>
          {comTitulo ? (
            <div className="dt-tray-section" aria-hidden>
              <span>{t(TITULO_DO_GRUPO[bloco.grupo])}</span>
            </div>
          ) : null}
          {bloco.itens.map((item) => (
            <Fragment key={item.partner_id}>{linha(item)}</Fragment>
          ))}
        </Fragment>
      ))}
    </>
  );
}

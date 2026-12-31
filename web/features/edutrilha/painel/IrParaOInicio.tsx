"use client";

/**
 * fork (EduTrilha): a página `/inicio` (specs/20261231-1253-ajustes-de-layout-e-ux, D1).
 *
 * O endereço raiz (`/`) vem para cá (`next.config.js`), e daqui cada conta vai ao seu início: o painel do perfil, ou o
 * chat para a conta sem perfil. Enquanto o status não chega, mostra o carregamento, sem passar pelo chat.
 */

import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { CarregandoPagina } from "../brand/CarregandoPagina";
import { useInicioDecidido } from "./inicio";

export function IrParaOInicio() {
  const router = useRouter();
  const inicio = useInicioDecidido();
  useEffect(() => {
    if (inicio) router.replace(inicio);
  }, [inicio, router]);
  return <CarregandoPagina />;
}

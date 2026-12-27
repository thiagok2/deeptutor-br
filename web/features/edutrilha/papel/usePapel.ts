"use client";

/**
 * fork (EduTrilha): o papel da tela num lugar só (spec 20261226-1810, D8). Quem é a pessoa nesta tela e o que ela vê:
 * a home do gestor, a troca de modo, as turmas, o link das normas. O servidor decide (`/meu-parceiro`, campo `papel`);
 * aqui só se junta isso ao modo escolhido na tela.
 *
 * | Papel                         | Home                       | Turmas                         | Normas da rede |
 * |-------------------------------|----------------------------|--------------------------------|----------------|
 * | Docente                       | a do professor             | as suas                        | se a rede tem  |
 * | Gestor (e admin como gestor)  | a do gestor                | no modo professor, as que alcança | se a rede tem |
 * | Administrador                 | a de sempre (nada aqui)    | —                              | —              |
 */

import { useListaGuiada } from "../useListaGuiada";
import { eGestor, useMeuParceiro, useModoDoGestor, type ModoDoGestor } from "../gestor/meuParceiro";

export interface PapelNaTela {
  /** `/meu-parceiro` ainda não respondeu. */
  carregando: boolean;
  docente: boolean;
  gestor: boolean;
  /** O administrador usando o papel de gestor de uma rede. */
  comoRede: boolean;
  podeModoProfessor: boolean;
  modo: ModoDoGestor;
  /** Gestor no modo professor: escola → turma → estação. */
  modoProfessor: boolean;
  /** A home mostra o parceiro do gestor. */
  homeDeGestor: boolean;
  /** A rede tem parceiro de normas: o link aparece. */
  normas: boolean;
  /** A conversa é com o parceiro de normas. */
  emNormas: boolean;
}

export function usePapel(): PapelNaTela {
  const meu = useMeuParceiro();
  const lista = useListaGuiada();
  const modo = useModoDoGestor();
  const papel = meu?.papel;
  // Sem o papel do servidor (servidor antigo, ou `/meu-parceiro` fora), vale o perfil do status: o docente vê as turmas.
  const docente = papel ? papel.tipo === "docente" : Boolean(lista?.contexto) && !eGestor(meu);
  const gestor = eGestor(meu);
  const podeModoProfessor = gestor && Boolean(papel?.pode_modo_professor ?? meu?.alcanca_turmas ?? meu?.da_aula);
  const normas = Boolean(papel?.normas);
  const emNormas = normas && modo === "normas";
  const modoProfessor = podeModoProfessor && modo === "professor";
  return {
    carregando: meu === undefined,
    docente,
    gestor,
    comoRede: Boolean(papel?.como_rede),
    podeModoProfessor,
    modo,
    modoProfessor,
    homeDeGestor: gestor && !modoProfessor,
    normas,
    emNormas,
  };
}

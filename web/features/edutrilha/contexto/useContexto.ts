"use client";

import { useEffect, useMemo, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { useFicha, type FichaDados, type FichaEscola, type FichaTurma } from "../identidade/useFicha";
import { usePapel } from "../papel/usePapel";
import { estacoesDaTurma, type EstacaoDaTurma, type ResumoDaEstacao } from "./modelo";
import { useSelecao } from "./selecao";

export interface ContextoDaTela {
  /** Só o perfil Docente (e a prévia do administrador) vê o recurso; sem turmas, também não. */
  ativo: boolean;
  /** Gestor no modo professor (spec 20261226-1810): mostra "Voltar ao início". */
  gestor: boolean;
  /** Escolas com turma, quando há mais de uma (o passo da escola, para gestor e docente); senão vazio. */
  escolas: FichaEscola[];
  escola: FichaEscola | null;
  /** Quantas turmas cada escola tem no alcance (para o passo da escola). */
  turmasPorEscola: Map<string, number>;
  /** As turmas do passo atual (as da escola escolhida, quando há o passo da escola). */
  turmas: FichaTurma[];
  turma: FichaTurma | null;
  estacoes: EstacaoDaTurma[];
  estacao: EstacaoDaTurma | null;
  /** Turma sem estação (spec 20261227-1700, D3): o componente escolhido ("MT", "LP"), ou null. */
  componente: string | null;
  /** A ficha é a cópia de reserva (o banco não respondeu). */
  reserva: boolean;
}

let pedidoDoAlcance: Promise<FichaDados | null> | null = null;

/** As turmas que o gestor alcança (escola ou rede), lidas uma vez por sessão; `undefined` enquanto carrega. */
function useTurmasDoAlcance(ligado: boolean): FichaDados | null | undefined {
  const [dados, setDados] = useState<FichaDados | null | undefined>(undefined);
  useEffect(() => {
    if (!ligado) return;
    let vivo = true;
    pedidoDoAlcance ??= apiFetch(apiUrl("/api/edutrilha/contexto/turmas"), { skipAuthRedirect: true })
      .then((r) => (r.ok ? (r.json() as Promise<{ ficha: FichaDados | null }>) : { ficha: null }))
      .then((corpo) => corpo.ficha ?? null)
      .catch(() => null)
      .then((ficha) => {
        if (ficha === null) pedidoDoAlcance = null; // tenta de novo na próxima abertura
        return ficha;
      });
    void pedidoDoAlcance.then((ficha) => {
      if (vivo) setDados(ficha);
    });
    return () => {
      vivo = false;
    };
  }, [ligado]);
  return ligado ? dados : undefined;
}

export function useContextoDaTela(): ContextoDaTela {
  const papel = usePapel();
  // O docente sempre; o gestor que alcança turmas (escola ou rede), no modo professor (spec 20261226-1810, D8).
  // Na conversa com o parceiro de normas, nada de turma.
  const docente = papel.docente && !papel.emNormas;
  const gestor = papel.modoProfessor;
  const dados = useFicha(undefined, docente);
  const alcance = useTurmasDoAlcance(gestor);
  const selecao = useSelecao();
  return useMemo(() => {
    const ficha = docente ? dados?.ficha : gestor ? alcance : null;
    const todas = ficha?.turmas ?? [];
    const turmasPorEscola = new Map<string, number>();
    for (const t of todas) turmasPorEscola.set(t.escola_id, (turmasPorEscola.get(t.escola_id) ?? 0) + 1);
    const escolasComTurma = (ficha?.escolas ?? []).filter((e) => turmasPorEscola.has(e.id));
    // Com turmas em mais de uma escola, escolhe-se a escola antes (gestor e docente).
    const escolas = escolasComTurma.length > 1 ? escolasComTurma : [];
    const escola = escolas.find((e) => e.id === selecao.escolaId) ?? null;
    const turmas = escolas.length && escola ? todas.filter((t) => t.escola_id === escola.id) : escolas.length ? [] : todas;
    const turma = todas.find((t) => t.id === selecao.turmaId) ?? null;
    const estacoes = turma ? estacoesDaTurma(turma) : [];
    const estacao =
      estacoes.find((e) => e.componente === selecao.componente && e.faixa === selecao.faixa) ?? null;
    // Turma sem estação (spec 20261227-1700, D3): vale só o componente.
    const componente = turma && estacoes.length === 0 && selecao.componente && !selecao.faixa ? selecao.componente : null;
    return {
      ativo: (docente || gestor) && todas.length > 0,
      gestor,
      escolas,
      escola,
      turmasPorEscola,
      turmas,
      turma,
      estacoes,
      estacao,
      componente,
      reserva: ficha?.atual === false,
    };
  }, [docente, gestor, dados, alcance, selecao]);
}

/** Só para testes. */
export function __reiniciarAlcance(): void {
  pedidoDoAlcance = null;
}

/** Resumo do grupo da estação selecionada (descritores mais frágeis). Só busca com estação. */
export function useResumoDaEstacao(turmaId?: string, componente?: string, faixa?: string): ResumoDaEstacao | null {
  const [resumo, setResumo] = useState<{ chave: string; dados: ResumoDaEstacao } | null>(null);
  const chave = turmaId && componente && faixa ? `${turmaId}|${componente}|${faixa}` : "";
  useEffect(() => {
    if (!chave) return;
    let vivo = true;
    const q = new URLSearchParams({ turma_id: turmaId!, componente: componente!, faixa: faixa! });
    (async () => {
      try {
        const r = await apiFetch(apiUrl(`/api/edutrilha/contexto/estacao?${q}`), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as ResumoDaEstacao) : { disponivel: false };
        if (vivo) setResumo({ chave, dados: corpo });
      } catch {
        if (vivo) setResumo({ chave, dados: { disponivel: false } });
      }
    })();
    return () => {
      vivo = false;
    };
  }, [chave, turmaId, componente, faixa]);
  return chave && resumo?.chave === chave && resumo.dados.disponivel ? resumo.dados : null;
}

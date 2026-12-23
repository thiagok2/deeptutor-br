"use client";

import { useEffect, useMemo, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { eGestor, useMeuParceiro, useModoDoGestor } from "../gestor/meuParceiro";
import { useFicha, type FichaTurma } from "../identidade/useFicha";
import { useListaGuiada } from "../useListaGuiada";
import { estacoesDaTurma, type EstacaoDaTurma, type ResumoDaEstacao } from "./modelo";
import { useSelecao } from "./selecao";

export interface ContextoDaTela {
  /** Só o perfil Docente (e a prévia do administrador) vê o recurso; sem turmas, também não. */
  ativo: boolean;
  turmas: FichaTurma[];
  turma: FichaTurma | null;
  estacoes: EstacaoDaTurma[];
  estacao: EstacaoDaTurma | null;
  /** A ficha é a cópia de reserva (o banco não respondeu). */
  reserva: boolean;
}

export function useContextoDaTela(): ContextoDaTela {
  const lista = useListaGuiada();
  const meu = useMeuParceiro();
  const modo = useModoDoGestor();
  // O docente sempre; o gestor que dá aula, no modo professor (spec 20261223-0859-acesso-por-perfil, D2).
  const permitido = Boolean(lista?.contexto) || (eGestor(meu) && Boolean(meu?.da_aula) && modo === "professor");
  const dados = useFicha(undefined, permitido);
  const selecao = useSelecao();
  return useMemo(() => {
    const turmas = permitido ? (dados?.ficha?.turmas ?? []) : [];
    const turma = turmas.find((t) => t.id === selecao.turmaId) ?? null;
    const estacoes = turma ? estacoesDaTurma(turma) : [];
    const estacao =
      estacoes.find((e) => e.componente === selecao.componente && e.faixa === selecao.faixa) ?? null;
    return { ativo: permitido && turmas.length > 0, turmas, turma, estacoes, estacao, reserva: dados?.ficha?.atual === false };
  }, [permitido, dados, selecao]);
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

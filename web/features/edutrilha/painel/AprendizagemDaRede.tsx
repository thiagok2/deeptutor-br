"use client";

/**
 * fork (EduTrilha): como estão os alunos da rede ou da escola, no Painel do gestor
 * (specs/20270102-1500-indicadores-do-gestor). Diagnóstico por ano e componente, e a próxima meta do Ideb.
 * Só totais. Sem dados do servidor, não aparece nada.
 */

import { rotuloComponente } from "../contexto/modelo";
import {
  DETALHE_DO_QUADRO,
  EXPLICACAO,
  GRADE_DE_2,
  GRADE_DE_NUMEROS_4,
  NUMERO_DO_QUADRO,
  QUADRO_DO_NUMERO,
  ROTULO_DO_QUADRO,
  TITULO_DA_SECAO,
} from "../brand/tela";

export interface ItemDoDiagnostico {
  ano: string;
  componente: string;
  rodada: string;
  alunos: number;
  adequado_pct: number;
  insuficiente: number;
  adequado_pct_inicial: number | null;
}
export interface EscolaNaMeta {
  escola: string;
  ideb: number;
  meta: number;
  falta: number;
  /** A página da escola no Observatório. */
  link?: string | null;
}
export interface MetaDaEtapa {
  etapa: string;
  edicao: number;
  meta_edicao: number;
  escolas: number;
  na_meta: number;
  perto: number;
  distantes: EscolaNaMeta[];
  unica: EscolaNaMeta | null;
}
export interface DadosDaAprendizagem {
  diagnostico: { ano_letivo: number; demonstracao: boolean; itens: ItemDoDiagnostico[] } | null;
  metas: MetaDaEtapa[];
}

const ETAPAS: Record<string, string> = { ANOS_INICIAIS: "Anos iniciais", ANOS_FINAIS: "Anos finais", ENSINO_MEDIO: "Ensino médio" };
const LINK = "font-medium text-[#1d4ed8] hover:underline dark:text-[#bfd3ff]";
const nota = (v: number) => v.toLocaleString("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });
const alunos = (n: number) => `${n.toLocaleString("pt-BR")} ${n === 1 ? "aluno" : "alunos"}`;

/** "+20 pontos desde o começo do ano", ou vazio quando só há uma rodada. */
export function mudanca(item: ItemDoDiagnostico): string {
  if (item.adequado_pct_inicial === null) return "";
  const d = item.adequado_pct - item.adequado_pct_inicial;
  if (d === 0) return "igual ao começo do ano";
  return `${d > 0 ? "+" : "−"}${Math.abs(d)} ${Math.abs(d) === 1 ? "ponto" : "pontos"} desde o começo do ano`;
}

function QuadroDoDiagnostico({ item }: { item: ItemDoDiagnostico }) {
  const rotulo = `${rotuloComponente(item.componente)} · ${item.ano}`;
  const variacao = mudanca(item);
  const caiu = item.adequado_pct_inicial !== null && item.adequado_pct < item.adequado_pct_inicial;
  return (
    <section aria-label={rotulo} className={QUADRO_DO_NUMERO}>
      <span className={ROTULO_DO_QUADRO}>{rotulo}</span>
      <span className={NUMERO_DO_QUADRO}>{item.adequado_pct}%</span>
      <span aria-hidden="true" className="h-1.5 w-full overflow-hidden rounded-full bg-[#dbe7fd] dark:bg-[#1e3a8a]/40">
        <span className="block h-full rounded-full bg-[#2563eb]" style={{ width: `${item.adequado_pct}%` }} />
      </span>
      {variacao ? (
        <span
          className={`text-[12.5px] font-semibold ${caiu ? "text-amber-700 dark:text-amber-300" : "text-[#1d4ed8] dark:text-[#bfd3ff]"}`}
        >
          {variacao}
        </span>
      ) : null}
      <span className={DETALHE_DO_QUADRO}>
        {item.insuficiente > 0 ? `${alunos(item.insuficiente)} de ${item.alunos.toLocaleString("pt-BR")} ainda no Insuficiente` : "Nenhum aluno no Insuficiente"}
      </span>
    </section>
  );
}

function QuadroDaMeta({ meta }: { meta: MetaDaEtapa }) {
  const etapa = ETAPAS[meta.etapa] ?? meta.etapa;
  const u = meta.unica;
  return (
    <section aria-label={`Ideb dos ${etapa.toLowerCase()}`} className={QUADRO_DO_NUMERO}>
      <span className={ROTULO_DO_QUADRO}>{etapa}</span>
      {u ? (
        <>
          <span className={NUMERO_DO_QUADRO}>{nota(u.ideb)}</span>
          <span className={DETALHE_DO_QUADRO}>
            Ideb {meta.edicao}. Meta de {meta.meta_edicao}: {nota(u.meta)}
            {u.falta > 0 ? `; faltam ${nota(u.falta)}.` : "; já alcançada."}
          </span>
          {u.link ? (
            <a href={u.link} target="_blank" rel="noopener noreferrer" className={`self-start text-[12.5px] ${LINK}`}>
              Ver a escola no Observatório ↗
            </a>
          ) : null}
        </>
      ) : (
        <>
          <span className={NUMERO_DO_QUADRO}>
            {meta.na_meta} de {meta.escolas}
          </span>
          <span className={DETALHE_DO_QUADRO}>
            escolas já têm o Ideb da meta de {meta.meta_edicao}
            {meta.perto > 0 ? `; outras ${meta.perto} estão a até 0,3 ponto` : ""}.
          </span>
          {meta.distantes.length ? (
            <div className="mt-1.5 border-t border-[#dbe6fb] pt-2 text-[12.5px] dark:border-[#1e3a8a]/40">
              <p className="font-semibold">Mais longe da meta</p>
              <ul className="mt-1 space-y-1">
                {meta.distantes.map((e) => (
                  <li key={e.escola} className="flex items-baseline justify-between gap-3">
                    {e.link ? (
                      <a href={e.link} target="_blank" rel="noopener noreferrer" title="Ver no Observatório" className={`min-w-0 ${LINK}`}>
                        {e.escola} ↗
                      </a>
                    ) : (
                      <span className="min-w-0 text-[var(--foreground)]">{e.escola}</span>
                    )}
                    <span className="shrink-0 tabular-nums text-[var(--muted-foreground)]">
                      {nota(e.ideb)} → {nota(e.meta)}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
        </>
      )}
    </section>
  );
}

export function AprendizagemDaRede({ dados }: { dados: DadosDaAprendizagem | null | undefined }) {
  if (!dados) return null;
  const d = dados.diagnostico;
  const rodadas = d ? [...new Set(d.itens.map((i) => i.rodada).filter(Boolean))] : [];
  return (
    <>
      {d && d.itens.length ? (
        <section aria-label="Aprendizagem dos alunos" className="mt-5">
          <h2 className={TITULO_DA_SECAO}>Aprendizagem dos alunos</h2>
          <p className={`mt-0.5 ${EXPLICACAO}`}>
            Alunos em Proficiente ou Avançado no diagnóstico de {d.ano_letivo}
            {rodadas.length === 1 ? ` (${rodadas[0]})` : ""}.
            {d.demonstracao ? <strong className="font-semibold text-amber-700 dark:text-amber-300"> Dados de demonstração.</strong> : null}
          </p>
          <div className={`mt-2 ${GRADE_DE_NUMEROS_4}`}>
            {d.itens.map((i) => (
              <QuadroDoDiagnostico key={`${i.ano}-${i.componente}`} item={i} />
            ))}
          </div>
        </section>
      ) : null}
      {dados.metas.length ? (
        <section aria-label="Caminho até a meta do Ideb" className="mt-5">
          <h2 className={TITULO_DA_SECAO}>Caminho até a meta do Ideb</h2>
          <p className={`mt-0.5 ${EXPLICACAO}`}>
            Ideb de {Math.max(...dados.metas.map((m) => m.edicao))} (Inep) e a próxima meta, estimada pelo Observatório EduTrilha.
          </p>
          <div className={`mt-2 ${GRADE_DE_2}`}>
            {dados.metas.map((m) => (
              <QuadroDaMeta key={m.etapa} meta={m} />
            ))}
          </div>
        </section>
      ) : null}
    </>
  );
}

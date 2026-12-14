"use client";

import { CarregandoPagina } from "@/features/edutrilha/brand/CarregandoPagina";
import { PAINEL_DA_PAGINA } from "@/features/edutrilha/brand/painel";
import Link from "next/link";

import { anoPorExtenso } from "../contexto/modelo";
import { ROTULO_PERFIL, useFicha, type FichaTurma } from "./useFicha";

const ETAPA: Record<string, string> = {
  EDUCACAO_INFANTIL: "Educação Infantil",
  FUNDAMENTAL_I: "Ensino Fundamental I",
  FUNDAMENTAL_II: "Ensino Fundamental II",
  MEDIO: "Ensino Médio",
};

/** A base guarda só o código do componente; o nome por extenso vem daqui. */
const COMPONENTE: Record<string, string> = { LP: "Língua Portuguesa", MT: "Matemática" };

function Turma({ turma }: { turma: FichaTurma }) {
  const etapa = ETAPA[turma.etapa] ?? turma.etapa;
  return (
    <li className="rounded-lg border border-[var(--border)] p-3">
      <div className="text-[13.5px] font-medium">{turma.nome}</div>
      <div className="text-[12px] text-[var(--muted-foreground)]">
        {[etapa, anoPorExtenso(turma.ano)].filter(Boolean).join(" · ")}
      </div>
      {turma.faixas.length > 0 ? (
        <ul className="mt-2 flex flex-wrap gap-1.5">
          {turma.faixas.map((f) => (
            <li
              key={`${f.componente}-${f.faixa}`}
              className="rounded-full bg-[var(--muted)] px-2 py-0.5 text-[11.5px]"
              title="Estação em que os alunos estão agora"
            >
              {COMPONENTE[f.componente] ?? f.componente} · {f.nome || f.faixa} · {f.quantidade} {f.quantidade === 1 ? "aluno" : "alunos"}
            </li>
          ))}
        </ul>
      ) : null}
    </li>
  );
}

/**
 * Página-resumo da Ficha. Sem `userId` é a própria; com `userId`, a de um professor
 * (administrador e gestor de rede; o servidor decide). Nada de dado de aluno além da contagem.
 */
export function FichaPage({ userId }: { userId?: string }) {
  const dados = useFicha(userId);
  const voltar = userId ? (
    <Link href="/professores" className="text-[12.5px] text-[var(--muted-foreground)] underline">
      ← Professores
    </Link>
  ) : null;

  if (dados === undefined) return <CarregandoPagina />;
  if (dados === null)
    return (
      <div className="mx-auto max-w-2xl px-6 py-10 text-[13px]">
        {voltar}
        <p className="mt-3">Não consegui abrir este resumo agora (ou você não tem permissão).</p>
      </div>
    );

  const { conta, ficha } = dados;
  const perfil = conta.perfil ? (ROTULO_PERFIL[conta.perfil] ?? conta.perfil) : "";
  return (
    <div className="h-full overflow-y-auto"><div className={`mx-auto max-w-2xl ${PAINEL_DA_PAGINA}`}>
      {voltar}
      <h1 className="mt-2 text-lg font-semibold">{ficha?.nome || conta.nome}</h1>
      <p className="text-[13px] text-[var(--muted-foreground)]">
        {[perfil, ficha?.cargo, ficha?.especialidade].filter(Boolean).join(" · ")}
      </p>
      {!dados.integracao ? (
        <p className="mt-6 text-[13px]">Esta conta não está vinculada ao EduTrilha.</p>
      ) : !ficha ? (
        <p className="mt-6 rounded-md bg-amber-500/10 p-3 text-[13px]">
          Os dados do EduTrilha não estão disponíveis agora. Tente de novo em alguns minutos.
        </p>
      ) : (
        <>
          {!ficha.atual ? (
            <p className="mt-4 rounded-md bg-amber-500/10 p-3 text-[12.5px]">
              Mostrando a última leitura guardada; o EduTrilha não respondeu agora.
            </p>
          ) : null}
          <h2 className="mt-6 text-[13px] font-semibold uppercase text-[var(--muted-foreground)]">Escolas e turmas</h2>
          {ficha.escolas.length === 0 ? (
            <p className="mt-2 text-[13px] text-[var(--muted-foreground)]">Nenhuma escola vinculada.</p>
          ) : null}
          {ficha.escolas.map((e) => {
            const turmas = ficha.turmas.filter((t) => t.escola_id === e.id);
            return (
              <section key={e.id} className="mt-4">
                <h3 className="text-[14px] font-medium">
                  {e.nome}
                  {e.rede ? <span className="font-normal text-[var(--muted-foreground)]"> · {e.rede}</span> : null}
                </h3>
                <ul className="mt-2 space-y-2">
                  {turmas.map((t) => (
                    <Turma key={t.id} turma={t} />
                  ))}
                  {turmas.length === 0 ? (
                    <li className="text-[13px] text-[var(--muted-foreground)]">Nenhuma turma nesta escola.</li>
                  ) : null}
                </ul>
              </section>
            );
          })}
          {ficha.turmas.some((t) => !ficha.escolas.some((e) => e.id === t.escola_id)) ? (
            <section className="mt-4">
              <h3 className="text-[14px] font-medium">Outras turmas</h3>
              <ul className="mt-2 space-y-2">
                {ficha.turmas
                  .filter((t) => !ficha.escolas.some((e) => e.id === t.escola_id))
                  .map((t) => (
                    <Turma key={t.id} turma={t} />
                  ))}
              </ul>
            </section>
          ) : null}
          <p className="mt-8 text-[11.5px] text-[var(--muted-foreground)]">Dados da integração com o EduTrilha.</p>
        </>
      )}
    </div></div>
  );
}

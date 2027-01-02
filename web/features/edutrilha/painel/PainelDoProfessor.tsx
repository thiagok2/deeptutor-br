"use client";

/**
 * fork (EduTrilha): o Painel do professor (specs/20261229-0144-painel-do-professor-e-ferramentas-do-gestor, D5).
 * Um lugar só: os especialistas das turmas (Matemática e Língua Portuguesa de cada ano), o parceiro pedagógico (o de
 * normas e regras da rede), os livros e o banco de questões. Para o docente e o gestor no modo professor.
 *
 * O navegador só pede: ao abrir um especialista, grava turma e componente e vai ao chat; o servidor escolhe o parceiro.
 */

import { useRouter } from "next/navigation";
import {
  BookOpen,
  BookOpenText,
  Calculator,
  ClipboardCheck,
  LayoutDashboard,
  MessageSquarePlus,
  Scale,
  type LucideIcon,
} from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { apiFetch, apiUrl } from "@/lib/api";

import { CabecalhoDaPagina } from "../brand/CabecalhoDaPagina";
import { PAINEL_DA_PAGINA } from "../brand/painel";
import {
  CARTAO_ATIVO,
  CARTAO_COMPACTO,
  CARTAO_FECHADO,
  EXPLICACAO,
  ICONE_DO_CARTAO,
  ICONE_FECHADO,
  TITULO_DA_SECAO,
  TITULO_DO_CARTAO,
  GRADE_DE_2,
  GRADE_DE_3,
} from "../brand/tela";
import { escolherTurmaEComponente, limparSelecao } from "../contexto/selecao";
import { definirModoDoGestor } from "../gestor/meuParceiro";
import { SEM_TURMA } from "../livros/CaminhosDoProfessor";
import { abrirNormas } from "../papel/Normas";
import { usePapel } from "../papel/usePapel";
import { TELA_DO_CHAT, TELA_DO_PAINEL_DO_GESTOR, TELA_DO_PAINEL_DO_PROFESSOR, useInicioDecidido } from "./inicio";

export interface TurmaDoPainel {
  turma_id: string;
  escola_id: string;
  nome: string;
  escola: string;
}

export interface AnoDoPainel {
  ano: string;
  rotulo: string;
  turmas: TurmaDoPainel[];
  turmas_total: number;
  especialistas: { MT: boolean; LP: boolean };
}

export interface DadosDoPainelDoProfessor {
  tem_turma: boolean;
  anos: AnoDoPainel[];
  pedagogico: boolean;
  livros: number | null;
}

export const SEM_ESPECIALISTA = "Ainda sem especialista para este ano";
export const SEM_PEDAGOGICO = "Ainda não disponível na sua rede";
export const CARREGANDO = "Carregando…";
/** O servidor não respondeu: não dá para dizer o motivo de verdade (sem turma, rede sem parceiro). */
export const INDISPONIVEL = "Indisponível agora";
export const COMPONENTES = [
  { chave: "MT", nome: "Matemática", Icone: Calculator },
  { chave: "LP", nome: "Língua Portuguesa", Icone: BookOpenText },
] as const;

/** Os dados do Painel; `null` enquanto carrega, `false` se o servidor não respondeu. */
export function useDadosDoPainelDoProfessor(): DadosDoPainelDoProfessor | null | false {
  const [dados, setDados] = useState<DadosDoPainelDoProfessor | null | false>(null);
  useEffect(() => {
    let vivo = true;
    (async () => {
      try {
        const r = await apiFetch(apiUrl("/api/edutrilha/painel/professor"), { skipAuthRedirect: true });
        const corpo = r.ok ? ((await r.json()) as DadosDoPainelDoProfessor) : false;
        if (vivo) setDados(corpo);
      } catch {
        if (vivo) setDados(false);
      }
    })();
    return () => {
      vivo = false;
    };
  }, []);
  return dados;
}

function Cartao({
  titulo,
  descricao,
  Icone,
  fechado,
  onClick,
  rotulo,
}: {
  titulo: string;
  descricao: string;
  Icone: LucideIcon;
  /** Texto do motivo quando desabilitado. */
  fechado?: string;
  onClick?: () => void;
  rotulo?: string;
}) {
  return (
    <button
      type="button"
      disabled={Boolean(fechado)}
      aria-disabled={fechado ? "true" : undefined}
      aria-label={rotulo}
      onClick={fechado ? undefined : onClick}
      className={`${CARTAO_COMPACTO} ${fechado ? CARTAO_FECHADO : CARTAO_ATIVO}`}
    >
      <span className={fechado ? ICONE_FECHADO : ICONE_DO_CARTAO}>
        <Icone size={20} strokeWidth={1.8} aria-hidden="true" />
      </span>
      <span className="flex min-w-0 flex-col gap-0.5">
        <span className={TITULO_DO_CARTAO}>{titulo}</span>
        <span className={`${EXPLICACAO} line-clamp-2`}>{descricao}</span>
        {fechado ? <span className="text-[12px] font-medium text-slate-500">{fechado}</span> : null}
      </span>
    </button>
  );
}

function BlocoDoAno({ ano, gestor, onAbrir }: { ano: AnoDoPainel; gestor: boolean; onAbrir: (t: TurmaDoPainel, c: string) => void }) {
  const [turmaId, setTurmaId] = useState(ano.turmas[0]?.turma_id ?? "");
  const turma = ano.turmas.find((t) => t.turma_id === turmaId) ?? ano.turmas[0];
  const mostraEscola = gestor || new Set(ano.turmas.map((t) => t.escola_id)).size > 1;
  return (
    <section aria-label={ano.rotulo} data-ano={ano.ano} className="rounded-2xl border border-[#dbe6fb] p-3 sm:p-4 dark:border-[#1e3a8a]/40">
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2 sm:mb-3">
        <h3 className={TITULO_DO_CARTAO}>{ano.rotulo}</h3>
        {ano.turmas.length > 1 ? (
          <label className="flex items-center gap-2 text-[13px] text-[var(--muted-foreground)]">
            Turma
            <select
              value={turma?.turma_id}
              onChange={(e) => setTurmaId(e.target.value)}
              className="rounded-lg border border-[var(--border)] bg-[var(--card)] px-2 py-1 text-[13px] text-[var(--foreground)]"
            >
              {ano.turmas.map((t) => (
                <option key={t.turma_id} value={t.turma_id}>
                  {mostraEscola && t.escola ? `${t.nome} · ${t.escola}` : t.nome}
                </option>
              ))}
            </select>
          </label>
        ) : turma ? (
          <span className="text-[13px] text-[var(--muted-foreground)]">{mostraEscola && turma.escola ? `${turma.nome} · ${turma.escola}` : turma.nome}</span>
        ) : null}
      </div>
      {ano.turmas_total > ano.turmas.length ? (
        <p className="mb-2 text-[12px] text-[var(--muted-foreground)]">
          Mostrando {ano.turmas.length} de {ano.turmas_total} turmas. As outras você escolhe no chat.
        </p>
      ) : null}
      <div className={GRADE_DE_2}>
        {COMPONENTES.map(({ chave, nome, Icone }) => (
          <Cartao
            key={chave}
            titulo={nome}
            descricao={`Especialista de ${nome} do ${ano.rotulo}`}
            rotulo={`${nome} · ${ano.rotulo}`}
            Icone={Icone}
            fechado={ano.especialistas[chave] && turma ? undefined : SEM_ESPECIALISTA}
            onClick={() => turma && onAbrir(turma, chave)}
          />
        ))}
      </div>
    </section>
  );
}

export function PainelDoProfessor() {
  const router = useRouter();
  const papel = usePapel();
  const inicio = useInicioDecidido();
  const dados = useDadosDoPainelDoProfessor();
  const professor = papel.docente || papel.modoProfessor;
  const decidido = !papel.carregando;
  // O parceiro pedagógico troca o modo para "normas": o gestor deixa de estar no modo professor com esta tela ainda
  // montada, e o desvio abaixo passava na frente da ida ao chat (ele voltava ao painel do gestor).
  const saindo = useRef(false);

  // Quem não é professor (admin na própria tela, gestor no modo gestor) vai ao seu início (R1.4), só depois que o papel
  // e o início de verdade chegaram.
  useEffect(() => {
    if (!saindo.current && decidido && !professor && inicio && inicio !== TELA_DO_PAINEL_DO_PROFESSOR) router.replace(inicio);
  }, [decidido, professor, inicio, router]);

  const abrirEspecialista = (turma: TurmaDoPainel, componente: string) => {
    escolherTurmaEComponente(turma.turma_id, componente, papel.gestor ? turma.escola_id : undefined);
    router.push(TELA_DO_CHAT);
  };
  const novaConversa = () => {
    limparSelecao();
    router.push(TELA_DO_CHAT);
  };
  // O gestor no modo professor volta ao modo gestor e ao painel dele (D6: trocar de modo leva ao início do novo modo).
  const modoGestor = () => {
    limparSelecao();
    definirModoDoGestor("gestor");
    router.push(TELA_DO_PAINEL_DO_GESTOR);
  };
  const pedagogico = () => {
    saindo.current = true;
    abrirNormas();
    router.push(TELA_DO_CHAT);
  };

  const carregando = dados === null;
  const falhou = dados === false;
  const temTurma = dados ? dados.tem_turma : false;
  const livros = dados && typeof dados.livros === "number" ? dados.livros : null;

  return (
    <div className="h-full overflow-y-auto">
      <div className={`mx-auto max-w-5xl ${PAINEL_DA_PAGINA}`}>
        <CabecalhoDaPagina
          titulo="Painel do professor"
          acoes={
            <>
              {papel.gestor ? (
                <button
                  type="button"
                  onClick={modoGestor}
                  className="inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-[13px] font-medium text-[#1e3a8a] transition hover:bg-[#1e3a8a]/[0.06] dark:text-[#93b4ff]"
                >
                  <LayoutDashboard size={15} aria-hidden="true" />
                  Voltar ao modo gestor
                </button>
              ) : null}
              <button
                type="button"
                onClick={novaConversa}
                className="inline-flex items-center gap-2 rounded-full border border-[#1e3a8a]/25 bg-white px-3 py-1.5 text-[13px] font-medium text-[#1e3a8a] transition hover:bg-[#1e3a8a]/[0.06] dark:bg-transparent dark:text-[#93b4ff]"
              >
                <MessageSquarePlus size={15} aria-hidden="true" />
                Nova conversa
              </button>
            </>
          }
        />
        {dados === false ? (
          <p role="alert" className="mt-4 rounded-md bg-amber-500/10 p-3 text-[13px]">
            O painel não carregou agora. A conversa continua disponível em &ldquo;Nova conversa&rdquo;.
          </p>
        ) : null}

        {/* Para o dia a dia no topo (pedido de 31/12, spec 20261231-1253). */}
        <h2 className={`mt-4 lg:mt-5 ${TITULO_DA_SECAO}`}>Para o dia a dia</h2>
        <div className={`mt-2 ${GRADE_DE_3}`}>
          <Cartao
            titulo="Parceiro pedagógico"
            descricao="Faltas, conselho de classe, avaliação, inclusão, ECA e as regras da sua rede."
            Icone={Scale}
            fechado={carregando ? CARREGANDO : falhou ? INDISPONIVEL : dados && dados.pedagogico ? undefined : SEM_PEDAGOGICO}
            onClick={pedagogico}
          />
          <Cartao
            titulo="Livros"
            descricao={
              livros ? `Os livros da equipe, para ler e estudar com a turma (${livros}).` : "Os livros da equipe, para ler e estudar com a turma."
            }
            Icone={BookOpen}
            onClick={() => router.push("/learning/books")}
          />
          <Cartao
            titulo="Banco de questões"
            descricao="Questões por componente e descritor, com anos e níveis."
            Icone={ClipboardCheck}
            fechado={carregando ? CARREGANDO : falhou ? INDISPONIVEL : temTurma ? undefined : SEM_TURMA}
            onClick={() => router.push("/banco-de-questoes")}
          />
        </div>
        <h2 className={`mt-5 lg:mt-6 ${TITULO_DA_SECAO}`}>Especialistas das suas turmas</h2>
        {carregando ? (
          <p className="mt-2 text-[13px] text-[var(--muted-foreground)]">Carregando…</p>
        ) : temTurma && dados ? (
          <div className="mt-2 flex flex-col gap-3" data-testid="especialistas">
            {dados.anos
              .filter((a) => a.turmas.length)
              .map((a) => (
                <BlocoDoAno key={a.ano || a.rotulo} ano={a} gestor={papel.gestor} onAbrir={abrirEspecialista} />
              ))}
          </div>
        ) : (
          <div className={`mt-2 ${GRADE_DE_2}`} data-testid="especialistas-sem-turma">
            {COMPONENTES.map(({ chave, nome, Icone }) => (
              <Cartao
                key={chave}
                titulo={nome}
                descricao={`Especialista de ${nome} do ano da turma`}
                Icone={Icone}
                fechado={falhou ? INDISPONIVEL : SEM_TURMA}
              />
            ))}
          </div>
        )}

      </div>
    </div>
  );
}

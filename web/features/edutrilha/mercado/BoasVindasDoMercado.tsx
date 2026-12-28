"use client";

/**
 * fork (EduTrilha): a tela de abertura do especialista em mercado (specs/20261226-2355-parceiro-de-mercado).
 * Uso interno da equipe: marca do EduTrilha, os estados que já estão na base e perguntas prontas que enviam ao clicar.
 * Ao chegar um estado na base (`local.py anexar <UF>`), mover a sigla de EM_BREVE para NA_BASE.
 */

import { Compass, MapPin, Search, Store, TrendingDown, Trophy } from "lucide-react";

import { EduTrilhaMark } from "../brand/EduTrilhaMark";

export const PARCEIRO_DE_MERCADO = "especialista-em-mercado";

const NA_BASE = ["PE", "PB"];
const EM_BREVE = ["AL", "RN", "SE"];

const SUGESTOES = [
  {
    icone: Trophy,
    titulo: "Quem vende para mais redes",
    pergunta: "Quais empresas venderam para mais redes de Pernambuco, o que vendem e a que preço por aluno?",
  },
  {
    icone: TrendingDown,
    titulo: "Quem perdeu dinheiro",
    pergunta: "Quais municípios de Pernambuco perderam o VAAR ou estão abaixo da média no ICMS educacional, e quanto deixaram de ganhar?",
  },
  {
    icone: Store,
    titulo: "O que uma rede comprou",
    pergunta: "O que Caruaru comprou para a educação de 2023 a 2026, de quem, por quanto e qual o objeto de cada contrato?",
  },
  {
    icone: Compass,
    titulo: "Onde o EduTrilha cabe",
    pergunta: "Quais redes da Paraíba são as melhores oportunidades para o EduTrilha e a que preço vender em cada uma?",
  },
];

export function BoasVindasDoMercado({ onPerguntar }: { onPerguntar: (pergunta: string) => void }) {
  return (
    <div className="flex h-full flex-col items-center justify-center px-4 py-8">
      <div className="w-full max-w-3xl overflow-hidden rounded-3xl border border-[#dbe6fb] bg-gradient-to-br from-[#f7faff] to-[#e8f0ff] p-7 text-[#0f172a] shadow-[0_12px_32px_-20px_rgba(30,58,138,0.35)] dark:border-[#1e3a8a]/40 dark:from-[#1e3a8a]/30 dark:to-[#1e3a8a]/10 dark:text-[#e2e8f0]">
        <div className="flex items-center gap-3">
          <span className="rounded-2xl bg-white p-1.5 ring-1 ring-[#dbe6fb] dark:bg-white/10">
            <EduTrilhaMark size={40} />
          </span>
          <div className="min-w-0">
            <p className="text-[12px] font-medium uppercase tracking-[0.14em] text-[#3b5590] dark:text-[#bfd3ff]">Equipe EduTrilha · uso interno</p>
            <h2 className="text-[22px] font-bold leading-tight text-[#1e3a8a] dark:text-white">Explore o mercado da educação</h2>
          </div>
          <Search className="ml-auto hidden text-[#93a8d6] sm:block" size={34} aria-hidden="true" />
        </div>
        <p className="mt-4 max-w-2xl text-[14.5px] leading-relaxed text-[#334155] dark:text-[#cbd5e1]">
          Quem comprou o quê, de quem e por quanto. Quais empresas vendem para várias redes. Quais municípios perderam
          VAAR e ICMS e onde o EduTrilha cabe, com preço por aluno e a fonte de cada número.
        </p>
        <div className="mt-5 flex flex-wrap items-center gap-2">
          {NA_BASE.map((uf) => (
            <span key={uf} className="inline-flex items-center gap-1 rounded-full bg-[#2563eb]/10 px-3 py-1 text-[12.5px] font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">
              <MapPin size={13} aria-hidden="true" />
              {uf}
            </span>
          ))}
          {EM_BREVE.map((uf) => (
            <span key={uf} className="inline-flex items-center gap-1 rounded-full border border-dashed border-[#94a3b8] px-3 py-1 text-[12.5px] text-[#64748b]">
              {uf} em breve
            </span>
          ))}
          <span className="text-[12px] text-[#64748b]">· compras do PNCP de 2023 a 2026</span>
        </div>
      </div>
      <div className="mt-5 grid w-full max-w-3xl grid-cols-1 gap-3 sm:grid-cols-2">
        {SUGESTOES.map(({ icone: Icone, titulo, pergunta }) => (
          <button
            key={titulo}
            type="button"
            onClick={() => onPerguntar(pergunta)}
            className="flex items-start gap-3 rounded-2xl border-2 border-[#2563eb]/15 bg-white/80 px-4 py-3.5 text-left transition hover:-translate-y-0.5 hover:border-[#2563eb]/60 hover:shadow-[0_12px_30px_-14px_rgba(37,99,235,0.6)] dark:bg-[#1e3a8a]/20"
          >
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#dbe7fd] text-[#1d4ed8] dark:bg-[#1e3a8a]/40 dark:text-[#bfd3ff]">
              <Icone size={20} strokeWidth={1.9} aria-hidden="true" />
            </span>
            <span className="min-w-0">
              <span className="block text-[14px] font-semibold text-[#1e3a8a] dark:text-[#bfd3ff]">{titulo}</span>
              <span className="mt-0.5 block text-[12.5px] leading-snug text-[var(--muted-foreground)]">{pergunta}</span>
            </span>
          </button>
        ))}
      </div>
    </div>
  );
}

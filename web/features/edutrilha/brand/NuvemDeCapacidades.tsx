/**
 * Nuvem de palavras da entrada: o que o EduTrilha Tutor sabe fazer, em tamanhos
 * diferentes (o tamanho é a ênfase). Fica só na faixa superior, atrás do cartão de login,
 * sem interação, e some em telas estreitas. Só afirma o que já existe: o banco tem
 * mais de 1.800 questões e o parceiro cobre Matemática e Língua Portuguesa do 9º ano.
 */
// Faixa só no alto da tela: as palavras fluem em linhas (sem posição fixa, para não se sobrepor), com tamanho
// pelo peso e uma leve inclinação. Ordem embaralhada de propósito, como uma nuvem de palavras.
type Tag = { texto: string; peso: 1 | 2 | 3 | 4; destaque?: boolean };

const TAGS: Tag[] = [
  { texto: "Saeb", peso: 4, destaque: true },
  { texto: "Descritores", peso: 2 },
  { texto: "Taxonomia de Bloom", peso: 3, destaque: true },
  { texto: "Ideb", peso: 4 },
  { texto: "Oficinas", peso: 3 },
  { texto: "+1.800 questões", peso: 4, destaque: true },
  { texto: "PEI", peso: 2 },
  { texto: "ReCAL", peso: 4 },
  { texto: "Mini-simulado", peso: 2 },
  { texto: "Estações do saber", peso: 3 },
  { texto: "BNCC", peso: 2 },
  { texto: "Matemática", peso: 3 },
  { texto: "Língua Portuguesa", peso: 3 },
  { texto: "Plano de aula", peso: 2 },
  { texto: "Caderno para imprimir", peso: 3, destaque: true },
  { texto: "Proficiência", peso: 2 },
  { texto: "Gabarito comentado", peso: 2 },
  { texto: "Adaptação por aluno", peso: 3 },
  { texto: "Figuras e gráficos", peso: 1 },
  { texto: "Trilhas do saber", peso: 3 },
  { texto: "Alfabetização", peso: 2 },
  { texto: "Letramento", peso: 2 },
  { texto: "Numeramento", peso: 1 },
  { texto: "Interpretação de texto", peso: 2 },
  { texto: "Leitura e escrita", peso: 1 },
  { texto: "Resolução de problemas", peso: 2 },
  { texto: "Aprendizagem", peso: 3 },
  { texto: "Avaliação diagnóstica", peso: 2 },
  { texto: "Avaliação formativa", peso: 1 },
  { texto: "Simulado", peso: 3 },
  { texto: "Sequência didática", peso: 2 },
  { texto: "Habilidades", peso: 2 },
  { texto: "Competências", peso: 2 },
  { texto: "Currículo de Alagoas", peso: 2 },
  { texto: "Alagoas", peso: 3, destaque: true },
  { texto: "Professor", peso: 3 },
  { texto: "Turma", peso: 2 },
  { texto: "Sala de aula", peso: 1 },
  { texto: "Recomposição das aprendizagens", peso: 1 },
  { texto: "Reforço escolar", peso: 1 },
  { texto: "Intervenção pedagógica", peso: 1 },
  { texto: "Inclusão", peso: 2 },
  { texto: "Acessibilidade", peso: 1 },
  { texto: "Educação básica", peso: 2 },
  { texto: "Ensino Fundamental", peso: 2 },
  { texto: "9º ano", peso: 3 },
  { texto: "Insuficiente", peso: 1 },
  { texto: "Básico", peso: 1 },
  { texto: "Proficiente", peso: 1 },
  { texto: "Avançado", peso: 1 },
  { texto: "Frações", peso: 1 },
  { texto: "Porcentagem", peso: 1 },
  { texto: "Geometria", peso: 1 },
  { texto: "Álgebra", peso: 1 },
  { texto: "Gêneros textuais", peso: 1 },
  { texto: "Inferência", peso: 1 },
  { texto: "Coesão e coerência", peso: 1 },
  { texto: "Folha do aluno", peso: 2 },
  { texto: "Folha do professor", peso: 2 },
  { texto: "Planejamento", peso: 2 },
  { texto: "Metas de aprendizagem", peso: 1 },
  { texto: "Evolução da turma", peso: 1 },
  { texto: "Rumo à próxima estação", peso: 2 },
];

const TAMANHO: Record<Tag["peso"], string> = {
  1: "text-[15px] px-3 py-1",
  2: "text-[19px] px-3.5 py-1.5",
  3: "text-[25px] px-4 py-2",
  4: "text-[34px] px-5 py-2.5",
};

export function NuvemDeCapacidades() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 select-none overflow-hidden">
      {/* Só na faixa superior; a opacidade fica no conjunto, para o cartão continuar sendo o foco. */}
      <div
        className="absolute inset-x-0 top-0 hidden h-[38vh] overflow-hidden opacity-[0.42] md:block"
        style={{
          maskImage: "linear-gradient(to bottom, black 0%, black 65%, transparent 100%)",
          WebkitMaskImage: "linear-gradient(to bottom, black 0%, black 65%, transparent 100%)",
        }}
      >
        <div className="flex flex-wrap content-start items-center justify-center gap-x-3 gap-y-2 px-6 pt-3">
          {TAGS.map((t, i) => (
            <span key={t.texto} className="inline-block" style={{ transform: `rotate(${((i * 5) % 9) - 4}deg)` }}>
            <span
              className={`dt-nuvem-tag inline-block whitespace-nowrap rounded-full border font-semibold tracking-tight ${TAMANHO[t.peso]} ${
                t.destaque
                  ? "border-[#fde68a]/60 bg-[#fde68a]/15 text-[#fde68a]"
                  : "border-white/25 bg-white/[0.07] text-white/90"
              }`}
              style={{ animationDelay: `${((i * 37) % 70) / 10}s` }}
            >
              {t.texto}
            </span>
            </span>
          ))}
        </div>
      </div>
      {/* A sala de aula da Home, ainda mais suave, no pé da página. */}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src="/edutrilha/fundo-sala.svg"
        alt=""
        draggable={false}
        className="absolute bottom-0 left-1/2 w-[min(1400px,100%)] -translate-x-1/2 opacity-[0.10]"
        style={{
          maskImage: "linear-gradient(to top, black 0%, black 25%, transparent 70%), linear-gradient(to right, transparent 0%, black 18%, black 82%, transparent 100%)",
          WebkitMaskImage: "linear-gradient(to top, black 0%, black 25%, transparent 70%), linear-gradient(to right, transparent 0%, black 18%, black 82%, transparent 100%)",
          maskComposite: "intersect",
          WebkitMaskComposite: "source-in",
        }}
      />
    </div>
  );
}

/**
 * Nuvem de palavras da entrada: o que o EduTrilha Tutor sabe fazer, em tamanhos
 * diferentes (o tamanho é a ênfase). Preenche a tela toda, atrás do cartão de login, com
 * repetição de propósito e opacidade baixa, sem interação, e some em telas estreitas.
 * Só afirma o que já existe: o banco tem mais de 1.800 questões, o parceiro do professor
 * cobre Matemática e Língua Portuguesa do 9º ano e o parceiro do gestor tem a base de
 * conhecimento das finanças da educação e dos municípios de Alagoas.
 */
// Nuvem solta: cada palavra num ponto da tela, com tamanho pelo peso e inclinação variada; umas ficam sobre as
// outras de propósito. A lista é repetida em ordens diferentes até encher a tela.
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
  // Inteligência artificial e agentes
  { texto: "Inteligência artificial", peso: 4, destaque: true },
  { texto: "IA", peso: 4 },
  { texto: "Agentes", peso: 3 },
  { texto: "Agente parceiro", peso: 3, destaque: true },
  { texto: "Base de conhecimento", peso: 4, destaque: true },
  { texto: "Pergunte à IA", peso: 2 },
  { texto: "Tutor com IA", peso: 2 },
  { texto: "Parceiro do gestor", peso: 3 },
  { texto: "Parceiro do professor", peso: 2 },
  { texto: "Respostas com fonte", peso: 2 },
  // Gestão e finanças públicas da educação
  { texto: "Finanças públicas", peso: 4, destaque: true },
  { texto: "Fundeb", peso: 3 },
  { texto: "VAAR", peso: 3 },
  { texto: "VAAT", peso: 1 },
  { texto: "ICMS educacional", peso: 2 },
  { texto: "Orçamento da educação", peso: 2 },
  { texto: "Mínimo de 25% em MDE", peso: 1 },
  { texto: "Siope", peso: 1 },
  { texto: "Censo Escolar", peso: 2 },
  { texto: "Gestão da rede", peso: 2 },
  { texto: "Secretaria de Educação", peso: 2 },
  { texto: "Plano de ganho", peso: 2 },
  { texto: "Observatório", peso: 3 },
  { texto: "102 municípios de Alagoas", peso: 2 },
  { texto: "Comparar municípios", peso: 1 },
  { texto: "Indicadores", peso: 2 },
  { texto: "PNE e PME", peso: 1 },
];

// Quantas vezes a lista se repete para encher a tela; cada volta em outra ordem, para não formar padrão.
const VOLTAS = 2;

function embaralhada(volta: number): Tag[] {
  // Ordem fixa (sem Math.random): o servidor e o navegador desenham a mesma nuvem.
  return TAGS.map((t, i) => ({ t, k: (i * (7 + volta * 6) + volta * 13) % TAGS.length }))
    .sort((a, b) => a.k - b.k)
    .map((x) => x.t);
}

// Os termos da IA e da gestão abrem a nuvem, para estarem sempre à vista; depois vem a lista toda, repetida.
const PRIMEIRO = new Set(["Inteligência artificial", "IA", "Agentes", "Agente parceiro", "Base de conhecimento", "Finanças públicas"]);
const NUVEM: Tag[] = [
  ...TAGS.filter((t) => PRIMEIRO.has(t.texto)),
  ...Array.from({ length: VOLTAS }, (_, v) => embaralhada(v)).flat(),
];
// Posição, inclinação e camada de cada palavra. Sorteio com semente fixa (sem Math.random): o servidor e o
// navegador desenham a mesma nuvem. Os termos que abrem a nuvem ficam nas laterais, para não sumirem atrás do cartão.
function sorteio(semente: number) {
  let x = semente;
  return () => {
    x = (x * 16807) % 2147483647; // Park–Miller: a conta cabe inteira na precisão do número do JavaScript
    return x / 2147483647;
  };
}
const sortear = sorteio(20261222);
const PONTOS = NUVEM.map((t, i) => {
  const lateral = i < PRIMEIRO.size;
  const esquerda = lateral ? (i % 2 === 0 ? 4 + sortear() * 24 : 72 + sortear() * 24) : sortear() * 100;
  return { t, esquerda, topo: sortear() * 100, giro: Math.round((sortear() - 0.5) * 24), camada: Math.floor(sortear() * 5) };
});

const TAMANHO: Record<Tag["peso"], string> = {
  1: "text-[15px] px-3 py-1",
  2: "text-[19px] px-3.5 py-1.5",
  3: "text-[25px] px-4 py-2",
  4: "text-[34px] px-5 py-2.5",
};

export function NuvemDeCapacidades() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 select-none overflow-hidden">
      {/* A tela toda; a opacidade fica no conjunto e quase some no meio, para o logo e o cartão continuarem sendo o foco. */}
      <div
        className="absolute inset-0 hidden overflow-hidden opacity-[0.26] md:block"
        style={{
          maskImage: "linear-gradient(to right, black 0%, black 24%, rgba(0,0,0,0.12) 38%, rgba(0,0,0,0.12) 62%, black 76%, black 100%)",
          WebkitMaskImage: "linear-gradient(to right, black 0%, black 24%, rgba(0,0,0,0.12) 38%, rgba(0,0,0,0.12) 62%, black 76%, black 100%)",
        }}
      >
          {PONTOS.map(({ t, esquerda, topo, giro, camada }, i) => (
            <span
              key={`${t.texto}-${i}`}
              className="absolute"
              style={{ left: `${esquerda}%`, top: `${topo}%`, zIndex: camada, transform: `translate(-50%, -50%) rotate(${giro}deg)` }}
            >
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

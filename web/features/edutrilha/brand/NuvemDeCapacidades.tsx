/**
 * Nuvem de palavras da entrada: o que o EduTrilha Tutor sabe fazer, em tamanhos
 * diferentes (o tamanho é a ênfase). Preenche a tela toda, atrás do cartão de login, com
 * repetição de propósito e opacidade baixa, sem interação, e some em telas estreitas.
 * Só afirma o que já existe: o parceiro do professor cobre Matemática e Língua Portuguesa do
 * 9º ano e o parceiro do gestor tem a base de conhecimento das finanças da educação.
 * Termos de avaliação, 9º ano, tecnologia e ciência de dados; sem nome de marca, programa ou
 * fornecedor (pedido de 23/12/2026: menos genérico, mais respaldo técnico).
 */
// Nuvem solta: cada palavra num ponto da tela, com tamanho pelo peso e inclinação variada; umas ficam sobre as
// outras de propósito. A lista é repetida em ordens diferentes até encher a tela.
type Tag = { texto: string; peso: 1 | 2 | 3 | 4; destaque?: boolean };

const TAGS: Tag[] = [
  // Avaliação (o centro da solução): Saeb, descritores e o que o professor faz com o resultado
  { texto: "Avaliação diagnóstica", peso: 4, destaque: true },
  { texto: "Saeb", peso: 4, destaque: true },
  { texto: "Matriz de referência", peso: 3 },
  { texto: "Descritores", peso: 3 },
  { texto: "Escala de proficiência", peso: 3, destaque: true },
  { texto: "Níveis de proficiência", peso: 2 },
  { texto: "Taxa de acerto por descritor", peso: 2 },
  { texto: "Análise de itens", peso: 2 },
  { texto: "Distratores", peso: 1 },
  { texto: "Itens de múltipla escolha", peso: 1 },
  { texto: "Avaliação formativa", peso: 2 },
  { texto: "Avaliação em larga escala", peso: 2 },
  { texto: "Mini-simulado", peso: 2 },
  { texto: "Gabarito comentado", peso: 2 },
  { texto: "Banco de itens", peso: 3 },
  { texto: "Taxonomia de Bloom", peso: 3 },
  { texto: "Insuficiente · Básico · Proficiente · Avançado", peso: 1 },
  { texto: "Agrupamento por estação", peso: 2 },
  { texto: "Estações do saber", peso: 3 },
  { texto: "Recomposição das aprendizagens", peso: 2 },
  { texto: "Intervenção pedagógica", peso: 1 },
  { texto: "Folha do aluno", peso: 2 },
  { texto: "Folha do professor", peso: 2 },
  { texto: "BNCC", peso: 2 },
  // 9º ano: o que entra na prova
  { texto: "9º ano", peso: 4, destaque: true },
  { texto: "Anos finais", peso: 2 },
  { texto: "Matemática · 9º ano", peso: 3 },
  { texto: "Língua Portuguesa · 9º ano", peso: 3 },
  { texto: "Equação do 2º grau", peso: 2 },
  { texto: "Função afim", peso: 1 },
  { texto: "Teorema de Pitágoras", peso: 2 },
  { texto: "Razão e proporção", peso: 1 },
  { texto: "Probabilidade", peso: 1 },
  { texto: "Leitura de gráficos e tabelas", peso: 1 },
  { texto: "Expressões algébricas", peso: 1 },
  { texto: "Inferência", peso: 2 },
  { texto: "Tese e argumento", peso: 1 },
  { texto: "Efeitos de sentido", peso: 1 },
  { texto: "Coesão e coerência", peso: 1 },
  { texto: "Gêneros textuais", peso: 1 },
  // Tecnologia: como a IA trabalha
  { texto: "Inteligência artificial", peso: 4, destaque: true },
  { texto: "Modelos de linguagem (LLM)", peso: 4 },
  { texto: "RAG", peso: 3, destaque: true },
  { texto: "Geração aumentada por recuperação", peso: 2 },
  { texto: "Busca semântica", peso: 3 },
  { texto: "Embeddings", peso: 2 },
  { texto: "Engenharia de contexto", peso: 3 },
  { texto: "Engenharia de prompts", peso: 2 },
  { texto: "Agentes especialistas", peso: 3 },
  { texto: "Base de conhecimento", peso: 3 },
  { texto: "Respostas com fonte", peso: 2 },
  { texto: "Processamento em segundo plano", peso: 1 },
  { texto: "LGPD", peso: 2 },
  // Ciência de dados educacionais: o que sustenta o gestor
  { texto: "Ciência de dados", peso: 3 },
  { texto: "Microdados", peso: 3, destaque: true },
  { texto: "Dados abertos", peso: 3 },
  { texto: "Séries históricas", peso: 2 },
  { texto: "Indicadores educacionais", peso: 2 },
  { texto: "Ideb", peso: 3 },
  { texto: "Fluxo e aprovação", peso: 1 },
  { texto: "Nível socioeconômico", peso: 1 },
  { texto: "Equidade", peso: 2 },
  { texto: "Correlação não é causa", peso: 1 },
  { texto: "Decisão baseada em evidências", peso: 2 },
  { texto: "Censo Escolar", peso: 2 },
  { texto: "Fundeb", peso: 2 },
  { texto: "VAAR", peso: 2 },
  { texto: "ICMS educacional", peso: 1 },
  { texto: "Finanças da educação", peso: 2 },
  { texto: "PNE 2026–2036", peso: 1 },
];

// Quantas vezes a lista se repete para encher a tela; cada volta em outra ordem, para não formar padrão.
const VOLTAS = 2;

function embaralhada(volta: number): Tag[] {
  // Ordem fixa (sem Math.random): o servidor e o navegador desenham a mesma nuvem.
  return TAGS.map((t, i) => ({ t, k: (i * (7 + volta * 6) + volta * 13) % TAGS.length }))
    .sort((a, b) => a.k - b.k)
    .map((x) => x.t);
}

// Avaliação, 9º ano e os termos técnicos abrem a nuvem, para estarem sempre à vista; depois vem a lista toda, repetida.
const PRIMEIRO = new Set(["Avaliação diagnóstica", "Inteligência artificial", "9º ano", "Modelos de linguagem (LLM)", "RAG", "Microdados"]);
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

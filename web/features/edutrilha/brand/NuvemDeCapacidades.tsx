/**
 * Nuvem de palavras da entrada: o que o EduTrilha Tutor sabe fazer, em tamanhos
 * diferentes (o tamanho é a ênfase). Fica nas laterais, atrás do cartão de login,
 * sem interação, e some em telas estreitas. Só afirma o que já existe: o banco tem
 * mais de 1.800 questões e o parceiro cobre Matemática e Língua Portuguesa do 9º ano.
 */
// Cada palavra tem posição própria (% da tela) e uma inclinação: de propósito fora de ordem, como uma
// nuvem de palavras. O miolo fica livre para o cartão de entrada; as palavras se espalham no alto e nas laterais.
type Tag = { texto: string; peso: 1 | 2 | 3; x: number; y: number; giro: number; destaque?: boolean };

const TAGS: Tag[] = [
  { texto: "Saeb", peso: 3, x: 8, y: 7, giro: -6, destaque: true },
  { texto: "Descritores", peso: 1, x: 24, y: 3, giro: 4 },
  { texto: "Taxonomia de Bloom", peso: 2, x: 33, y: 10, giro: -3, destaque: true },
  { texto: "Ideb", peso: 3, x: 52, y: 4, giro: 5 },
  { texto: "Oficinas", peso: 2, x: 63, y: 12, giro: -7 },
  { texto: "+1.800 questões", peso: 3, x: 71, y: 5, giro: 3, destaque: true },
  { texto: "PEI", peso: 1, x: 90, y: 9, giro: -4 },
  { texto: "ReCAL", peso: 3, x: 3, y: 24, giro: 7 },
  { texto: "Mini-simulado", peso: 1, x: 14, y: 33, giro: -5 },
  { texto: "Estações do saber", peso: 2, x: 2, y: 46, giro: 4 },
  { texto: "BNCC", peso: 1, x: 17, y: 56, giro: -8 },
  { texto: "Matemática 9º ano", peso: 2, x: 3, y: 68, giro: -3 },
  { texto: "Plano de aula", peso: 1, x: 15, y: 79, giro: 6 },
  { texto: "Caderno para imprimir", peso: 2, x: 77, y: 23, giro: -4, destaque: true },
  { texto: "Proficiência", peso: 1, x: 88, y: 33, giro: 7 },
  { texto: "Língua Portuguesa 9º ano", peso: 2, x: 72, y: 45, giro: 3 },
  { texto: "Gabarito comentado", peso: 1, x: 84, y: 56, giro: -6 },
  { texto: "Adaptação por aluno", peso: 2, x: 74, y: 67, giro: 5 },
  { texto: "Figuras e gráficos", peso: 1, x: 87, y: 78, giro: -3 },
  { texto: "Trilhas do saber", peso: 2, x: 8, y: 88, giro: -4 },
];

const TAMANHO: Record<Tag["peso"], string> = {
  1: "text-[12px] px-2.5 py-0.5",
  2: "text-[15px] px-3 py-1",
  3: "text-[20px] px-3.5 py-1.5",
};

export function NuvemDeCapacidades() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 select-none overflow-hidden">
      {/* A opacidade fica no conjunto, para o cartão continuar sendo o foco. */}
      <div className="absolute inset-0 hidden opacity-[0.36] md:block">
        {TAGS.map((t, i) => (
          <span
            key={t.texto}
            className="absolute"
            style={{ left: `${t.x}%`, top: `${t.y}%`, transform: `rotate(${t.giro}deg)` }}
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

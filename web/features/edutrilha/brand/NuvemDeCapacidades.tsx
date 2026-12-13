/**
 * Nuvem de palavras da entrada: o que o EduTrilha Tutor sabe fazer, em tamanhos
 * diferentes (o tamanho é a ênfase). Fica nas laterais, atrás do cartão de login,
 * sem interação, e some em telas estreitas. Só afirma o que já existe: o banco tem
 * mais de 1.800 questões e o parceiro cobre Matemática e Língua Portuguesa do 9º ano.
 */
type Tag = { texto: string; peso: 1 | 2 | 3; destaque?: boolean };

const ESQUERDA: Tag[] = [
  { texto: "Saeb", peso: 3, destaque: true },
  { texto: "Descritores", peso: 1 },
  { texto: "ReCAL", peso: 3 },
  { texto: "Taxonomia de Bloom", peso: 2, destaque: true },
  { texto: "Estações do saber", peso: 2 },
  { texto: "Proficiência", peso: 1 },
  { texto: "Matemática 9º ano", peso: 2 },
  { texto: "BNCC", peso: 1 },
  { texto: "Oficinas", peso: 2 },
  { texto: "Plano de aula", peso: 1 },
];

const DIREITA: Tag[] = [
  { texto: "+1.800 questões", peso: 3, destaque: true },
  { texto: "Ideb", peso: 3 },
  { texto: "Mini-simulado", peso: 1 },
  { texto: "Caderno para imprimir", peso: 2, destaque: true },
  { texto: "Língua Portuguesa 9º ano", peso: 2 },
  { texto: "Gabarito comentado", peso: 1 },
  { texto: "Adaptação por aluno", peso: 2 },
  { texto: "Figuras e gráficos", peso: 1 },
  { texto: "Trilhas do saber", peso: 2 },
  { texto: "PEI", peso: 1 },
];

const TAMANHO: Record<Tag["peso"], string> = {
  1: "text-[12px] px-2.5 py-0.5",
  2: "text-[15px] px-3 py-1",
  3: "text-[19px] px-3.5 py-1.5",
};

// Intercala as duas listas para o destaque ficar espalhado pela faixa.
const TODAS: Tag[] = ESQUERDA.flatMap((t, i) => [t, DIREITA[i]]);

export function NuvemDeCapacidades() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 select-none overflow-hidden">
      {/* Faixa no alto, bem suave: a opacidade fica no conjunto, para o cartão continuar sendo o foco. */}
      <div className="absolute inset-x-0 top-5 mx-auto hidden max-w-[1100px] flex-wrap items-center justify-center gap-x-3 gap-y-2.5 px-8 opacity-[0.38] md:flex">
        {TODAS.map((t, i) => (
          <span
            key={t.texto}
            className={`dt-nuvem-tag whitespace-nowrap rounded-full border font-semibold tracking-tight ${TAMANHO[t.peso]} ${
              t.destaque
                ? "border-[#fde68a]/60 bg-[#fde68a]/15 text-[#fde68a]"
                : "border-white/25 bg-white/[0.07] text-white/90"
            }`}
            style={{ animationDelay: `${(i * 0.45).toFixed(2)}s` }}
          >
            {t.texto}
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

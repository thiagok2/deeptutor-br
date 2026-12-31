/**
 * Fork (EduTrilha): aviso "em desenvolvimento" com a data do último build: selo no rodapé e, no celular, na barra do
 * alto. Não captura cliques nem atrapalha a leitura. `NEXT_PUBLIC_BUILD_DATE`
 * entra na construção da imagem (Dockerfile/Action); `NEXT_PUBLIC_MARCA_DESENVOLVIMENTO=0` desliga.
 */
export function formatarBuild(iso: string | undefined): string {
  if (!iso) return "data do build indisponível";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "data do build indisponível";
  const partes = new Intl.DateTimeFormat("pt-BR", {
    timeZone: "America/Maceio",
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  }).format(d);
  return partes.replace(",", " às");
}

/** Data curta para o rodapé: "10/12 14:30". */
export function formatarBuildCurto(iso: string | undefined): string {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return "";
  return new Intl.DateTimeFormat("pt-BR", {
    timeZone: "America/Maceio",
    day: "2-digit",
    month: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  })
    .format(d)
    .replace(",", "");
}

/** Selo discreto dentro do rodapé (não flutua sobre os outros itens). */
export function SeloDeBuild() {
  if (process.env.NEXT_PUBLIC_MARCA_DESENVOLVIMENTO === "0") return null;
  const curto = formatarBuildCurto(process.env.NEXT_PUBLIC_BUILD_DATE);
  return (
    <span title={`Em desenvolvimento · build de ${formatarBuild(process.env.NEXT_PUBLIC_BUILD_DATE)}`} className="whitespace-nowrap opacity-80">
      Em desenvolvimento{curto ? <span className="et-rodape-build">{` · build ${curto}`}</span> : null}
    </span>
  );
}

/**
 * Selo pequeno "Em desenvolvimento" na barra do celular, onde não há rodapé. Substituiu a marca d'água diagonal que
 * cobria a tela toda (pedido de 24/12); no computador o rodapé já traz o SeloDeBuild. Abaixo de 640 px some também
 * da barra, para sobrar espaço (spec 20261231-1253 D4).
 */
export function MarcaDeDesenvolvimento({ className = "" }: { className?: string }) {
  if (process.env.NEXT_PUBLIC_MARCA_DESENVOLVIMENTO === "0") return null;
  return (
    <span
      aria-hidden="true"
      className={`marca-dev pointer-events-none max-sm:hidden select-none whitespace-nowrap rounded-full border border-[#2563eb]/20 bg-[#2563eb]/[0.06] px-2 py-0.5 text-[10px] font-semibold uppercase tracking-[0.08em] text-[#1e3a8a]/70 dark:text-[#93b4ff]/80 ${className}`}
    >
      Em desenvolvimento
    </span>
  );
}

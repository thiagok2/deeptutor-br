/**
 * Fork (EduTrilha): marca d'água "em desenvolvimento" com a data do último build, em toda tela
 * (inclusive o login). Não captura cliques nem atrapalha a leitura. `NEXT_PUBLIC_BUILD_DATE`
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
      Em desenvolvimento{curto ? ` · build ${curto}` : ""}
    </span>
  );
}

/** Marca d'água diagonal, pequena o bastante para caber inteira em qualquer tela. */
export function MarcaDeDesenvolvimento() {
  if (process.env.NEXT_PUBLIC_MARCA_DESENVOLVIMENTO === "0") return null;
  return (
    <div aria-hidden="true" className="marca-dev pointer-events-none fixed inset-0 z-[60] flex select-none items-center justify-center overflow-hidden">
      <span className="-rotate-[20deg] whitespace-nowrap text-[clamp(20px,5vw,56px)] font-black uppercase tracking-[0.2em] text-[#1e3a8a] opacity-[0.05] dark:text-white">
        Em desenvolvimento
      </span>
    </div>
  );
}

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

export function MarcaDeDesenvolvimento() {
  if (process.env.NEXT_PUBLIC_MARCA_DESENVOLVIMENTO === "0") return null;
  const build = formatarBuild(process.env.NEXT_PUBLIC_BUILD_DATE);
  return (
    <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-[60] select-none overflow-hidden">
      <div className="absolute inset-0 flex items-center justify-center">
        <span className="-rotate-[24deg] whitespace-nowrap text-[clamp(40px,9vw,120px)] font-black uppercase tracking-widest text-[#1e3a8a] opacity-[0.05] dark:text-white">
          Em desenvolvimento
        </span>
      </div>
      <div className="absolute bottom-1 left-1/2 -translate-x-1/2 rounded-full bg-[var(--background)]/80 px-2.5 py-0.5 text-[10.5px] text-[var(--muted-foreground)] ring-1 ring-[var(--border)]">
        Em desenvolvimento · build de {build}
      </div>
    </div>
  );
}

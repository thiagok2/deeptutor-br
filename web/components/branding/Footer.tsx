import Link from "next/link";
import { LogoMark } from "@/components/branding/Logo";
import { SeloDeBuild } from "@/features/edutrilha/MarcaDeDesenvolvimento";
import { LinkDoEduTrilha } from "@/features/edutrilha/LinkDoEduTrilha";

/**
 * Single-row, compact by design — mounted in AppShell (so it sits under every
 * workspace/utility page, chat included) and on the About and auth pages. A
 * tall multi-row footer would permanently eat into the chat composer's
 * vertical space; this one costs about one line.
 *
 * Tons: padrão (claro), `onDark` (sobre o fundo do login) e `brand` (a faixa
 * azul do EduTrilha no rodapé do Tutor).
 */
export function Footer({
  onDark = false,
  brand = false,
}: {
  onDark?: boolean;
  brand?: boolean;
}) {
  const light = !onDark && !brand;
  return (
    // fork (EduTrilha): et-rodape* deixa o rodapé numa linha no tablet (theme.css, spec 20261231-1253 D4).
    <footer
      className={`et-rodape w-full shrink-0 border-t ${
        brand
          ? "border-[#dbe6fb] bg-gradient-to-r from-[#f7faff] via-[#eef4ff] to-[#e3ecfd] dark:border-[#1e3a8a]/40 dark:from-[#1e3a8a]/30 dark:to-[#1e3a8a]/10"
          : onDark
            ? "border-white/15"
            : "border-[var(--border)]"
      }`}
    >
      <div
        className={`mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-x-4 gap-y-1.5 px-4 py-2 text-xs ${
          light ? "text-[var(--muted-foreground)]" : brand ? "text-[#3b5590] dark:text-[#bfd3ff]" : "text-white/75"
        }`}
      >
        <div
          className={`flex items-center gap-1.5 ${light ? "text-[var(--foreground)]" : brand ? "text-[#1e3a8a] dark:text-white" : "text-white"}`}
        >
          <LogoMark size={brand ? 18 : 14} />
          <span className="tracking-tight">
            <span className="font-black">EduTrilha</span> Tutor
          </span>
          {brand ? (
            <span className="et-rodape-lema ml-1 hidden text-[#64748b] sm:inline">· Trilhas do saber</span>
          ) : null}
        </div>

        <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
          <SeloDeBuild />
          <span className="et-rodape-copyright">© 2026 EduTrilha Tutor</span>
          {brand ? (
            <>
              {/* fork (EduTrilha): entra já logado quando a conta é vinculada (spec 20261223-0815). */}
              <LinkDoEduTrilha className="hover:text-[#1e3a8a] hover:underline">EduTrilha ↗</LinkDoEduTrilha>
              <a
                href={process.env.NEXT_PUBLIC_OBSERVATORIO_URL || "https://edutrilha.com.br/observatorio"}
                target="_blank"
                rel="noopener noreferrer"
                title="Abrir o Observatório: os números públicos de cada rede de Alagoas"
                className="hover:text-[#1e3a8a] hover:underline"
              >
                Observatório ↗
              </a>
            </>
          ) : null}
          <Link
            href="/sobre"
            className={light ? "hover:text-[var(--foreground)] hover:underline" : brand ? "hover:text-[#1e3a8a] hover:underline" : "hover:text-white hover:underline"}
          >
            Sobre
          </Link>
        </div>
      </div>
    </footer>
  );
}

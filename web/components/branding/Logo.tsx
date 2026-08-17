/**
 * Colégio Vértice brand mark — replaces the old /logo.png + /banner.png
 * raster pair. Inline SVG using `currentColor` so it adapts to all 4 theme
 * palettes (default, dark, snow, glass) automatically via the surrounding
 * text color, instead of needing a separate logo asset per theme.
 *
 * The mark is a simple ascending "V" (Vértice) whose lowest point is,
 * literally, a vertex — the two-line geometry is the whole brand: no color,
 * no gradient, nothing that could clash with a theme's accent color.
 */

interface LogoMarkProps {
  size?: number;
  className?: string;
}

export function LogoMark({ size = 22, className = "" }: LogoMarkProps) {
  return (
    <svg
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      className={className}
      aria-hidden="true"
    >
      <path
        d="M4 6L12 20L20 6"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

interface LogoProps {
  /** Icon size in px. Wordmark text scales to match via CSS, not this prop. */
  size?: number;
  /** "full" = mark + product name; "mark" = icon only (collapsed rail). */
  variant?: "full" | "mark";
  /** Product name shown next to the mark in "full" variant. This is the
   *  platform's own name (distinct from the school operating an instance
   *  of it — see the About page for that distinction). */
  wordmark?: string;
  className?: string;
  textClassName?: string;
}

export function Logo({
  size = 22,
  variant = "full",
  wordmark = "Tutor Inteligente",
  className = "",
  textClassName = "",
}: LogoProps) {
  if (variant === "mark") {
    return (
      <span className={`inline-flex items-center text-[var(--foreground)] ${className}`}>
        <LogoMark size={size} />
      </span>
    );
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 text-[var(--foreground)] ${className}`}
    >
      <LogoMark size={size} />
      <span
        className={`font-serif text-[15px] font-semibold tracking-tight ${textClassName}`}
      >
        {wordmark}
      </span>
    </span>
  );
}

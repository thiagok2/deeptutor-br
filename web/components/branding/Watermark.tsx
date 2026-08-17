import { LogoMark } from "@/components/branding/Logo";

interface WatermarkProps {
  size?: number;
  /** Positioning offsets for the mark itself, e.g. "-top-24 -left-40". */
  className?: string;
  opacityClassName?: string;
}

/**
 * Oversized, low-opacity corner mark used as institutional decoration.
 * Clipped to the nearest positioned ancestor's own box (`inset-0`) rather
 * than relying on that ancestor's `overflow-hidden` — a page that needs to
 * scroll (like a plain document-flow page) can't set `overflow-hidden` on
 * itself without breaking its own scroll, so the clipping has to live here
 * instead, scoped to a zero-size wrapper the ancestor doesn't have to know
 * about.
 */
export function Watermark({
  size = 560,
  className = "",
  opacityClassName = "opacity-[0.06]",
}: WatermarkProps) {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 overflow-hidden"
    >
      <LogoMark
        size={size}
        className={`absolute text-[var(--foreground)] ${opacityClassName} ${className}`}
      />
    </div>
  );
}

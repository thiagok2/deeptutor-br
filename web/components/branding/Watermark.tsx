interface WatermarkProps {
  size?: number;
  /** Positioning offsets for the mark itself, e.g. "-top-24 -left-40". */
  className?: string;
  opacityClassName?: string;
}

/**
 * Oversized, low-opacity corner mark used as institutional decoration.
 * Renders the full Observatório logotype (public/brand/logo-observatorio.svg)
 * rather than just the icon, so `size` sets the image width and height
 * follows automatically from its intrinsic 780:172 aspect ratio.
 *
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
      {/* eslint-disable-next-line @next/next/no-img-element -- static SVG, no optimization needed */}
      <img
        src="/brand/logo-observatorio.svg"
        alt=""
        width={size}
        height={Math.round((size * 172) / 780)}
        className={`absolute h-auto ${opacityClassName} ${className}`}
        style={{ width: size }}
      />
    </div>
  );
}

/**
 * Meu Tutor EPT brand mark — the globe icon cropped out of
 * /public/brand/logo-observatorio.svg (the Observatório header logotype).
 * Fixed brand colors, not `currentColor` — unlike the old ascending-"V"
 * mark, this one doesn't auto-adapt across theme palettes.
 */

interface LogoMarkProps {
  size?: number;
  className?: string;
}

export function LogoMark({ size = 22, className = "" }: LogoMarkProps) {
  return (
    <svg
      viewBox="12 12 109 108"
      width={size}
      height={size}
      fill="none"
      className={className}
      aria-hidden="true"
    >
      <mask
        id="logoMarkMask"
        style={{ maskType: "alpha" }}
        maskUnits="userSpaceOnUse"
        x="12"
        y="12"
        width="109"
        height="108"
      >
        <path
          d="M105.086 104.318C84.5322 125.276 50.438 125.169 28.9349 104.08C7.43173 82.9908 6.6625 48.9051 27.2167 27.9474C47.771 6.98961 81.8652 7.09611 103.368 28.1852C124.871 49.2744 125.641 83.3601 105.086 104.318Z"
          fill="white"
        />
      </mask>
      <g mask="url(#logoMarkMask)">
        <path
          d="M117.069 61.8797C116.324 56.2592 114.115 50.9901 110.354 46.6465C98.6687 33.1529 76.4495 33.697 60.7264 47.8613C45.0035 62.0257 41.7302 84.4465 53.4152 97.9401C54.0592 98.6836 54.7375 99.382 55.4426 100.04C55.0658 99.8274 54.6897 99.6102 54.317 99.3839C34.6333 87.4335 28.1954 61.4613 39.938 41.3735C51.6806 21.2856 77.1571 14.6891 96.8408 26.6395C109.524 34.3398 116.705 47.8617 117.069 61.8797Z"
          fill="#BCDDFF"
        />
        <path
          d="M78.5939 17.4672C71.5145 16.6524 64.4147 17.7299 57.9682 20.9849C37.9527 31.0915 31.8155 58.3282 44.2602 81.8188C56.705 105.309 83.0192 116.159 103.035 106.053C104.136 105.497 105.195 104.888 106.211 104.231C105.838 104.623 105.459 105.012 105.071 105.395C84.4873 125.719 50.8748 125.614 29.9951 105.16C9.11547 84.7061 8.87548 51.6496 29.4588 31.3259C42.7244 18.2278 61.4011 13.6162 78.5939 17.4672Z"
          fill="#54A9FF"
        />
        <path
          d="M117.101 76.4988C117.84 69.4058 116.651 62.2976 113.253 55.8492C102.702 35.8318 74.8863 29.7564 51.1255 42.2804C27.3648 54.8043 16.6565 81.1851 27.2074 101.203C27.7875 102.303 28.4206 103.361 29.1015 104.376C28.6979 104.004 28.297 103.626 27.9022 103.238C6.93948 82.6792 6.61246 49.019 27.1716 28.0562C47.7309 7.09342 81.391 6.76647 102.354 27.3257C115.865 40.5769 120.803 59.2703 117.101 76.4988Z"
          fill="#0069E1"
        />
      </g>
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
  wordmark = "Meu Tutor EPT",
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

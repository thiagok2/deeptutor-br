/**
 * O símbolo do EduTrilha: o "E" em degraus, branco, num quadrado arredondado
 * com degradê azul. Mesmo desenho de `assets/favicon.svg` (fonte: sis2tea-frontend).
 */

interface EduTrilhaMarkProps {
  size?: number;
  className?: string;
}

export function EduTrilhaMark({ size = 22, className = "" }: EduTrilhaMarkProps) {
  return (
    <svg
      viewBox="0 0 512 512"
      width={size}
      height={size}
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="eduTrilhaMarkGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#1E40AF" />
          <stop offset="100%" stopColor="#3B82F6" />
        </linearGradient>
      </defs>
      <rect width="512" height="512" rx="112" fill="url(#eduTrilhaMarkGrad)" />
      <rect x="150" y="140" width="48" height="232" rx="24" fill="#ffffff" />
      <rect x="230" y="140" width="140" height="48" rx="24" fill="#ffffff" />
      <rect x="230" y="232" width="96" height="48" rx="24" fill="#ffffff" />
      <rect x="230" y="324" width="140" height="48" rx="24" fill="#ffffff" />
    </svg>
  );
}

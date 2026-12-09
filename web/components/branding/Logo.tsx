/**
 * Marca do EduTrilha Tutor: o símbolo do EduTrilha (o "E" em degraus) e o nome,
 * com "Tutor" em azul. A fonte da marca está em features/edutrilha/brand.
 */
import { EduTrilhaMark } from "@/features/edutrilha/brand/EduTrilhaMark";

interface LogoMarkProps {
  size?: number;
  className?: string;
}

export function LogoMark({ size = 22, className = "" }: LogoMarkProps) {
  return <EduTrilhaMark size={size} className={className} />;
}

interface LogoProps {
  /** Icon size in px. Wordmark text scales to match via CSS, not this prop. */
  size?: number;
  /** "full" = mark + product name; "mark" = icon only (collapsed rail). */
  variant?: "full" | "mark";
  className?: string;
  textClassName?: string;
}

export function Logo({
  size = 22,
  variant = "full",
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
      <span className={`text-[15px] tracking-tight ${textClassName}`}>
        <span className="font-black">EduTrilha</span>{" "}
        <span className="font-normal text-[var(--primary)]">Tutor</span>
      </span>
    </span>
  );
}

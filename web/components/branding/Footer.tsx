import Link from "next/link";
import { Facebook, Instagram, MessageCircle, Youtube } from "lucide-react";
import { LogoMark } from "@/components/branding/Logo";

// Placeholder handles — the school is fictional, so these intentionally
// don't resolve anywhere real. Kept here only so the footer reads as
// "complete" rather than empty; swap for real profiles if the institution
// ever gets actual social accounts.
const SOCIAL_LINKS = [
  { icon: Instagram, label: "Instagram", href: "#" },
  { icon: Facebook, label: "Facebook", href: "#" },
  { icon: Youtube, label: "YouTube", href: "#" },
  { icon: MessageCircle, label: "WhatsApp", href: "#" },
];

/**
 * Single-row, compact by design — this is mounted globally in AppShell (so
 * it's present under every workspace/utility page, chat included) as well
 * as standalone on the About and auth pages. A tall multi-row footer would
 * permanently eat into the chat composer's vertical space; this one costs
 * about one line.
 */
export function Footer() {
  return (
    <footer className="w-full shrink-0 border-t border-[var(--border)]">
      <div className="mx-auto flex max-w-4xl flex-wrap items-center justify-between gap-x-4 gap-y-1.5 px-4 py-2 text-xs text-[var(--muted-foreground)]">
        <div className="flex items-center gap-1.5 text-[var(--foreground)]">
          <LogoMark size={14} />
          <span className="font-serif font-semibold tracking-tight">
            Tutor Inteligente
          </span>
          <span className="text-[var(--muted-foreground)]">
            · Colégio Vértice
          </span>
        </div>

        <div className="flex items-center gap-3">
          {SOCIAL_LINKS.map(({ icon: Icon, label, href }) => (
            <a
              key={label}
              href={href}
              aria-label={label}
              className="text-[var(--muted-foreground)] transition-colors hover:text-[var(--primary)]"
            >
              <Icon size={14} strokeWidth={1.8} />
            </a>
          ))}
          <span>© 2026 Colégio Vértice</span>
          <Link href="/about" className="hover:text-[var(--foreground)] hover:underline">
            Sobre
          </Link>
        </div>
      </div>
    </footer>
  );
}

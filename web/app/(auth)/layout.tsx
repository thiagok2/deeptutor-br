import { Footer } from "@/components/branding/Footer";
import { Watermark } from "@/components/branding/Watermark";

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="relative flex h-screen flex-col overflow-y-auto bg-[var(--background)] [scrollbar-gutter:stable]">
      {/* Subtle institutional watermark, same treatment as the book-card
          diagonal pattern in BookLibrary.tsx — decoration only. */}
      <Watermark
        size={640}
        className="-bottom-32 -right-32"
        opacityClassName="opacity-[0.07]"
      />
      <div className="relative flex flex-1 items-center justify-center py-10">
        {children}
      </div>
      <Footer />
    </div>
  );
}

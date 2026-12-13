import { Footer } from "@/components/branding/Footer";
import { NuvemDeCapacidades } from "@/features/edutrilha/brand/NuvemDeCapacidades";

/**
 * Entrada (login e cadastro): o fundo e o cartão do login do EduTrilha. O fundo
 * é escuro, então o que fica sobre ele (título, rodapé) é branco; o cartão do
 * formulário continua claro.
 */
export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div
      className="relative flex h-screen flex-col overflow-y-auto bg-[#0f172a] bg-cover bg-center [scrollbar-gutter:stable]"
      style={{ backgroundImage: "url(/brand/login-bg.svg)" }}
    >
      <NuvemDeCapacidades />
      <div className="relative flex flex-1 items-center justify-center py-10">
        {children}
      </div>
      <Footer onDark />
    </div>
  );
}

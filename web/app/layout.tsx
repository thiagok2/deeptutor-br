import type { Metadata, Viewport } from "next";
import { Geist, Lora } from "next/font/google";
import "./globals.css";
import "@/features/edutrilha/theme.css";
import "@/features/ui-layout/classic/classic.css";
import "@/features/ui-layout/modern/modern.css";
import ThemeScript from "@/components/ThemeScript";
import ToastViewport from "@/components/common/ToastViewport";
import MotionProvider from "@/components/common/MotionProvider";
import SettingsReturnTracker from "@/components/settings/SettingsReturnTracker";
import { WorkspaceNavigation } from "@/components/workspaces/WorkspaceNavigation";
import { AppShellProvider } from "@/context/AppShellContext";
import { MarcaDeDesenvolvimento } from "@/features/edutrilha/MarcaDeDesenvolvimento";
import { I18nClientBridge } from "@/i18n/I18nClientBridge";

// Geist matches the public site (deeptutor.info) and stays crisp at the
// small UI sizes the composer/toolbars use, unlike the rounder Jakarta.
const fontSans = Geist({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-sans",
});

const fontSerif = Lora({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-serif",
  // Only the few editorial surfaces use it; preloading it on every route
  // charged ~37 KB to the knowledge and settings pages that never render it.
  preload: false,
});

export const viewport: Viewport = { interactiveWidget: "resizes-content" };

// A prévia do link (WhatsApp, redes, e-mail) precisa de endereço completo: defina
// SITE_URL (ex.: o domínio do Tutor) no serviço. Sem ela, fica só título e texto.
const SITE_URL = process.env.SITE_URL?.replace(/\/$/, "");
const SHARE_TITLE = "EduTrilha Tutor · Cada estudante, uma trilha. Cada trilha, uma conquista.";
const SHARE_TEXT = "Trilhas do saber: parceiro do professor na aprendizagem.";

export const metadata: Metadata = {
  title: "EduTrilha Tutor",
  description: "Trilhas do saber: parceiro na aprendizagem",
  ...(SITE_URL
    ? {
        metadataBase: new URL(SITE_URL),
        openGraph: {
          type: "website",
          siteName: "EduTrilha Tutor",
          locale: "pt_BR",
          title: SHARE_TITLE,
          description: SHARE_TEXT,
          images: [{ url: "/og-image.jpg", width: 1200, height: 630, alt: SHARE_TITLE }],
        },
        twitter: {
          card: "summary_large_image" as const,
          title: SHARE_TITLE,
          description: SHARE_TEXT,
          images: ["/og-image.jpg"],
        },
      }
    : {}),
  icons: {
    icon: [
      { url: "/favicon.svg", type: "image/svg+xml" },
      { url: "/brand/favicon-16x16.png", sizes: "16x16", type: "image/png" },
      { url: "/brand/favicon-32x32.png", sizes: "32x32", type: "image/png" },
    ],
    apple: "/brand/apple-touch-icon.png",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="pt-BR"
      suppressHydrationWarning
      data-scroll-behavior="smooth"
      className={`${fontSans.variable} ${fontSerif.variable}`}
    >
      <head>
        <ThemeScript />
      </head>
      <body
        className="font-sans bg-[var(--background)] text-[var(--foreground)]"
        suppressHydrationWarning
      >
        <AppShellProvider>
          <SettingsReturnTracker />
          <WorkspaceNavigation />
          <MotionProvider>
            <I18nClientBridge>{children}</I18nClientBridge>
          </MotionProvider>
          <ToastViewport />
          <MarcaDeDesenvolvimento />
        </AppShellProvider>
      </body>
    </html>
  );
}

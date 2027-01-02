"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  Suspense,
} from "react";
import Image from "next/image";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu } from "lucide-react";
import { PageChromeProvider } from "./PageChrome";
import { CabecalhoIdentidade } from "@/features/edutrilha/identidade/CabecalhoIdentidade";
import { Footer } from "@/components/branding/Footer";
import { SHOW_UPSTREAM_LINKS } from "@/features/edutrilha/upstream-links";
import { BrandBackdrop } from "@/features/edutrilha/brand/BrandBackdrop";
import { FaixaVerComo } from "@/features/edutrilha/VerComo";
import { MarcaDeDesenvolvimento } from "@/features/edutrilha/MarcaDeDesenvolvimento";
import { NovidadesDaVersao } from "@/features/edutrilha/novidades/NovidadesDaVersao";
import { FaleComAEquipe } from "@/features/edutrilha/mensagens/FaleComAEquipe";
import { useTranslation } from "react-i18next";
import { useDevice } from "@/hooks/useDevice";
import { ModelGoPromoCard } from "@/components/sidebar/ModelGoPromoCard";
import type { ReactNode } from "react";
import { NomeDoTutor } from "@/features/edutrilha/brand/NomeDoTutor";

/* Lets the sidebar dismiss the drawer after a nav click without every layout
   threading a callback down through WorkspaceSidebar/UtilitySidebar. Null on
   desktop and anywhere outside AppShell, so `drawer?.close()` is a no-op there
   rather than a crash. */
const SidebarDrawerContext = createContext<{ close: () => void } | null>(null);

export function useSidebarDrawer() {
  return useContext(SidebarDrawerContext);
}

interface AppShellProps {
  /** The route group's sidebar (workspace or utility). */
  sidebar: ReactNode;
  /** Bar above the page (the layout variant decides what, if anything). */
  pageBar?: ReactNode;
  homeHref?: string;
  children: ReactNode;
}

/**
 * The app frame, shared by the (workspace) and (utility) route groups.
 *
 * Two layouts, picked by width:
 *
 *   >= 768px  sidebar and content are siblings in a flex row — unchanged from
 *             what this app has always rendered.
 *   <  768px  the sidebar leaves the flow entirely and becomes an overlay
 *             drawer behind a scrim, with a compact top bar owning the toggle.
 *             A 220px fixed column against a 390px viewport leaves 170px of
 *             content, and the overflow is clipped rather than scrollable.
 *
 * The split is expressed in CSS (`max-md:` / `md:`), not in `useDevice()`, so
 * the very first server-rendered paint is already correct on a phone. JS only
 * owns the part that is stateful anyway: whether the drawer is open.
 */
export default function AppShell({ sidebar, pageBar, children, homeHref = "/" }: AppShellProps) {
  const { t } = useTranslation();
  const pathname = usePathname();
  const { isMobile } = useDevice();
  const [drawerOpen, setDrawerOpen] = useState(false);
  // fork (EduTrilha): a altura do topo vira a variável --et-topo-altura no <main>. Na conversa o topo fica por cima e
  // a rolagem começa abaixo dele (theme.css, .et-topo): as mensagens passam por trás do vidro.
  const topoRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const topo = topoRef.current;
    const main = topo?.parentElement;
    if (!topo || !main || typeof ResizeObserver === "undefined") return;
    const medir = () => main.style.setProperty("--et-topo-altura", `${topo.offsetHeight}px`);
    medir();
    const observador = new ResizeObserver(medir);
    observador.observe(topo);
    return () => observador.disconnect();
  }, []);

  const close = useCallback(() => setDrawerOpen(false), []);

  // Any route change hands the screen back to the content. Compared during
  // render rather than in an effect (same pattern as SessionViewerPanel's
  // session reset) so the drawer never paints open over the new route.
  const [trackedPathname, setTrackedPathname] = useState(pathname);
  if (trackedPathname !== pathname) {
    setTrackedPathname(pathname);
    setDrawerOpen(false);
  }

  useEffect(() => {
    if (!drawerOpen) return;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") setDrawerOpen(false);
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [drawerOpen]);

  return (
    <SidebarDrawerContext.Provider value={{ close }}>
      {/* dvh, not vh: iOS Safari's 100vh includes the retracted address bar, so
          a vh-sized shell pushes the composer under it. */}
      <div data-desktop-shell className="flex h-dvh overflow-hidden">
        {drawerOpen ? (
          <div
            onClick={close}
            aria-hidden
            className="fixed inset-0 z-40 bg-black/40 md:hidden"
          />
        ) : null}

        {/* `inert` (not just translate-x) while closed: a drawer parked
            off-screen still holds ~20 focusable nav items, and without this
            Tab walks the user into a sidebar they cannot see. This is the
            half `max-md:` cannot express, hence useDevice(). */}
        <div
          data-desktop-sidebar
          inert={isMobile && !drawerOpen ? true : undefined}
          className={`max-md:fixed max-md:inset-y-0 max-md:left-0 max-md:z-50 max-md:shadow-xl max-md:transition-transform max-md:duration-200 max-md:ease-out ${
            drawerOpen ? "max-md:translate-x-0" : "max-md:-translate-x-full"
          }`}
        >
          {sidebar}
        </div>

        <main
          data-desktop-main
          className="relative isolate flex min-w-0 flex-1 flex-col overflow-hidden bg-[var(--background)]"
        >
          <BrandBackdrop />
          <FaleComAEquipe />
          <NovidadesDaVersao />
          <div className="flex h-11 shrink-0 items-center gap-1 border-b border-[var(--border)] px-2 md:hidden">
            <button
              type="button"
              onClick={() => setDrawerOpen(true)}
              aria-label={t("Open navigation")}
              aria-expanded={drawerOpen}
              className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-[var(--muted-foreground)] transition-colors hover:bg-[var(--muted)]/55 hover:text-[var(--foreground)]"
            >
              <Menu size={18} strokeWidth={1.7} />
            </button>
            <Link href={homeHref} className="flex items-center gap-1.5">
              <Image
                src="/brand/color-logo.png"
                alt="EduTrilha Tutor"
                width={20}
                height={20}
                className="h-5 w-5"
              />
              <NomeDoTutor className="text-[16px]" />
            </Link>
            <MarcaDeDesenvolvimento className="ml-auto mr-20" />
          </div>

          {/* The bar and the page share slots: a page header hands its
              actions up into the bar (see PageChrome). */}
          <PageChromeProvider>
            {/* fork (EduTrilha): o topo como vidro (branco translúcido e desfoque), para não cortar a folha da conversa. */}
            <div ref={topoRef} className="et-topo">
              <FaixaVerComo />
              {/* Uma linha só no computador: "Chat / título" à esquerda, o logo no meio, ações e nome à direita. */}
              <div className="et-topo-linha">
                {pageBar}
                <CabecalhoIdentidade />
              </div>
            </div>
            <div className="min-h-0 flex-1 overflow-hidden">
              <Suspense fallback={<div aria-busy="true" className="h-full bg-[var(--background)]" />}>
                {children}
              </Suspense>
            </div>
          </PageChromeProvider>
          {/* fork (EduTrilha): no celular o rodapé some, para sobrar espaço para a conversa. Com mouse, ele só aparece
              quando o ponteiro chega na borda de baixo ou o teclado entra nele (theme.css, .et-rodape-area). */}
          <div className="et-rodape-area shrink-0 max-md:hidden">
            <div aria-hidden="true" className="et-rodape-sensor" />
            <Footer brand />
          </div>
        </main>
        {SHOW_UPSTREAM_LINKS && <ModelGoPromoCard />}
      </div>
    </SidebarDrawerContext.Provider>
  );
}

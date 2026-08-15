import i18n, { type Resource } from "i18next";
import { initReactI18next } from "react-i18next";

import enApp from "@/locales/en/app.json";
import ptBRApp from "@/locales/pt-BR/app.json";

export type AppLanguage = "en" | "zh" | "pt-BR";

// pt-BR is this fork's default — normalize unrecognized/absent values to it
// instead of "en" so a fresh browser with no stored/backend preference lands
// in Portuguese.
export function normalizeLanguage(lang: unknown): AppLanguage {
  if (!lang) return "pt-BR";
  const s = String(lang).toLowerCase();
  if (s === "zh" || s === "cn" || s === "chinese") return "zh";
  if (s === "en" || s === "english") return "en";
  if (s === "pt-br" || s === "pt_br" || s === "pt" || s === "portuguese")
    return "pt-BR";
  return "pt-BR";
}

let _initialized = false;

export function initI18n(language?: unknown) {
  if (_initialized) return i18n;

  // en and pt-BR are bundled eagerly (pt-BR is the default, en is the
  // universal fallback for any key gap); zh stays lazy-loaded via
  // ensureLanguage() since it's an opt-in secondary language.
  const resources: Resource = {
    en: { app: enApp },
    "pt-BR": { app: ptBRApp },
  };

  i18n.use(initReactI18next).init({
    resources,
    lng: normalizeLanguage(language),
    fallbackLng: "en",
    // Use a single default namespace to keep lookups simple.
    // We intentionally keep keySeparator disabled so keys like "Generating..." remain valid.
    defaultNS: "app",
    ns: ["app"],
    keySeparator: false,
    interpolation: {
      escapeValue: false,
    },
    returnEmptyString: false,
    returnNull: false,
  });

  _initialized = true;
  return i18n;
}

export async function ensureLanguage(language: AppLanguage) {
  if (i18n.hasResourceBundle(language, "app")) return;
  if (language === "zh") {
    const zhApp = (await import("@/locales/zh/app.json")).default;
    i18n.addResourceBundle("zh", "app", zhApp, true, true);
  } else if (language === "pt-BR") {
    const ptBRApp = (await import("@/locales/pt-BR/app.json")).default;
    i18n.addResourceBundle("pt-BR", "app", ptBRApp, true, true);
  }
}

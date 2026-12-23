import type { MetadataRoute } from "next";

/** fork (EduTrilha): a única página pública e indexável do Tutor (spec 20261223-0815, requisito 5). */
const SITE_URL = (process.env.SITE_URL || "https://tutor.edutrilha.com.br").replace(/\/$/, "");

export default function sitemap(): MetadataRoute.Sitemap {
  return [{ url: `${SITE_URL}/sobre`, changeFrequency: "monthly", priority: 1 }];
}

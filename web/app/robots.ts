import type { MetadataRoute } from "next";

/** fork (EduTrilha): só a página Sobre é para os buscadores; o resto do Tutor exige login. */
const SITE_URL = (process.env.SITE_URL || "https://tutor.edutrilha.com.br").replace(/\/$/, "");

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [{ userAgent: "*", allow: ["/sobre"], disallow: ["/"] }],
    sitemap: `${SITE_URL}/sitemap.xml`,
  };
}

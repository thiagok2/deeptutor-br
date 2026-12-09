/**
 * Gera as imagens da marca em public/brand/ a partir dos SVGs do EduTrilha
 * (features/edutrilha/brand/assets). Os nomes dos arquivos são os do upstream,
 * para as telas dele carregarem a marca nova sem edição.
 *
 *   node scripts/build-brand-images.mjs
 *
 * O texto é desenhado com a fonte do sistema (sharp/librsvg).
 */
import { copyFileSync, readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const assets = path.join(root, "features/edutrilha/brand/assets");
const out = path.join(root, "public/brand");

export const BLUE = "#2563EB";
const FONT =
  "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', Roboto, Helvetica, Arial, sans-serif";

/** Os degraus do "E", sem o quadrado, numa cor só. */
const steps = (fill) => `
  <rect x="150" y="140" width="48" height="232" rx="24" fill="${fill}"/>
  <rect x="230" y="140" width="140" height="48" rx="24" fill="${fill}"/>
  <rect x="230" y="232" width="96" height="48" rx="24" fill="${fill}"/>
  <rect x="230" y="324" width="140" height="48" rx="24" fill="${fill}"/>`;

/** Só os degraus, cortados rente: serve de símbolo monocromático. */
const monoMark = (fill) =>
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="140 130 240 252">${steps(fill)}</svg>`;

/** "EduTrilha" em peso 900 e "Tutor" em peso normal, na mesma cor. */
const word = (fill, width, height) => `
<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 1200 300">
  <text x="0" y="215" font-family="${FONT}" font-size="190" letter-spacing="-5" fill="${fill}">
    <tspan font-weight="900">EduTrilha</tspan><tspan font-weight="400" dx="30">Tutor</tspan>
  </text>
</svg>`;

/** Símbolo colorido ao lado da palavra, para a versão "full". */
async function full(fill) {
  const mark = await sharp(path.join(assets, "favicon.svg"))
    .resize(300, 300)
    .png()
    .toBuffer();
  const text = await sharp(Buffer.from(word(fill, 1200, 300))).png().toBuffer();
  return sharp({
    create: { width: 1600, height: 313, channels: 4, background: { r: 0, g: 0, b: 0, alpha: 0 } },
  })
    .composite([
      { input: mark, left: 0, top: 6 },
      { input: await sharp(text).resize({ height: 270 }).toBuffer(), left: 330, top: 22 },
    ])
    .png();
}

const png = (svg, size) =>
  sharp(typeof svg === "string" ? Buffer.from(svg) : svg, { density: 384 })
    .resize(size.width, size.height, { fit: "contain", background: { r: 0, g: 0, b: 0, alpha: 0 } })
    .png();

const mark = readFileSync(path.join(assets, "favicon.svg"));

await png(mark, { width: 512, height: 512 }).toFile(path.join(out, "color-logo.png"));
// Só há tema claro por enquanto: o símbolo colorido serve também onde o upstream usa o preto.
await png(mark, { width: 512, height: 512 }).toFile(path.join(out, "black-logo.png"));
await png(word(BLUE, 1200, 300), { width: 1200, height: 300 }).toFile(path.join(out, "color-word.png"));
await png(word("#000000", 1200, 300), { width: 1200, height: 300 }).toFile(path.join(out, "black-word.png"));
await (await full(BLUE)).toFile(path.join(out, "color-full.png"));
await (await full("#000000")).toFile(path.join(out, "black-full.png"));
await png(mark, { width: 16, height: 16 }).toFile(path.join(out, "favicon-16x16.png"));
await png(mark, { width: 32, height: 32 }).toFile(path.join(out, "favicon-32x32.png"));
await png(mark, { width: 180, height: 180 }).toFile(path.join(out, "apple-touch-icon.png"));
copyFileSync(path.join(assets, "favicon.svg"), path.join(root, "public/favicon.svg"));
// Cópias na raiz de public/: navegadores pedem /apple-touch-icon.png e /favicon-*.png direto.
for (const name of ["favicon-16x16.png", "favicon-32x32.png", "apple-touch-icon.png"]) {
  copyFileSync(path.join(out, name), path.join(root, "public", name));
}
copyFileSync(path.join(assets, "login-bg.svg"), path.join(out, "login-bg.svg"));
copyFileSync(path.join(assets, "fundo-claro.svg"), path.join(out, "fundo-claro.svg"));
console.log("Imagens da marca geradas em public/brand/");
copyFileSync(path.join(assets, "logo.svg"), path.join(out, "logo.svg"));

// Imagem de prévia do link (WhatsApp, redes, e-mail): 1200x630, menos de 300 KB.
const trilhaPrevia = (y, dy) =>
  `<path d="M-20,${y} C260,${y - dy} 520,${y + dy} 820,${y - 6} S1180,${y - dy} 1240,${y - 30}" fill="none" stroke="#ffffff" stroke-opacity="0.45" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 18"/>`;
const og = `
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1e3a8a"/><stop offset="55%" stop-color="#2563eb"/><stop offset="100%" stop-color="#3b82f6"/>
    </linearGradient>
    <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E40AF"/><stop offset="100%" stop-color="#3B82F6"/>
    </linearGradient>
    <filter id="b"><feGaussianBlur stdDeviation="60"/></filter>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <circle cx="1020" cy="90" r="190" fill="#93c5fd" opacity="0.30" filter="url(#b)"/>
  <circle cx="120" cy="560" r="170" fill="#6366f1" opacity="0.30" filter="url(#b)"/>
  ${trilhaPrevia(560, 36)}
  ${trilhaPrevia(95, -26)}
  <circle cx="1088" cy="574" r="30" fill="#ffffff" fill-opacity="0.22"/>
  <polygon points="1088,556 1095,570 1111,573 1099,583 1102,599 1088,591 1074,599 1077,583 1065,573 1081,570" fill="#fbbf24"/>
  <rect x="526" y="62" width="148" height="148" rx="38" fill="#ffffff"/>
  <g transform="translate(526,62) scale(0.2890625)">
    <rect x="150" y="140" width="48" height="232" rx="24" fill="url(#g)"/>
    <rect x="230" y="140" width="140" height="48" rx="24" fill="url(#g)"/>
    <rect x="230" y="232" width="96" height="48" rx="24" fill="url(#g)"/>
    <rect x="230" y="324" width="140" height="48" rx="24" fill="url(#g)"/>
  </g>
  <text x="600" y="342" text-anchor="middle" font-family="${FONT}" font-size="112" fill="#ffffff" letter-spacing="-3">
    <tspan font-weight="900">EduTrilha</tspan><tspan font-weight="400" dx="22">Tutor</tspan>
  </text>
  <text x="600" y="425" text-anchor="middle" font-family="${FONT}" font-size="38" font-weight="600" fill="#ffffff">Cada estudante, uma trilha.</text>
  <text x="600" y="478" text-anchor="middle" font-family="${FONT}" font-size="38" font-weight="600" fill="#fde68a">Cada trilha, uma conquista.</text>
</svg>`;
await sharp(Buffer.from(og), { density: 96 })
  .jpeg({ quality: 82, mozjpeg: true })
  .toFile(path.join(root, "public/og-image.jpg"));

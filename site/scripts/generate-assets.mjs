import fs from "node:fs";
import path from "node:path";
import sharp from "sharp";
import pngToIco from "png-to-ico";

const root = path.resolve(import.meta.dirname, "..");
const publicDir = path.join(root, "public");
const assetsDir = path.resolve(root, "..", "assets");
fs.mkdirSync(publicDir, { recursive: true });
fs.mkdirSync(assetsDir, { recursive: true });

const LOGO_PATH =
  "M2.5 19A11.5 11.5 0 0 1 21.5 19H18.4A8.4 8.4 0 0 0 5.6 19Z" +
  "M10.5 15A1.5 1.5 0 1 0 13.5 15A1.5 1.5 0 1 0 10.5 15Z" +
  "M4 21.6H20V23.2H4Z";
const VIEWBOX = "0 0 24 24";
const SITE = "https://chethankumar443.github.io/Arc-Specs/";
const BASE = "/Arc-Specs/";
const PAPER = "#f7f4ec";
const PAPER_DEEP = "#ede8dc";
const GREEN = "#123b2c";
const GREEN_DEEP = "#0a2a1f";
const INK = "#1a1917";
const INK_SOFT = "#4e4c46";
const BRASS = "#c19a55";
const BRASS_SOFT = "#e3d2ab";
const MINT = "#c7d9cc";
const RED = "#b03a2a";

const mark = (fill, scale = 0.74) => {
  const tx = 12 - 12 * scale;
  const ty = 12 - 12.6 * scale;
  return `<g transform="translate(${tx.toFixed(2)} ${ty.toFixed(2)}) scale(${scale})"><path d="${LOGO_PATH}" fill="${fill}"/></g>`;
};

/* ---------- favicon.svg ---------- */
const faviconSvg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${VIEWBOX}" width="64" height="64">
  <rect x="0" y="0" width="24" height="24" rx="5.5" fill="${GREEN}"/>
  ${mark(PAPER)}
</svg>
`;
fs.writeFileSync(path.join(publicDir, "favicon.svg"), faviconSvg, "utf8");

const iconSvg = (size) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${VIEWBOX}" width="${size}" height="${size}">
  <rect x="0" y="0" width="24" height="24" fill="${GREEN}"/>
  ${mark(PAPER)}
</svg>`;

async function png(svg, size) {
  return sharp(Buffer.from(svg)).resize(size, size).png().toBuffer();
}

fs.writeFileSync(path.join(publicDir, "icon-192.png"), await png(iconSvg(192), 192));
fs.writeFileSync(path.join(publicDir, "icon-512.png"), await png(iconSvg(512), 512));
fs.writeFileSync(path.join(publicDir, "apple-touch-icon.png"), await png(iconSvg(180), 180));

const icoSizes = await Promise.all([16, 32, 48].map((s) => png(iconSvg(s), s)));
fs.writeFileSync(path.join(publicDir, "favicon.ico"), await pngToIco(icoSizes));

/* ---------- og-image.png (1200 x 630) ---------- */
const ogSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="${PAPER}"/>
  <rect x="0" y="0" width="1200" height="14" fill="${GREEN}"/>
  <g transform="translate(72 66)">
    <rect x="0" y="0" width="104" height="104" rx="24" fill="${GREEN}"/>
    <g transform="translate(24.6 23.7) scale(2.3)"><path d="${LOGO_PATH}" fill="${PAPER}"/></g>
  </g>
  <text x="204" y="122" font-family="Georgia, 'Times New Roman', serif" font-size="58" fill="${INK}">Arc Specs</text>
  <text x="206" y="158" font-family="Arial, Helvetica, sans-serif" font-size="16" letter-spacing="2.4" fill="${GREEN}">RIGHT-SIZED PLANNING · DECISION LEDGER · EVIDENCE</text>
  <text x="72" y="286" font-family="Georgia, 'Times New Roman', serif" font-size="66" fill="${INK}">Spec it right.</text>
  <text x="72" y="358" font-family="Georgia, 'Times New Roman', serif" font-size="66" fill="${GREEN}">Prove every change.</text>
  <line x1="72" y1="410" x2="1128" y2="410" stroke="${GREEN}" stroke-opacity="0.22" stroke-width="1.5"/>
  <text x="72" y="462" font-family="Arial, Helvetica, sans-serif" font-size="23" fill="${INK_SOFT}">A free, MIT-licensed Agent Skill for right-sized planning with DEC-xx/FR-xx</text>
  <text x="72" y="496" font-family="Arial, Helvetica, sans-serif" font-size="23" fill="${INK_SOFT}">traceability, explicit assumptions and evidence over claims.</text>
  <g font-family="Arial, Helvetica, sans-serif" font-size="16" fill="${GREEN}">
    <text x="72" y="566">Quick</text>
    <text x="130" y="566" fill="${BRASS}">/</text>
    <text x="152" y="566">Standard</text>
    <text x="236" y="566" fill="${BRASS}">/</text>
    <text x="258" y="566">Full</text>
    <text x="304" y="566" fill="${BRASS}">/</text>
    <text x="326" y="566">DEC-xx</text>
    <text x="392" y="566" fill="${BRASS}">/</text>
    <text x="414" y="566">verify_specs.py</text>
  </g>
  <text x="1128" y="566" text-anchor="end" font-family="Arial, Helvetica, sans-serif" font-size="16" fill="${INK_SOFT}">chethankumar443.github.io/Arc-Specs</text>
  <circle cx="1098" cy="108" r="70" fill="none" stroke="${BRASS}" stroke-width="2"/>
  <circle cx="1098" cy="108" r="59" fill="none" stroke="${BRASS}" stroke-width="1"/>
  <text x="1098" y="104" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="24" fill="${GREEN}">v2.3.0</text>
  <text x="1098" y="128" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="12" letter-spacing="1.5" fill="${GREEN}">REVIEWED 2026</text>
</svg>`;
await sharp(Buffer.from(ogSvg)).png().toFile(path.join(publicDir, "og-image.png"));

/* ---------- site.webmanifest ---------- */
const manifest = {
  name: "Arc Specs: Spec it right. Prove every change.",
  short_name: "Arc Specs",
  description:
    "Free, MIT-licensed Agent Skill for right-sized planning with a decision ledger, explicit assumptions, deterministic traceability and evidence over claims.",
  start_url: BASE,
  scope: BASE,
  display: "standalone",
  background_color: PAPER,
  theme_color: GREEN,
  icons: [
    { src: "icon-192.png", sizes: "192x192", type: "image/png" },
    { src: "icon-512.png", sizes: "512x512", type: "image/png" },
  ],
};
fs.writeFileSync(path.join(publicDir, "site.webmanifest"), JSON.stringify(manifest, null, 2) + "\n", "utf8");

/* ---------- robots.txt ---------- */
fs.writeFileSync(
  path.join(publicDir, "robots.txt"),
  `# Arc Specs: ${SITE}\nUser-agent: *\nAllow: /\n\nSitemap: ${SITE}sitemap.xml\n# Plain text for assistants: ${SITE}llms.txt\n`,
  "utf8",
);

/* ---------- .nojekyll ---------- */
fs.writeFileSync(path.join(publicDir, ".nojekyll"), "", "utf8");

/* ---------- README assets ---------- */
const readmeBanner = `<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="420" viewBox="0 0 1280 420" role="img" aria-label="Arc Specs: Spec it right. Prove every change.">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="${GREEN_DEEP}"/>
      <stop offset="1" stop-color="${GREEN}"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="420" rx="26" fill="url(#bg)"/>
  <g opacity="0.12" stroke="${PAPER}" stroke-width="1">
    <path d="M0 70H1280M0 140H1280M0 210H1280M0 280H1280M0 350H1280"/>
  </g>
  <g transform="translate(68 62)">
    <rect x="0" y="0" width="122" height="122" rx="28" fill="${PAPER}"/>
    <g transform="translate(28.9 27.8) scale(2.67)"><path d="${LOGO_PATH}" fill="${GREEN}"/></g>
  </g>
  <text x="222" y="118" font-family="Georgia, 'Times New Roman', serif" font-size="64" fill="${PAPER}">Arc Specs</text>
  <text x="224" y="160" font-family="Arial, Helvetica, sans-serif" font-size="17" letter-spacing="3" fill="${BRASS_SOFT}">PLANNING · DECISIONS · TRACEABILITY · EVIDENCE</text>
  <text x="68" y="272" font-family="Georgia, 'Times New Roman', serif" font-size="49" fill="${PAPER}">Spec it right. <tspan fill="${BRASS_SOFT}">Prove every change.</tspan></text>
  <text x="70" y="316" font-family="Arial, Helvetica, sans-serif" font-size="20" fill="${MINT}">A free, MIT-licensed Agent Skill for right-sized planning with a decision ledger.</text>
  <g transform="translate(68 356)" font-family="Arial, Helvetica, sans-serif" font-size="16">
    <rect x="0" y="-22" width="118" height="38" rx="19" fill="${BRASS}"/>
    <text x="59" y="3" text-anchor="middle" fill="${GREEN_DEEP}">Quick</text>
    <rect x="132" y="-22" width="148" height="38" rx="19" fill="none" stroke="${MINT}" stroke-opacity="0.5"/>
    <text x="206" y="3" text-anchor="middle" fill="${MINT}">Standard</text>
    <rect x="294" y="-22" width="104" height="38" rx="19" fill="none" stroke="${MINT}" stroke-opacity="0.5"/>
    <text x="346" y="3" text-anchor="middle" fill="${MINT}">Full</text>
    <rect x="412" y="-22" width="188" height="38" rx="19" fill="none" stroke="${MINT}" stroke-opacity="0.5"/>
    <text x="506" y="3" text-anchor="middle" fill="${MINT}">Evidence converge</text>
  </g>
  <g transform="translate(1038 62)" fill="none" stroke="${BRASS}" opacity="0.85">
    <circle cx="96" cy="96" r="92" stroke-width="2.4"/>
    <circle cx="96" cy="96" r="80" stroke-width="1"/>
    <text x="96" y="89" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="26" fill="${BRASS_SOFT}" stroke="none">Arc Specs</text>
    <text x="96" y="116" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="12" letter-spacing="2" fill="${BRASS_SOFT}" stroke="none">v2.3.0 · 2026</text>
  </g>
</svg>
`;
fs.writeFileSync(path.join(assetsDir, "readme-banner.svg"), readmeBanner, "utf8");

const readmeLogo = `<svg xmlns="http://www.w3.org/2000/svg" width="720" height="220" viewBox="0 0 720 220" role="img" aria-label="Arc Specs, a free planning and traceability Agent Skill">
  <g transform="translate(108 28)">
    <rect x="0" y="0" width="108" height="108" rx="24" fill="${GREEN}"/>
    <g transform="translate(25.6 24.6) scale(2.36)"><path d="${LOGO_PATH}" fill="${PAPER}"/></g>
  </g>
  <text x="240" y="106" font-family="Georgia, 'Times New Roman', serif" font-size="80" fill="${INK}">Arc Specs</text>
  <text x="360" y="164" text-anchor="middle" font-family="Georgia, 'Times New Roman', serif" font-size="25" fill="${INK_SOFT}">Spec it right. <tspan fill="${GREEN}">Prove every change.</tspan></text>
  <text x="360" y="202" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" font-size="13" letter-spacing="3" fill="${GREEN}">PLANNING · DECISIONS · TRACEABILITY · EVIDENCE</text>
</svg>
`;
fs.writeFileSync(path.join(assetsDir, "readme-logo.svg"), readmeLogo, "utf8");

console.log("Generated public assets and README assets.");

import fs from "node:fs";
import path from "node:path";
import sharp from "sharp";
import pngToIco from "png-to-ico";

const root = path.resolve(import.meta.dirname, "..");
const publicDir = path.join(root, "public");
const assetsDir = path.resolve(root, "..", "assets");
fs.mkdirSync(publicDir, { recursive: true });
fs.mkdirSync(assetsDir, { recursive: true });

// Generated at https://shaper.ui8.dev/ — Grid Shaper 7x7, glyph "A", exported SVG.
const LOGO_PATH =
  "M400 50A50 50 0 0 0 450 100A50 50 0 0 1 500 150A50 50 0 0 0 550 200A50 50 0 0 1 600 250A50 50 0 0 1 550 300A50 50 0 0 0 500 350A50 50 0 0 1 450 400A50 50 0 0 0 400 450A50 50 0 0 1 350 500A50 50 0 0 1 300 450A50 50 0 0 0 250 400A50 50 0 0 1 200 350A50 50 0 0 0 150 300A50 50 0 0 1 100 250A50 50 0 0 1 150 200A50 50 0 0 0 200 150A50 50 0 0 1 250 100A50 50 0 0 0 300 50A50 50 0 0 1 350 0A50 50 0 0 1 400 50ZM200 250A50 50 0 0 0 250 300L450 300A50 50 0 0 0 500 250A50 50 0 0 0 450 200L250 200A50 50 0 0 0 200 250Z";

const SITE = "https://chethankumar443.github.io/Arc-Specs/";
const BASE = "/Arc-Specs/";

// Soft Daylight palette — keep in sync with site/src/styles/global.css.
const BG = "#f7f9ff";
const WHITE = "#ffffff";
const INK = "#101828";
const INK_2 = "#344054";
const MUTED = "#667085";
const LINE = "#e4e9f2";
const CORAL = "#ff5f73";
const CORAL_DEEP = "#d94862";
const BLUE = "#4f7df3";
const BLUE_SOFT = "#e8f1ff";
const VIOLET = "#7c6bff";
const VIOLET_SOFT = "#f0ecff";
const MINT = "#1fae8b";
const MINT_SOFT = "#e3f8f1";
const AMBER = "#b45309";
const AMBER_SOFT = "#fff5e0";

const FONT = "'Segoe UI', 'Helvetica Neue', Arial, Helvetica, sans-serif";
const MONO = "Consolas, 'Courier New', monospace";

function markSvg(x, y, size, bg, fg, rx = size * 0.24) {
  const scale = (size * 0.94) / 700;
  return `<g transform="translate(${x} ${y})">
    <rect width="${size}" height="${size}" rx="${rx}" fill="${bg}"/>
    <g transform="translate(${(size * 0.03).toFixed(2)} ${(size * 0.03).toFixed(2)}) scale(${scale.toFixed(5)})">
      <g transform="translate(0 100)"><path d="${LOGO_PATH}" fill="${fg}"/></g>
    </g>
  </g>`;
}

/* ---------- favicon.svg ---------- */
const faviconSvg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  ${markSvg(0, 0, 64, CORAL, WHITE)}
</svg>
`;
fs.writeFileSync(path.join(publicDir, "favicon.svg"), faviconSvg, "utf8");

const iconSvg = (size) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="${size}" height="${size}">
  <rect width="64" height="64" fill="${CORAL}"/>
  ${markSvg(0, 0, 64, CORAL, WHITE, 0)}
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
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#f7f9ff"/>
      <stop offset="0.55" stop-color="#eef3ff"/>
      <stop offset="1" stop-color="#fff1f6"/>
    </linearGradient>
    <radialGradient id="blobA" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#c9dcff" stop-opacity="0.85"/>
      <stop offset="1" stop-color="#c9dcff" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blobB" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#ffd3e2" stop-opacity="0.9"/>
      <stop offset="1" stop-color="#ffd3e2" stop-opacity="0"/>
    </radialGradient>
    <filter id="cardShadow" x="-20%" y="-20%" width="140%" height="150%">
      <feDropShadow dx="0" dy="18" stdDeviation="22" flood-color="#3d52b4" flood-opacity="0.16"/>
    </filter>
  </defs>

  <rect width="1200" height="630" fill="url(#bg)"/>
  <circle cx="1060" cy="40" r="420" fill="url(#blobB)"/>
  <circle cx="60" cy="610" r="430" fill="url(#blobA)"/>

  ${markSvg(64, 54, 64, CORAL, WHITE)}
  <text x="146" y="84" font-family="${FONT}" font-weight="800" font-size="27" letter-spacing="-0.4" fill="${INK}">ARC SPECS</text>
  <text x="147" y="106" font-family="${FONT}" font-weight="700" font-size="11" letter-spacing="2" fill="${MUTED}">RIGHT-SIZED PLANNING · DECISION LEDGER · EVIDENCE</text>

  <rect x="886" y="60" width="252" height="40" rx="20" fill="${WHITE}" stroke="${LINE}"/>
  <circle cx="910" cy="80" r="5" fill="${CORAL}"/>
  <text x="926" y="85" font-family="${FONT}" font-weight="700" font-size="12" letter-spacing="1.4" fill="${INK_2}">AGENT SKILL · V2.3.0 · MIT</text>

  <text x="64" y="244" font-family="${FONT}" font-weight="800" font-size="76" letter-spacing="-3" fill="${INK}">Spec it right.</text>
  <text x="64" y="326" font-family="${FONT}" font-weight="800" font-size="76" letter-spacing="-3" fill="${CORAL_DEEP}">Prove every</text>
  <text x="64" y="408" font-family="${FONT}" font-weight="800" font-size="76" letter-spacing="-3" fill="${CORAL}">change.</text>

  <text x="67" y="468" font-family="${FONT}" font-weight="500" font-size="20" fill="${INK_2}">A free, open-source Agent Skill for right-sized planning.</text>
  <text x="67" y="496" font-family="${FONT}" font-weight="500" font-size="18" fill="${MUTED}">Decision ledger · explicit assumptions · traceable evidence.</text>

  <g font-family="${FONT}" font-weight="700" font-size="13">
    <rect x="64" y="532" width="78" height="34" rx="17" fill="${CORAL}"/>
    <text x="103" y="554" text-anchor="middle" fill="${WHITE}">QUICK</text>
    <rect x="152" y="532" width="106" height="34" rx="17" fill="${WHITE}" stroke="${LINE}"/>
    <text x="205" y="554" text-anchor="middle" fill="${INK_2}">STANDARD</text>
    <rect x="268" y="532" width="66" height="34" rx="17" fill="${WHITE}" stroke="${LINE}"/>
    <text x="301" y="554" text-anchor="middle" fill="${INK_2}">FULL</text>
    <rect x="344" y="532" width="178" height="34" rx="17" fill="${WHITE}" stroke="${LINE}"/>
    <text x="433" y="554" text-anchor="middle" fill="${INK_2}">VERIFY_SPECS.PY</text>
  </g>

  <text x="64" y="602" font-family="${FONT}" font-weight="600" font-size="14" fill="${MUTED}">chethankumar443.github.io/Arc-Specs</text>

  <g filter="url(#cardShadow)">
    <rect x="716" y="124" width="420" height="392" rx="30" fill="${WHITE}" stroke="${LINE}" stroke-width="1.5"/>
    <rect x="744" y="152" width="154" height="34" rx="17" fill="${BLUE_SOFT}"/>
    <circle cx="763" cy="169" r="4" fill="${CORAL}"/>
    <text x="775" y="174" font-family="${MONO}" font-weight="700" font-size="12" fill="${BLUE}">DECISIONS.md</text>
    <rect x="1022" y="152" width="86" height="34" rx="17" fill="${MINT_SOFT}"/>
    <text x="1065" y="174" text-anchor="middle" font-family="${FONT}" font-weight="700" font-size="11" fill="#087a60">Traceable</text>
    <line x1="744" y1="206" x2="1108" y2="206" stroke="${LINE}"/>

    <g font-family="${MONO}" font-size="12" font-weight="700">
      <rect x="744" y="226" width="78" height="26" rx="8" fill="${BLUE_SOFT}"/>
      <text x="783" y="244" text-anchor="middle" fill="${BLUE}">DEC-001</text>
      <rect x="744" y="286" width="78" height="26" rx="8" fill="${AMBER_SOFT}"/>
      <text x="783" y="304" text-anchor="middle" fill="${AMBER}">AS-001</text>
      <rect x="744" y="346" width="78" height="26" rx="8" fill="${VIOLET_SOFT}"/>
      <text x="783" y="364" text-anchor="middle" fill="${VIOLET}">FR-003</text>
      <rect x="744" y="406" width="78" height="26" rx="8" fill="${MINT_SOFT}"/>
      <text x="783" y="424" text-anchor="middle" fill="#087a60">EV-001</text>
    </g>

    <g font-family="${FONT}" font-size="14" font-weight="600" fill="${INK_2}">
      <text x="838" y="240">Right-size process to risk</text>
      <text x="838" y="300">One team, two sessions</text>
      <text x="838" y="360">Every requirement has a test</text>
      <text x="838" y="420">Validator exited 0</text>
    </g>

    <g font-family="${FONT}" font-size="11" font-weight="700">
      <rect x="1032" y="224" width="72" height="28" rx="14" fill="${CORAL}"/>
      <text x="1068" y="242" text-anchor="middle" fill="${WHITE}">FR-001</text>
      <rect x="1032" y="284" width="72" height="28" rx="14" fill="${AMBER_SOFT}"/>
      <text x="1068" y="302" text-anchor="middle" fill="${AMBER}">revisit</text>
      <rect x="1032" y="344" width="72" height="28" rx="14" fill="${BLUE_SOFT}"/>
      <text x="1068" y="362" text-anchor="middle" fill="${BLUE}">T-004</text>
      <rect x="1032" y="404" width="72" height="28" rx="14" fill="${MINT_SOFT}"/>
      <text x="1068" y="422" text-anchor="middle" fill="#087a60">Pass</text>
    </g>

    <line x1="744" y1="462" x2="1108" y2="462" stroke="${LINE}" stroke-dasharray="4 5"/>
    <text x="744" y="490" font-family="${FONT}" font-size="12" font-weight="600" fill="${MUTED}">Every row links both ways</text>
    <text x="1108" y="490" text-anchor="end" font-family="${FONT}" font-size="12" font-weight="700" fill="#087a60">Exit 0</text>
  </g>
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
  background_color: BG,
  theme_color: CORAL,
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

/* ---------- original Grid Shaper export, kept as a source asset ---------- */
fs.writeFileSync(
  path.join(publicDir, "shaper-glyph.svg"),
  `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 700" width="700" height="700">\n  <g transform="translate(0 100)"><path d="${LOGO_PATH}" fill="${INK}"/></g>\n</svg>\n`,
  "utf8",
);

/* ---------- README banner ---------- */
const readmeBanner = `<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="420" viewBox="0 0 1280 420" role="img" aria-label="Arc Specs: Spec it right. Prove every change.">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#f7f9ff"/>
      <stop offset="0.6" stop-color="#eef3ff"/>
      <stop offset="1" stop-color="#fff1f6"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="420" rx="28" fill="url(#bg)" stroke="${LINE}"/>
  <circle cx="1190" cy="20" r="240" fill="#ffd3e2" opacity="0.4"/>
  <circle cx="40" cy="420" r="240" fill="#c9dcff" opacity="0.38"/>
  ${markSvg(64, 56, 96, CORAL, WHITE)}
  <text x="186" y="102" font-family="${FONT}" font-weight="800" font-size="44" letter-spacing="-1.6" fill="${INK}">ARC SPECS</text>
  <text x="188" y="134" font-family="${FONT}" font-weight="700" font-size="14" letter-spacing="2.4" fill="${MUTED}">RIGHT-SIZED PLANNING · DECISION LEDGER · EVIDENCE</text>

  <text x="64" y="252" font-family="${FONT}" font-weight="800" font-size="56" letter-spacing="-2.2" fill="${INK}">Spec it right. <tspan fill="${CORAL}">Prove every change.</tspan></text>
  <text x="66" y="294" font-family="${FONT}" font-weight="500" font-size="18" fill="${INK_2}">A free, MIT-licensed Agent Skill with DEC-xx/FR-xx traceability and evidence over claims.</text>

  <g transform="translate(64 336)" font-family="${FONT}" font-weight="700" font-size="13">
    <rect x="0" y="-18" width="78" height="34" rx="17" fill="${CORAL}"/>
    <text x="39" y="4" text-anchor="middle" fill="${WHITE}">QUICK</text>
    <rect x="90" y="-18" width="106" height="34" rx="17" fill="${WHITE}" stroke="${LINE}"/>
    <text x="143" y="4" text-anchor="middle" fill="${INK_2}">STANDARD</text>
    <rect x="208" y="-18" width="66" height="34" rx="17" fill="${WHITE}" stroke="${LINE}"/>
    <text x="241" y="4" text-anchor="middle" fill="${INK_2}">FULL</text>
    <rect x="286" y="-18" width="178" height="34" rx="17" fill="${WHITE}" stroke="${LINE}"/>
    <text x="375" y="4" text-anchor="middle" fill="${INK_2}">VERIFY_SPECS.PY</text>
  </g>

  <rect x="1004" y="58" width="212" height="40" rx="20" fill="${WHITE}" stroke="${LINE}"/>
  <text x="1110" y="83" text-anchor="middle" font-family="${FONT}" font-weight="700" font-size="13" letter-spacing="1.2" fill="${INK_2}">V2.3.0 · MIT · 2026</text>

  <rect x="1004" y="300" width="212" height="66" rx="18" fill="${WHITE}" stroke="${LINE}"/>
  <text x="1022" y="328" font-family="${MONO}" font-weight="700" font-size="13" fill="${CORAL_DEEP}">DEC-001</text>
  <text x="1022" y="348" font-family="${FONT}" font-weight="600" font-size="13" fill="${INK_2}">Right-size process to risk</text>
</svg>
`;
fs.writeFileSync(path.join(assetsDir, "readme-banner.svg"), readmeBanner, "utf8");

const readmeLogo = `<svg xmlns="http://www.w3.org/2000/svg" width="720" height="220" viewBox="0 0 720 220" role="img" aria-label="Arc Specs, a free planning and traceability Agent Skill">
  ${markSvg(112, 42, 116, CORAL, WHITE)}
  <text x="254" y="118" font-family="${FONT}" font-weight="800" font-size="70" letter-spacing="-2.4" fill="${INK}">ARC SPECS</text>
  <text x="360" y="164" text-anchor="middle" font-family="${FONT}" font-weight="750" font-size="23" fill="${MUTED}">SPEC IT RIGHT. <tspan fill="${CORAL}">PROVE EVERY CHANGE.</tspan></text>
  <text x="360" y="198" text-anchor="middle" font-family="${FONT}" font-weight="700" font-size="12" letter-spacing="2.4" fill="${CORAL_DEEP}">RIGHT-SIZED PLANNING · DECISION LEDGER · EVIDENCE</text>
</svg>
`;
fs.writeFileSync(path.join(assetsDir, "readme-logo.svg"), readmeLogo, "utf8");

console.log("Generated public assets and README assets.");

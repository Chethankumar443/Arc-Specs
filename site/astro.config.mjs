// @ts-check
import { defineConfig } from "astro/config";

// GitHub Pages project site: https://chethankumar443.github.io/Arc-Specs/
// `astro build` writes the static site straight into ../docs.
export default defineConfig({
  site: "https://chethankumar443.github.io",
  base: "/Arc-Specs/",
  trailingSlash: "always",
  outDir: "../docs",
});

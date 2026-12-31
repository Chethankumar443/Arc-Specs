// @ts-check
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import tailwindcss from '@tailwindcss/vite';

// GitHub Pages project site: https://chethankumar443.github.io/Arc-Specs/
// `astro build` writes the static site straight into ../docs.
export default defineConfig({
  site: 'https://chethankumar443.github.io',
  base: '/Arc-Specs/',
  trailingSlash: 'always',
  outDir: '../docs',
  integrations: [react()],
  vite: {
    plugins: [tailwindcss()],
  },
});

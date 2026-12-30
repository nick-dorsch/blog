import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { unified } from '@astrojs/markdown-remark';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import remarkFigures from './src/plugins/remark-figures.mjs';
import rehypeMermaid from './src/plugins/rehype-mermaid.mjs';
import rehypeScrollTables from './src/plugins/rehype-scroll-tables.mjs';
import figureReload from './src/plugins/figure-reload.mjs';

export default defineConfig({
  // Keep in step with the custom domain in wrangler.jsonc.
  site: 'https://blog.ld-informatics.com',
  integrations: [sitemap(), figureReload()],
  markdown: {
    syntaxHighlight: { type: 'shiki', excludeLangs: ['mermaid', 'math'] },
    shikiConfig: { theme: 'gruvbox-dark-medium' },
    // The unified (remark/rehype) pipeline, for the math and figure plugins.
    processor: unified({
      // As in Pandoc: -- is an en dash, --- an em dash.
      smartypants: { dashes: 'oldschool' },
      remarkPlugins: [remarkMath, remarkFigures],
      rehypePlugins: [rehypeKatex, rehypeMermaid, rehypeScrollTables],
    }),
  },
});

// Turn images in a post into figures.
//
//   ![Alt text](figures/chart.svg)             generated chart, inlined as <svg>
//   ![](figures/summary.html)                  generated table, inlined as <table>
//   ![Alt text](media/photo.jpg)               ordinary image
//
// Captions, for any of the above:
//
//   ![Alt text](media/photo.jpg "Plain caption")
//
//   ![Alt text](media/photo.jpg)
//   *Caption with a [link](https://example.com) or other formatting.*
//
// Generated artefacts (anything under figures/) are left as a placeholder that
// src/middleware.ts fills in on every request, so a chart regenerated while
// `astro dev` is running shows up without touching the post.
import path from 'node:path';
import { visit } from 'unist-util-visit';

const GENERATED = /^(?:\.\/)?figures\/[\w./-]+\.(svg|html)$/;

const escapeHtml = (text) =>
  String(text)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');

const textOf = (node) =>
  node.type === 'text' ? node.value : (node.children ?? []).map(textOf).join('');

const isBlank = (node) => node.type === 'text' && node.value.trim() === '';

export default function remarkFigures() {
  return (tree, file) => {
    const postDir = path.dirname(file.path ?? file.history?.[0] ?? '');

    visit(tree, 'paragraph', (node, index, parent) => {
      if (!parent || index === undefined) return;
      const content = node.children.filter((child) => !isBlank(child) && child.type !== 'break');
      const image = content[0];
      if (!image || image.type !== 'image') return;

      // A caption is either the image's title or an emphasised line after it.
      let caption = null;
      if (content.length === 2 && content[1].type === 'emphasis') {
        caption = content[1].children;
      } else if (content.length !== 1) {
        return;
      } else if (image.title) {
        caption = [{ type: 'text', value: image.title }];
      }
      if (!image.alt && caption) image.alt = caption.map(textOf).join('');
      image.title = null;

      const generated = image.url.match(GENERATED);
      if (!generated && !caption) return; // a plain image: leave it to Astro

      let body = image; // ordinary images stay image nodes so Astro optimises them
      let kind = 'image';
      if (generated) {
        const source = path
          .relative(process.cwd(), path.resolve(postDir, image.url))
          .split(path.sep)
          .join('/');
        kind = generated[1] === 'svg' ? 'chart' : 'table';
        body = {
          type: 'html',
          value: `<div data-fig-src="${escapeHtml(source)}" data-fig-alt="${escapeHtml(image.alt ?? '')}"></div>`,
        };
      }

      parent.children[index] = {
        type: 'paragraph',
        data: { hName: 'figure', hProperties: { className: ['fig', `fig-${kind}`] } },
        children: caption
          ? [body, { type: 'paragraph', data: { hName: 'figcaption' }, children: caption }]
          : [body],
      };
    });
  };
}

import fs from 'node:fs';
import path from 'node:path';

const CONTENT_ROOT = path.resolve('src/content');
const PLACEHOLDER = /<div data-fig-src="([^"]+)" data-fig-alt="([^"]*)"><\/div>/g;

/** Replace figure placeholders (see remark-figures.mjs) with the file contents. */
export function inlineFigures(html: string): string {
  let count = 0;
  return html.replace(PLACEHOLDER, (_match, source: string, alt: string) => {
    const file = path.resolve(source);
    if (!file.startsWith(CONTENT_ROOT + path.sep)) return missing(source);
    let content: string;
    try {
      content = fs.readFileSync(file, 'utf8');
    } catch {
      return missing(source);
    }
    count += 1;
    return file.endsWith('.svg')
      ? prepareSvg(content, `f${count}`, alt)
      : `<div class="table-scroll">${content}</div>`;
  });
}

function missing(source: string): string {
  if (import.meta.env.PROD) {
    throw new Error(`Figure not found: ${source}. Run its post's figures.py.`);
  }
  return `<p class="fig-missing">Missing figure: <code>${source}</code>. Run this post's <code>figures.py</code>.</p>`;
}

/**
 * Make a standalone SVG safe to inline: drop the XML preamble, let it scale
 * with the column, and namespace its ids so several charts can share a page.
 */
function prepareSvg(svg: string, prefix: string, alt: string): string {
  svg = svg.slice(svg.indexOf('<svg'));
  svg = svg
    .replace(/\bid="([^"]+)"/g, `id="${prefix}-$1"`)
    .replace(/url\(#([^)]+)\)/g, `url(#${prefix}-$1)`)
    .replace(/\b(xlink:href|href)="#([^"]+)"/g, `$1="#${prefix}-$2"`);

  const end = svg.indexOf('>');
  let tag = svg.slice(0, end);
  const width = tag.match(/\swidth="([\d.]+)(pt|px)?"/);
  const height = tag.match(/\sheight="([\d.]+)(pt|px)?"/);
  if (!/\sviewBox=/.test(tag) && width && height) {
    tag += ` viewBox="0 0 ${width[1]} ${height[1]}"`;
  }
  tag = tag.replace(/\s(width|height)="[^"]*"/g, '');
  if (width) {
    const pixels = parseFloat(width[1]) * (width[2] === 'pt' ? 4 / 3 : 1);
    tag += ` style="max-width:${Math.round(pixels)}px"`;
  }
  tag += alt ? ` role="img" aria-label="${alt}"` : ' aria-hidden="true"';
  return tag + svg.slice(end);
}

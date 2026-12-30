// ```mermaid code blocks become <pre class="mermaid">, which the post layout
// renders in the browser (the mermaid library is only loaded on those pages).
import { visit } from 'unist-util-visit';

const textOf = (node) =>
  node.type === 'text' ? node.value : (node.children ?? []).map(textOf).join('');

export default function rehypeMermaid() {
  return (tree) => {
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'pre') return;
      const code = node.children.find((c) => c.type === 'element' && c.tagName === 'code');
      if (!code) return;
      const classes = code.properties?.className ?? [];
      const isMermaid =
        classes.includes('language-mermaid') || node.properties?.dataLanguage === 'mermaid';
      if (!isMermaid) return;
      node.properties = { className: ['mermaid'] };
      node.children = [{ type: 'text', value: textOf(code) }];
    });
  };
}

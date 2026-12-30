// Wrap Markdown tables so wide ones scroll sideways instead of breaking layout.
import { visit, SKIP } from 'unist-util-visit';

export default function rehypeScrollTables() {
  return (tree) => {
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName !== 'table' || !parent || index === undefined) return;
      parent.children[index] = {
        type: 'element',
        tagName: 'div',
        properties: { className: ['table-scroll'] },
        children: [node],
      };
      return SKIP;
    });
  };
}

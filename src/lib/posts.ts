import { getCollection, type CollectionEntry } from 'astro:content';

export type Post = CollectionEntry<'posts'>;

/** Folder name of the post, used as its URL slug. */
export function slugOf(post: Post): string {
  return post.id.replace(/\/index$/, '');
}

export function tagSlug(tag: string): string {
  return tag.toLowerCase().trim().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

/** Published posts, newest first. Drafts show up in `astro dev` only. */
export async function getPosts(): Promise<Post[]> {
  const posts = await getCollection('posts', ({ data }) => import.meta.env.DEV || !data.draft);
  return posts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

export function formatDate(date: Date): string {
  return date.toLocaleDateString('en-AU', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    timeZone: 'UTC',
  });
}

/** Tags with their post counts, most used first. */
export function countTags(posts: Post[]): { tag: string; slug: string; count: number }[] {
  const counts = new Map<string, { tag: string; count: number }>();
  for (const post of posts) {
    for (const tag of post.data.tags) {
      const slug = tagSlug(tag);
      const entry = counts.get(slug) ?? { tag, count: 0 };
      entry.count += 1;
      counts.set(slug, entry);
    }
  }
  return [...counts.entries()]
    .map(([slug, { tag, count }]) => ({ tag, slug, count }))
    .sort((a, b) => b.count - a.count || a.tag.localeCompare(b.tag));
}

/** Plain-text opening of a post, for the feed: its first paragraphs with the Markdown removed. */
export function excerpt(post: Post, maxLength = 280): string {
  const body = (post.body ?? '')
    .replace(/^```[\s\S]*?^```.*$/gm, '') // code and diagrams
    .replace(/^\$\$[\s\S]*?^\$\$.*$/gm, '') // display math
    .replace(/<style[\s\S]*?<\/style>/g, '');

  let text = '';
  for (const block of body.split(/\n\s*\n/)) {
    const first = block.trimStart();
    // Skip anything that isn't a paragraph of prose.
    if (!first || /^(#|!\[|\||<|>|[-*+] |\d+\. |---|\[\^)/.test(first)) continue;
    const plain = first
      .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
      .replace(/\[\^[^\]]+\]/g, '') // footnote markers
      .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1') // links keep their text
      .replace(/\$([^$\n]+)\$/g, '$1')
      .replace(/(\*\*|__|\*|_|`)/g, '')
      .replace(/\\([$*_#[\]])/g, '$1')
      .replace(/---/g, '\u2014')
      .replace(/--/g, '\u2013')
      .replace(/\s+/g, ' ')
      .trim();
    if (!plain) continue;
    text = text ? `${text} ${plain}` : plain;
    if (text.length >= maxLength) break;
  }

  if (text.length <= maxLength) return text;
  const cut = text.slice(0, maxLength);
  return `${cut.slice(0, cut.lastIndexOf(' ')).replace(/[\s,;:.\u2014\u2013-]+$/, '')}\u2026`;
}

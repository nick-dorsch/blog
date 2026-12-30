import { defineMiddleware } from 'astro:middleware';
import { inlineFigures } from './lib/figures';

// Inline generated charts and tables into each page as it is rendered.
export const onRequest = defineMiddleware(async (_context, next) => {
  const response = await next();
  if (!response.headers.get('content-type')?.includes('text/html')) return response;
  const html = await response.text();
  if (!html.includes('data-fig-src=')) {
    return new Response(html, { status: response.status, headers: response.headers });
  }
  return new Response(inlineFigures(html), {
    status: response.status,
    headers: response.headers,
  });
});

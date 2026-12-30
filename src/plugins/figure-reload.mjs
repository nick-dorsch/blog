// Reload the browser when a generated figure changes during `astro dev`.
// Figures are read at request time (src/middleware.ts), so nothing else
// notices when figures.py rewrites one.
const FIGURE = /\/figures\/[^/]+\.(svg|html)$/;

export default function figureReload() {
  return {
    name: 'figure-reload',
    hooks: {
      'astro:server:setup': ({ server }) => {
        const reload = (file) => {
          if (!FIGURE.test(file.split('\\').join('/'))) return;
          (server.hot ?? server.ws).send({ type: 'full-reload' });
        };
        server.watcher.on('change', reload);
        server.watcher.on('add', reload);
        server.watcher.on('unlink', reload);
      },
    },
  };
}

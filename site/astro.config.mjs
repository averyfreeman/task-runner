import { defineConfig, passthroughImageService } from 'astro/config';
import starlight from '@astrojs/starlight';

const docsBase = process.env.DOCS_BASE ?? '/task-runner';

export default defineConfig({
  site: 'https://averyfreeman.github.io',
  base: docsBase,
  image: {
    service: passthroughImageService(),
  },
  integrations: [
    starlight({
      title: 'Multi-Turn Task Runner',
      description:
        'Local task queue and ticket slicer (to-tickets + run-tasks) for Hermes, Pi Coder, Codex, and Antigravity.',
      logo: {
        src: './src/assets/logo.svg',
      },
      favicon: '/favicon.svg',
      head: [
        { tag: 'link', attrs: { rel: 'icon', type: 'image/png', href: `${docsBase}/favicon-96x96.png`, sizes: '96x96' } },
        { tag: 'link', attrs: { rel: 'shortcut icon', href: `${docsBase}/favicon.ico` } },
        { tag: 'link', attrs: { rel: 'apple-touch-icon', sizes: '180x180', href: `${docsBase}/apple-touch-icon.png` } },
        { tag: 'link', attrs: { rel: 'manifest', href: `${docsBase}/manifest.json` } },
        { tag: 'meta', attrs: { name: 'theme-color', content: '#16A34A' } },
      ],
      social: [
        {
          icon: 'github',
          label: 'GitHub',
          href: 'https://github.com/averyfreeman/task-runner',
        },
      ],
      sidebar: [
        {
          label: 'Guides',
          items: [
            { label: 'Getting Started', slug: 'guides/getting-started' },
            { label: 'Slicing Plans with to-tickets', slug: 'guides/to-tickets' },
            { label: 'Running Tasks & Recovery', slug: 'guides/run-tasks-and-recovery' },
            { label: 'Terminal Demo & Transcript', slug: 'guides/demo' },
          ],
        },
        {
          label: 'Architecture',
          items: [{ label: 'Core Blueprint', slug: 'architecture/blueprint' }],
        },
        {
          label: 'Reference',
          items: [{ label: 'Task Queue CLI API', slug: 'reference/task-queue-api' }],
        },
      ],
    }),
  ],
});

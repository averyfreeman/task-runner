import { defineConfig, passthroughImageService } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: 'https://averyfreeman.github.io',
  base: process.env.DOCS_BASE ?? '/task-runner',
  image: {
    service: passthroughImageService(),
  },
  integrations: [
    starlight({
      title: 'Multi-Turn Task Runner',
      description:
        'Local task queue and ticket slicer (to-tickets + run-tasks) for Hermes, Pi Coder, Codex, and Antigravity.',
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

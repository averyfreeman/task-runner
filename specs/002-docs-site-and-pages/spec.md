# Specification 002: Documentation Site, Docstrings, Terminal Demo & GitHub Pages (`v0.6.0`)

## Overview

Eliminate manifest and repository tech debt in `task-runner`, document the Python queue CLI (`task_queue.py`) and Pi extension (`task-runner-pi.ts`) with idiomatic PEP 257 and TSDoc comments, record a deterministic fixture-backed terminal demonstration (`.cast` + rendered `.gif` + accessible transcript), publish a 3-pass STE80-refined `README.md`, and ship an Astro Starlight documentation site deployed via GitHub Pages for `v0.6.0`.

## Functional Requirements

- **FR-1 (Tech Debt Cleanup & Blueprint):**
  - Remove unused `.githabits.yaml`.
  - Remove unknown top-level `"displayName"` from `plugins/task-runner/plugin.json` so `hermes plugins validate plugins/task-runner` passes with 0 warnings.
  - Normalize stray executable bits on non-script tracked files to `0644`.
  - Ignore `site/node_modules/`, `site/dist/`, and `site/.astro/` in `.gitignore`.
  - Document the core architecture in `docs/blueprints/README.md`.
- **FR-2 (PEP 257 & TSDoc + Reference Generator):**
  - Add accurate Google-style PEP 257 docstrings to all 18 public classes and functions in `plugins/task-runner/scripts/task_queue.py` while remaining 100% Python stdlib-only.
  - Verify `task_queue.py` cleanly with `ruff check`, `pdoc --docformat google`, and unit tests.
  - Add TSDoc comments to `plugins/task-runner/extensions/task-runner-pi.ts`.
  - Provide stdlib-only `scripts/gen_api_docs.py` that parses `task_queue.py` via `ast` and writes `site/src/content/docs/reference/task-queue-api.md`.
- **FR-3 (Deterministic Terminal Demo & 3-Pass STE80 README):**
  - Record a deterministic, fixture-backed asciinema v2 `.cast` demo (`site/public/demos/task-runner-demo.cast`) containing zero secrets or personal paths, demonstrating `init`, `status`, `next`, `start`, `done`, `fail`, `retry`, and `recover`.
  - Render `site/public/demos/task-runner-demo.gif` using `agg --theme monokai --font-size 16`.
  - Write an accessible transcript page at `site/src/content/docs/guides/demo.md`.
  - Rewrite `README.md` with a "Why Task-Runner?" section, Starlight site URL, and ecosystem companion links, refined with 3 passes of STE80 verified via `ste_check.py`, and verify `plugins/task-runner/README.md` accuracy.
- **FR-4 (Astro Starlight Site & Contract Tests):**
  - Scaffold `site/` strictly outside `plugins/task-runner/` using `pnpm` (`astro: ^7.5.5`, `@astrojs/starlight: ^0.43.4`, `passthroughImageService()`), splash landing page with `hero.png`, guides (`getting-started`, `to-tickets`, `run-tasks-and-recovery`, `demo`), `architecture/blueprint`, and generated `reference/task-queue-api`.
  - Commit `site/pnpm-lock.yaml` and confirm `pnpm --dir site build` exits `0`.
  - Extend `plugins/task-runner/test_plugin_contract.py` (guarding repo-only checks when running outside the repository root) to enforce `.githabits.yaml` absence, `"displayName"` absence in `plugin.json`, and existence of `site/astro.config.mjs` and `.github/workflows/pages.yml`.
- **FR-5 (GitHub Pages Workflow, `v0.6.0` Release & Metadata):**
  - Add least-privilege `.github/workflows/pages.yml` running tests, API doc generation, Starlight build, and Pages deployment.
  - Bump version `0.5.2` -> `0.6.0` across all manifests, Pi shim, READMEs, and `.agents/plugins/marketplace.json`.
  - Merge `feat/docs-site-and-pages` into `main`, tag `v0.6.0`, push to `origin`, enable GitHub Pages, update repository description/homepage, and close GitHub Issues `#3`–`#8`.

## Acceptance Criteria

- `(cd plugins/task-runner && /opt/homebrew/bin/python3 -m unittest discover -s tests -v && /opt/homebrew/bin/python3 -m unittest -v test_plugin_contract && hermes plugins validate . && agy plugin validate .) && ruff check plugins/task-runner/scripts/task_queue.py && pnpm --dir site build` exits `0` with 0 Hermes warnings.
- GitHub Pages workflow succeeds and serves `https://averyfreeman.github.io/task-runner/`.

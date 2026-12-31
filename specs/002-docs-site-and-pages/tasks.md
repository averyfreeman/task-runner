# Task-Runner Docs Site, Docstrings & GitHub Pages (`v0.6.0`) Tasks

> **For agentic workers:** Use `task-runner:run-tasks` to implement this plan task-by-task.

**Goal:** Clean up tech debt, add PEP 257 & TSDoc docstrings with an AST reference generator, record a deterministic terminal demo, refine `README.md` with 3-pass STE80, build an Astro Starlight docs site, and deploy `v0.6.0` to GitHub Pages.
**Spec:** [specs/002-docs-site-and-pages/spec.md](./spec.md) (GitHub Issues `#3`–`#8`)

---

### Task 1: Tech debt cleanup, `.gitignore` updates, and core blueprint

**Blocked by:** None (can start immediately)
**GitHub Issue:** #3

- [x] **Step 1:** Remove unused `.githabits.yaml`.
- [x] **Step 2:** Remove unknown top-level `"displayName"` from `plugins/task-runner/plugin.json` and confirm `hermes plugins validate plugins/task-runner` passes with 0 warnings.
- [x] **Step 3:** Normalize stray `+x` permissions on non-script tracked files to `0644`.
- [x] **Step 4:** Add `site/node_modules/`, `site/dist/`, and `site/.astro/` to `.gitignore`.
- [x] **Step 5:** Create `docs/blueprints/README.md` documenting core components.
- [x] **Step 6:** Verify and commit atomically referencing `#3`.

---

### Task 2: Add PEP 257 & TSDoc docstrings and stdlib API reference generator

**Blocked by:** Task 1
**GitHub Issue:** #4

- [x] **Step 1:** Add Google-style PEP 257 docstrings to all 18 public classes and functions in `plugins/task-runner/scripts/task_queue.py`.
- [x] **Step 2:** Verify with `ruff check`, `pdoc --docformat google`, and unit tests.
- [x] **Step 3:** Add TSDoc comments to `plugins/task-runner/extensions/task-runner-pi.ts`.
- [x] **Step 4:** Create stdlib-only `scripts/gen_api_docs.py` that parses `task_queue.py` via `ast` and writes `site/src/content/docs/reference/task-queue-api.md`.
- [x] **Step 5:** Verify and commit atomically referencing `#4`.

---

### Task 3: Record deterministic terminal demo (`.cast` + GIF) and 3-pass STE80 README

**Blocked by:** Task 2
**GitHub Issue:** #5

- [x] **Step 1:** Record deterministic fixture-backed asciinema v2 `.cast` demo to `site/public/demos/task-runner-demo.cast` with zero secrets or personal paths.
- [x] **Step 2:** Render `site/public/demos/task-runner-demo.gif` via `agg --theme monokai --font-size 16` and validate `.cast` JSON lines.
- [x] **Step 3:** Write accessible transcript page at `site/src/content/docs/guides/demo.md`.
- [x] **Step 4:** Rewrite `README.md` with "Why Task-Runner?", live Starlight site link, and ecosystem links; run 3 STE80 passes verified with `ste_check.py`; verify `plugins/task-runner/README.md`.
- [x] **Step 5:** Verify and commit atomically referencing `#5`.

---

### Task 4: Scaffold Astro Starlight docs site and extend contract tests

**Blocked by:** Task 3
**GitHub Issue:** #6

- [ ] **Step 1:** Scaffold `site/` (outside `plugins/task-runner/`) with `pnpm`, Astro `^7.5.5`, `@astrojs/starlight` `^0.43.4`, `passthroughImageService()`, splash landing page (`index.mdx`) with `hero.png`, guides, architecture blueprint, and generated API reference.
- [ ] **Step 2:** Run `python3 scripts/gen_api_docs.py`, `pnpm --dir site install`, and verify `pnpm --dir site build` exits `0`.
- [ ] **Step 3:** Extend `plugins/task-runner/test_plugin_contract.py` (guarding repo-only checks when outside repo root).
- [ ] **Step 4:** Verify and commit atomically referencing `#6`.

---

### Task 5: Add GitHub Pages workflow, bump to `v0.6.0`, verify, merge, and tag

**Blocked by:** Task 4
**GitHub Issue:** #7

- [ ] **Step 1:** Add least-privilege `.github/workflows/pages.yml`.
- [ ] **Step 2:** Bump `0.5.2` -> `0.6.0` across manifests, Pi shim, READMEs, and `.agents/plugins/marketplace.json`.
- [ ] **Step 3:** Run full verification gate in worktree, commit atomically referencing `#7`, fast-forward merge to `main`, remove worktree and branch, re-run full verification gate on `main`, create annotated tag `v0.6.0`, and push `main` + tags.

---

### Task 6: Enable GitHub Pages, update repo metadata, and close release issues

**Blocked by:** Task 5
**GitHub Issue:** #8

- [ ] **Step 1:** Enable GitHub Pages (`build_type=workflow`) and trigger/verify `pages.yml`.
- [ ] **Step 2:** Update GitHub repository description and homepage URL (`https://averyfreeman.github.io/task-runner/`).
- [ ] **Step 3:** Close GitHub Issues `#3`–`#8` citing merged commit SHA, `v0.6.0`, and live docs URL.

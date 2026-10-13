---
name: usipdip-ship
description: 'Trigger words: "Ship", "Entrega", "prepara el PR", "revisa y sube", "listo para PR" (any case), or when a USIPDIP feature branch is code-complete. Take a branch from code-complete to an open PR following docs/notes/working-method.md §5 D: tests narrowest first, /code-review plus the CodeRabbit CLI in a worktree, fixes, a PR description with a Mermaid sequence diagram and the pending.md cross-check, push, compare link. Never merges, deploys, loads or migrates: those wait for the owner''s yes.'
---

# USIPDIP Ship — from a finished branch to a reviewed PR

Last phase of the method: **plan** (`usipdip-plan`) → build → **ship** (this skill). Project root on the PC:
`C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`; other sessions share this checkout, so check
`git branch --show-current` before every commit. Reply in Spanish.

## 1 · Branch ready
- On `claude/<slug>`, every change committed with explicit paths; nothing of the owner's (`.gitignore`, untracked
  folders) staged. `git log --oneline <base>..HEAD` matches the plan's task.
- Base: `$base = git merge-base HEAD origin/main` (fetch first). The diff (`git diff --stat $base HEAD`) holds only this
  task's files.

## 2 · Tests (narrowest first; report what ran and what did not)
- Backend: the touched test files, then the related package; on the PC through the dev API container
  (memory "Testing a worktree": `docker cp` the backend into `usipdip-dev-api-1:/tmp` and run pytest there). Docker off →
  say so; CI runs them.
- Frontend (in `frontend/`, what CI runs): `npm run lint`, `npm run test` (Vitest), `npm run build` (type check);
  never Playwright against shared or prod state.
- Migrations: `alembic heads` = one head; upgrade + downgrade on the isolated dev database only.

## 3 · Two reviews
1. **`/code-review`** on the branch (level by risk: low for notes-like code, high for schema, pipelines, auth, money).
2. **CodeRabbit CLI** — always in a worktree, committed changes only (plain `review` in the shared checkout would send
   the owner's uncommitted files to CodeRabbit):
   ```powershell
   $wt = "$env:TEMP\claude\cr-<slug>"; git worktree add --detach $wt HEAD
   Set-Location $wt; & "$env:LOCALAPPDATA\Programs\coderabbit\coderabbit.exe" review --committed --base-commit $base --agent -c "<project>\CLAUDE.md"
   Set-Location "<project>"; git worktree remove $wt
   ```
   2–15 min; never `--use-credits`. Auth error → ask the owner to run `coderabbit auth login`. Limit → `coderabbit usage`.
   Cloud session: no CLI there → note "CodeRabbit: pendiente en el PC" in the PR.
3. Fix every finding that is right (new commits, tests again); for each one rejected, one line why. Re-run CodeRabbit
   only if the fixes were substantial.

## 4 · PR description (the review record; the handoff only links it)
```markdown
## Summary            — what and why, 3–5 lines; the plan / PRD link
## Changes            — files grouped by layer (schema · pipeline · API · page · notes)
## Sequence           — Mermaid sequenceDiagram, only when a pipeline or the schema changed
## Data pillars       — the plan's C block, updated to what was built (cumple / hueco)
## Tests              — what ran and the result; what did not and why
## Reviews            — /code-review level + findings fixed/rejected; CodeRabbit findings fixed/rejected
## Pending cross-check — the pending.md lines this closes or opens
## After merge        — deploy (services, window :45→:30 UTC), migration, dry run → apply; each needs the owner's yes
## Rollback
```

## 5 · Open the PR (no `gh` on the PC)
- `git push -u origin <branch>` (pushing a feature branch is routine; never push `main`/`master` without the owner).
- Compare link: `https://github.com/rafaerramir/USIPDIP/compare/main...<branch>?expand=1`. The owner opens it, or Claude
  does in the browser pane when asked, pasting the description. CI is read in the browser pane, never polled in a loop.
- Never merge, deploy, migrate or load from this skill.

## 6 · Record
Session log: branch, commits, tests, both reviews (counts), PR link. `pending.md`: the task's line → "PR abierto,
espera merge del owner". Toolchain: a first use or a changed limit of a tool → `docs/notes/toolchain.md`.
Reply: **Rama y PR** · **Tests** · **Revisiones** (code-review / CodeRabbit: found, fixed, rejected) · **Espera de ti**
(merge; then deploy as a separate yes) · **Siguiente paso**.

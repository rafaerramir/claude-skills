---
name: usipdip-continue
description: 'Trigger words: "New Session" or "USIPDIP Continue" (any case, any session, any folder). The one USIPDIP session routine: start from the SessionStart hook block (tier 0), verify against git and the Oracle server, plan before changing anything, continue the next steps in order, reply with a fixed template, close with the end routine. Owner''s rules: dry run first, the owner''s yes for every deploy, apply, load, migration, deletion, download and server container start. Use whenever the owner types "New Session" or "USIPDIP Continue".'
---

# USIPDIP Continue (also "New Session")

Runs inside the current conversation. Project: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`
(branch `master`); use absolute paths. If this session cannot reach that folder: a cloud session with the repo cloned
→ `usipdip-cloud`; otherwise say so in one line and stop.
The state is never in this skill: it is in the notes, git and the server.

## 0 · Which window is this (20 Oct 2026, owner)
- **`New Session tarea <slug>`** (or the owner names a task) → **task window**: read ONLY
  `outputs/handoffs/tasks/<slug>.md` and what it names. No hook block re-read, no handoff, no `pending.md`, no vault
  orientation. Check its `Modelo recomendado` line against the model in use and say so in one line if they differ.
  Work the brief with the skills it names; stop and report if it proves bigger than the brief. Close with
  `end-session` §0 (task mode: an inbox report only).
- **`New Session`** with no task → **orchestrator**: follow `usipdip-orchestrate` (it uses §1–§3 below once, then
  writes briefs and dispatches). Open the reply with the queue and a model/effort recommendation per item
  (`usipdip-orchestrate` §2).

## 1 · Read (tier 0 is already in context)
- **Tier 0, never re-read:** `CLAUDE.md`, `MEMORY.md` and the SessionStart hook block (time, git, handoff age, State,
  Next 1–3, Owner decisions, immediate Traps, Running, pending's top block, graph freshness). No hook block → run
  `python infra/scripts/session_context.py start` once. New Claude account (empty memory) → `docs/notes/account-transfer.md`.
- **Tier 1:** `.\infra\scripts\usipdip.ps1 status` only.
- **Vault orientation, once:** `raw/index.md` and the newest rows of `raw/logs/index.md` (newest evidence), `outputs/index.md`.
- **Tier 2, only what the task touches, one section at a time:** the `pending.md` item, the
  `outputs/planning/integration-status.md` row, the audit plan phase, the newest session log (search, never whole).
- **By trigger:** before a deploy, load, migration, deletion or server command → `docs/notes/operating-traps.md` and
  `docs/notes/working-agreements.md`. Code question → `.\infra\scripts\graphify.ps1 query "<q>" --budget 1000` first.
  Any page or component change → load `impeccable` before editing. Hook says STALE, or notes disagree with git/server
  → read more and say so. **Before any plan** → `docs/notes/working-method.md` (§3 pillars when the schema or a
  pipeline is touched; §5 checklist always) and `docs/notes/toolchain.md` §1 to pick the tools.
- Never read a big file whole; filter output at the source but keep the failure message.

## 2 · Verify (read-only)
- Time from PowerShell `(Get-Date).ToUniversalTime()` or the server's `date -u`, never Git Bash.
- Before writing: `git branch --show-current`, `git status --short` (other sessions share this checkout).
- Handoff STALE → compare each Next item with `git log --oneline` since; merged ones are done.
- Server: `usipdip.ps1 status`, or one simple command per `ssh -i ~/.ssh/oracle_usipdip ubuntu@150.136.175.163` call.
- Drift → fix the handoff's State/Next lines in place (check `git status --short outputs/handoffs/latest.md` first).
  A note's `status:` or the documents map wrong for what this session touches → `usipdip-docs` (light mode, §1).
- **Orchestrator window only** (`New Session`, no task; never a task window): regenerate the context pack once at the start,
  `usipdip-docs` §1 step 4 (`generate_context.py --server <commit from the hook block>`), so a reviewer always sees the state
  this session starts from.

## 3 · Plan, then act
**Feature lifecycle (13 Oct 2026, owner):** a page, source, module, table, migration or pipeline change → **`usipdip-plan`**
(sizes S/M/L; a module gets a PRD note with Mermaid) → build on `claude/<slug>` → **`usipdip-ship`** (tests,
`/code-review` + CodeRabbit CLI, PR description, compare link). Then **`usipdip-deploy`** (merged master → server) and
**`usipdip-load`** (dry run → yes → apply → verified coverage); a new data source runs through **`usipdip-source`**
inside its plan; a page through **`usipdip-page`**, a schema change through **`usipdip-migration`**, and anything broken
through **`usipdip-incident`**. This skill keeps only the session; those carry the work.
Non-trivial change → a plan card (≤ 8 lines): `Objective · Files · Data effects · Tests · Rollback · Unknowns · Stop if
… · Owner's yes for …`, closed by the `working-method.md` §5 checklist (A mini-PRD for a new page/source · B design ·
C data pillars for schema/pipeline work · D delivery); a pillar gap is stated, never hidden. Reversible work (reading, branch code with tests, notes, dry runs): do it. Needs the owner: one
question with a recommendation, or the exact command when it starts a server container (Claude does not start or stop
them). Two credible paths with real consequences → offer `council-cascade` only for costly, hard-to-reverse ones.

## 4 · Reply (Spanish)
**Estado verificado** · **Diferencias con las notas** · **Espera de ti** · **Siguiente paso**. Approvals carry the dry-run
numbers. Keep distinct: code exists, tests pass, deployed, job completed, data coverage verified.

## 5 · Length
Near ~100k context or when a piece of work is done: end routine, `/handoff`, suggest "New Session".

## Rules that always apply
- Dry run before any write; one owner's yes = one action (`working-agreements.md`).
- Deploy only :45 → :30 UTC: `.\infra\scripts\usipdip.ps1 deploy [-Services "..."] | Tee-Object raw\logs\<date>-deploy-<sha>.log`;
  never `2>&1`, never `-Force`; check what `master` carries since the running image.
- SEC ≤ 10 req/s across loads; ≤ 3 section loads at once; ≥ 15 GB free on the server disk.
- `git add` / `git commit -- <paths>` explicit only; never stage `.gitignore` or the owner's untracked folders; no
  attribution lines. Never show `.env` values or the owner's e-mail. Free sources only.

## End routine
`wiki/vault-sync.md`, "End, in this order" (or the `end-session` skill). Handoff format: State, Next (3 items, one line
each; the rest lives in `pending.md`), Owner decisions open, Traps (only the coming work's; general ones live in
`docs/notes/operating-traps.md`), Running. Memory: durable cross-session facts only.

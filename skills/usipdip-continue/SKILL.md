---
name: usipdip-continue
description: 'Trigger words: "USIPDIP Continue" (any case, any session, any folder). The canonical USIPDIP session routine: read by tiers (the SessionStart hook block first, about 8k tokens before acting), verify the handoff against git and the Oracle server, plan before changing anything, continue the next steps in order, reply with a fixed template, and close with the end routine. Owner''s rules: dry run first, the owner''s yes for every deploy, apply, load, migration, deletion, download and server container start. Use whenever the owner types "USIPDIP Continue".'
---

# USIPDIP Continue

The canonical routine (start → work → end); `new-session` wraps it. Project: the main checkout
`C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform` (branch `master`). Use absolute paths and
`cd` there for git and `.\infra\scripts\usipdip.ps1`. If this session cannot reach that folder (cloud session, no
access), say so in one line and ask the owner to open the session there; do not guess the state.

The state is never in this skill: it is in the notes, git and the server.

## 1 · Read by tiers (about 8k tokens before acting)
- **Tier 0, already in context, never re-read:** `CLAUDE.md` and `MEMORY.md` (auto-loaded), and the SessionStart hook
  block (time, git, handoff age with commits since, Next, Traps, Running, pending's top block, graph freshness). No
  hook block in this session → run `python infra/scripts/session_context.py start` once and read its output.
- **Tier 1, always:** the handoff's `## State` and `## Owner decisions open` sections (find the headings with
  `Select-String`, then Read that range) and `.\infra\scripts\usipdip.ps1 status`. On a new Claude account (empty
  memory folder): `docs/notes/account-transfer.md` first.
- **Tier 2, only what the task touches, one section at a time:** the `pending.md` item, the
  `outputs/planning/integration-status.md` row, the audit plan phase, the newest session log (search it, never read it
  whole), `docs/notes/working-agreements.md` before any write, deploy or delete.
- **Read more when:** the hook says STALE (handoff or graph); notes and git or the server disagree; a migration,
  deletion, data replacement or deploy is next; a command fails unexpectedly. Before changing an area, search
  `pending.md` and the newest session log for its name: the traps live there.
- **Hard triggers:** code question → `.\infra\scripts\graphify.ps1 query "<q>" --budget 1000` first (overview:
  `god-nodes --top 10`; never read `GRAPH_REPORT.md` whole). Any page or component change → load the `impeccable`
  skill before editing.
- Never read a big file whole; filter command output at the source but keep the failure message.

## 2 · Verify (read-only)
- **Time:** PowerShell `(Get-Date).ToUniversalTime()` or the server's `date -u`, never Git Bash `date`.
- **Git:** the hook line is enough to start. Before writing: `git branch --show-current` and `git status --short`
  (other sessions share this checkout and may have notes dirty).
- **Handoff STALE:** compare each Next item with the commits since (`git log --oneline`) and treat merged ones as done.
- **Server:** `usipdip.ps1 status`, or one simple command per `ssh -i ~/.ssh/oracle_usipdip ubuntu@150.136.175.163`
  call for `docker ps`, `docker logs --tail`, `df -BG /`. Check the long job in Running before starting new work.
- Say plainly what differs from the notes.

## 3 · Plan, then act
Before any non-trivial change, put a plan card in the chat (at most 8 lines):
`Objective · Files · Data effects · Tests · Rollback (code and data) · Unknowns and evidence · Stop if … · Owner's yes for …`
- Reversible work (reading, code on a branch with tests, notes, dry-run reviews): do it.
- Needs the owner: one short question with options and a recommendation, or the exact command when it starts a
  server container (Claude does not start or stop server containers).
- Two or more credible paths with real consequences: offer `ecc:council` (in-session); `council-cascade` only for
  costly or hard-to-reverse decisions.

## 4 · Reply to the owner
The owner writes in Spanish: answer in Spanish. A fixed template, not a line count:
**Estado verificado** · **Diferencias con las notas** · **Espera de ti** (decisions, commands) · **Siguiente paso**.
For an approval, include the dry-run numbers the owner needs. Keep claims distinct: code exists, tests pass, deployed,
job completed, data coverage verified.

## 5 · Session length
Long sessions are the main cost (2 Oct 2026: 96% of use ran above 150k context). When a piece of work is done, or
near ~100k context: run the end routine, `/handoff`, and suggest a fresh session ("New Session").

## Rules that always apply
- Dry run before any write; the owner's explicit yes for each deploy, apply, load, migration, deletion, download and
  container start. One yes covers one action (`working-agreements.md`).
- Deploy only :45 → :30 UTC: `.\infra\scripts\usipdip.ps1 deploy [-Services "..."] | Tee-Object raw\logs\<date>-deploy-<sha>.log`;
  never `2>&1`, never `-Force`. A deploy ships `master`: check what else it carries since the running image.
- SEC ≤ 10 requests/s across all loads; at most three section loads at once; keep ≥ 15 GB free on the server disk.
- `git add` / `git commit -- <paths>` with explicit paths only; never stage `.gitignore` or the owner's untracked
  folders. No attribution lines in commits.
- Never show `.env` values or put the owner's e-mail in a request. Free sources only. Report what was and was not checked.

## End routine
Follow `wiki/vault-sync.md`, "End, in this order". Notes stay small: edit the open block in place, one line per item,
history to the dated session log; if `git status --short <note>` shows another session has it dirty, touch only your
own lines. Obsidian sync runs by itself at session end. Memory: durable cross-session facts only; update the existing
file, delete what proved wrong.

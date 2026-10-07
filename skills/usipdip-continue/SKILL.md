---
name: usipdip-continue
description: 'Trigger words: "USIPDIP Continue" (any case, any session, any folder). Resume the USIPDIP disclosure platform from wherever the last session stopped: open the main checkout, read the current handoff, pending list and integration status, verify them against git and the Oracle server, then carry on with the next steps in order, following the owner''s rules (dry run first, the owner''s yes for every deploy, apply, load, migration, deletion, download and server container start). Use whenever the owner types "USIPDIP Continue".'
---

# USIPDIP Continue

Works from any session or folder. The project lives in the main checkout
`C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform` (branch `master`); use absolute paths, and
`cd` there for git and `.\infra\scripts\usipdip.ps1`. If this session cannot reach that folder (a cloud session, or no
access granted), say so in one line and ask the owner to open the session on that folder or grant access — do not
guess the state.

The current state is never in this skill: it is in the handoff and the notes. Read them; they override anything here.

## 1 · Read, in this order
1. `CLAUDE.md` (project operating manual) and, on a new Claude account, `docs/notes/account-transfer.md`.
2. `outputs/handoffs/latest.md` — running jobs, server version, next steps, traps.
3. The top `[!todo]` of `docs/notes/pending.md`, then the newest dated `docs/notes/session-log-*.md`.
4. `outputs/planning/integration-status.md` (highlighted = done) and, for the full item list,
   `outputs/planning/integration-checklist-*.md` (newest).
5. `docs/notes/working-agreements.md` when an action could write, deploy or delete.

## 2 · Verify before acting (read-only)
- **Time**: PowerShell `(Get-Date).ToUniversalTime()` or the server's `date -u` — never Git Bash `date`.
- **Git**: `git status --short`, `git log --oneline -8`; note commits not pushed (pushing is the owner's).
- **Server**: `.\infra\scripts\usipdip.ps1 status` (PowerShell with UTF-8 console encoding) — running loads, runs in
  flight, disk; or `ssh -i ~/.ssh/oracle_usipdip ubuntu@150.136.175.163` for `docker ps`, `docker logs --tail`,
  `df -BG /`. Compare with the handoff and say plainly what differs.
- Check any long job the handoff says is running (finished? errors? its summary) before starting new work.

## 3 · Continue
Take the handoff's "Next (in order)" list. For each step: do the reversible part yourself (reading, code on a branch
with tests, notes, dry-run reviews); for anything that needs the owner, give one short question with options and a
recommendation, or the exact command line when it starts a server container (Claude does not start or stop server
containers).

## Rules that always apply
- Dry run before any write; the owner's explicit yes for each deploy, apply, load, migration, deletion, download and
  container start. Approval is per action.
- Deploy only :45 → :30 UTC: `.\infra\scripts\usipdip.ps1 deploy [-Services "..."] | Tee-Object raw\logs\<date>-deploy-<sha>.log`;
  never `2>&1`, never `-Force`. A deploy ships `master` — check what else it carries since the running image.
- SEC ≤ 10 requests/s across all loads; at most three section loads at once; keep disk ≥ 15 GB free.
- `git add` explicit paths only; never stage `.gitignore` or the owner's untracked folders (`.claude/`, `CLAUDE.md`,
  `index.md`, `wiki/index.md`, `raw/index.md`, …). No attribution lines in commits.
- Never show `.env` values or put the owner's e-mail in a request. Free sources only. Report honestly what was and
  was not checked.
- Graphify before reading code (`.\infra\scripts\graphify.ps1 query "..."`), `graphify update .` after code edits;
  impeccable for any page or component change.

## Before the session ends
Update the notes in all four folders (`docs/notes/pending.md` + dated session log, `outputs/handoffs/latest.md`,
`outputs/planning/integration-status.md`, `wiki/current-context.md` when the picture changed, `raw/logs/index.md` for new
logs), commit them, then run obsidian-sync in copy mode:
`PYTHONIOENCODING=utf-8 python <obsidian-sync plugin>/skills/obsidian-sync/scripts/sync_to_obsidian.py --mode copy --vault-dir "C:/Users/Shysa/OneDrive/Documentos/Obsidian Vault" --project-dir "C:/Users/Shysa/OneDrive/Escritorio/CapitalWave 1.0/disclosure-platform" --project-name USIPDIP`
(never symlink mode; the script path is in `docs/notes/account-transfer.md` §4).

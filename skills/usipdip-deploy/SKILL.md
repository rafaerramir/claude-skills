---
name: usipdip-deploy
description: 'Trigger words: "deploy", "despliega", "desplegar", "sube al servidor", "pon en producción" (any case), or when merged USIPDIP code must reach the Oracle server. Prepares a deploy: what master carries since the running commit (code, migrations, beat schedule, frontend), the services to rebuild, the :45→:30 UTC window, blocking runs and load containers, what it interrupts, the exact command for the owner, then verifies the server afterwards and records it. Claude never runs the deploy itself; the owner does, on a yes.'
---

# USIPDIP Deploy — from merged master to a verified server

Project root: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`. Reply in Spanish. Read
`docs/notes/operating-traps.md` §Deploys and `docs/notes/working-agreements.md` §Deploys first. The deploy bundles the
PC's local `master` and the server pulls it, builds, runs `alembic upgrade head`, and recreates the named services.

## 1 · What ships (read-only)
- `git branch --show-current`; `git fetch origin`; `git rev-parse --short master` and `origin/main`: master must hold
  exactly the merged work (parallel sessions commit to it — check again right before the command).
- Server commit: `ssh -i $HOME\.ssh\oracle_usipdip ubuntu@150.136.175.163 "cd ~/usipdip && git rev-parse --short HEAD"`.
- `git log --oneline <server>..master` and `git diff --stat <server>..master`, grouped:
  - **migrations** (`backend/migrations/versions/`) → read each; `alembic heads` = one; reversible?
    data rewrite? (a backfill inside a migration needs its own plan and yes);
  - **beat schedule** (`backend/workers/celery_app.py` beat entries) → add `beat` to `-Services`;
  - **frontend** → `frontend`; backend → `api worker`; compose or infra files → say which containers change.
- Notes-only range → no deploy needed; say so.
- CI green on the merged PR (read it in the browser pane).

## 2 · Preconditions
- Window **:45 → :30 UTC** (time from PowerShell). FEC holds :30–:44 and can overrun.
- `usipdip.ps1 status`: no blocking ingestion run, **no one-off load container running** (`deploy` refuses either since
  `7b0eecc`; never `-Force`), disk ≥ 15 GB (images grow).
- **What it interrupts**, said before asking: recreating `worker` cuts a running 15-min price-sync batch (resumes next
  run) and a `refresh_explore`; `beat` only when named; one-off loads are not touched but must not be running.

## 3 · The command (the owner runs it, in the foreground)
```powershell
$OutputEncoding = New-Object System.Text.UTF8Encoding $false; [Console]::OutputEncoding = $OutputEncoding
.\infra\scripts\usipdip.ps1 deploy -Services "api worker frontend" | Tee-Object raw\logs\<UTC date>-deploy-<sha>.log
```
Never `2>&1` (PS 5.1 turns git's stderr into a terminating error mid-deploy), never `-Force`, never as a background job.
Ask for the owner's yes naming the commit, services, migrations and the interruption.

## 4 · Verify
- The log prints `server now at <sha>` = local `master`; migrations ran without error; `alembic_version` =
  the expected head (`usipdip.ps1 sql "select version_num from alembic_version;"`).
- `status` / `docker ps` over ssh: every service up and healthy (in-container health checks use `localhost` or `api`,
  never `127.0.0.1` — TrustedHostMiddleware answers 400).
- One smoke check per change (the new route or page responds; a scheduled task appears in beat's log).
- Interrupted deploy → `docker ps -a` at once and report; nothing is retried without the owner.

## 5 · Rollback (say it before the deploy)
Code: revert the commit on `master` (new commit) and deploy again. Migration: `alembic downgrade` only when the
revision is reversible and with the owner's yes; a data-rewriting migration needs a copy first.

## 6 · Record
`raw/logs/index.md` row for the deploy log; session log (commit, services, migrations, checks); handoff `## State`
(server commit per service, alembic head) and `wiki/current-context.md` state box via `end-session`; any trap met →
`docs/notes/operating-traps.md`.
Reply: **Qué se despliega** (commits, migraciones, servicios) · **Precondiciones** · **Comando** · **Interrumpe** ·
**Espera de ti** · **Verificación** (after).

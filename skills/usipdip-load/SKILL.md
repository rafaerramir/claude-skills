---
name: usipdip-load
description: 'Trigger words: "carga", "load", "backfill", "dry run", "apply", "lanza la carga", "rellenar datos" (any case), or any one-off USIPDIP data load, rebuild or backfill on the Oracle server. Runs the load lifecycle: pre-flight checks (disk, SEC budget, concurrent loads, scheduled windows, deployed code) → dry run → numbers compared with the last verified counts → the owner''s yes → apply → follow-up → coverage verified and recorded. Claude prepares and reads; the owner starts every container. Not for scheduled Celery tasks or deploys (usipdip-deploy).'
---

# USIPDIP Load — one-off load from dry run to verified coverage

Project root: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform` (PowerShell). Reply in Spanish.
Rules come from `docs/notes/working-agreements.md` (§Data, §Docker) and `docs/notes/operating-traps.md` (§Server
containers and loads, §Database): read both before the first command. **"Don't erase data"**: insert-only is the default;
replacing, deleting or overwriting needs its own yes, a copy first and counts on both sides.

## 1 · Pre-flight (read-only; Claude runs these)
- Time: `(Get-Date).ToUniversalTime()`. Scheduled windows: the handoff's `## Running on the server` table; never start
  a heavy load into a window (SEC sweep, company facts, lenses, FEC :30–:44 …) or one that would still run inside it.
- `.\infra\scripts\usipdip.ps1 status`: disk **≥ 15 GB free** after the load's expected growth; **≤ 3 section loads**
  running; nothing in flight that the load would collide with.
- **SEC budget ≤ 10 req/s across everything**: the worker's sweep keeps 5 (`backend/config/rate_limits.yaml`); loads share
  the other 5 through `--rps` (e.g. one at 2.5 + one at 2). Add the running loads' `--rps` before choosing one.
- **The script is deployed:** its last commit (`git log -1 --format=%h -- backend/scripts/<script>.py` and the services
  it imports) is an ancestor of the server commit (`ssh -i $HOME\.ssh\oracle_usipdip ubuntu@150.136.175.163 "cd ~/usipdip
  && git rev-parse --short HEAD"`). Not deployed → `usipdip-deploy` first.
- New or changed script → smoke-run it in `usipdip-dev-api-1` on a tiny slice first; read its `--help` there for flags.
- Last verified numbers: the session log or data note that recorded them; current counts with `usipdip.ps1 sql`
  (read-only; never filter the big 13F/insider/market tables by `created_at` — go through `filing.filing_date`,
  `EXPLAIN` first).

## 2 · Dry run (owner starts it)
Scripts write only with `--apply`. Give the owner one PowerShell block, name never used before (`<x>-dry`):
```powershell
.\infra\scripts\usipdip.ps1 start <x>-dry <script> <args...>
```
Comma lists single-quoted (`--ciks '0000320193,0000789019'`); long lines → a `.ps1` file in the scratchpad and
`Invoke-Expression (Get-Content f -Raw)`. `start` adds the `usipdip.*` labels; a new kind of load gets a row in
`docs/notes/containers.md`.

## 3 · Read the dry run
- `usipdip.ps1 logs <x>-dry 40` (progress lines only; step/year lines need `docker logs -t --tail N` over ssh).
- Save the final output to `raw/logs/<UTC date>-<x>-dry.log` (+ a row in `raw/logs/index.md`).
- Table for the owner: would insert · would update · would skip · errors, next to the last verified numbers and the
  expected range. Explain every difference; a drop or a swallowed row stops the plan (count before you store).

## 4 · Apply (owner's yes for this one action)
Same arguments + `--apply`, new name `<x>-apply`. Say what it adds, how long, the `--rps`, disk growth, and what it must
not overlap. A failed container is never removed to reuse its name: start `<x>-apply2`.

## 5 · Follow up (no polling loops)
Check at sensible points or when the owner asks: `status`, `logs <x>-apply 40`. Errors → `source_error` rows and the log;
diagnose before any retry. Stopping a load (`usipdip.ps1 stop <x>`) is the owner's command; its rows stay.

## 6 · Verify and record
- Counts after vs the dry run's prediction; spot-check 3 rows against the source document (provenance, units, dates).
- Level reached: job completed · **data coverage verified** (only after the counts and the spot-check).
- Notes: session log (commands, numbers, log files) · `pending.md` line · `integration-status.md` row · the data note of
  that source · handoff `## Running` (via `end-session`).

Reply: **Pre-flight** (disk, SEC budget, ventanas, código desplegado) · **Comando** (copy-ready) · **Cifras** (dry run vs
último verificado) · **Espera de ti** (one yes = one container) · **Siguiente paso**.

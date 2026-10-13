---
name: usipdip-incident
description: 'Trigger words: "error", "falla", "caído", "no funciona", "incidente", "se rompió", "unhealthy", "429", "disco lleno", "la página no carga" (any case), or any USIPDIP failure on the server, a load, a scheduled task, the API or the site. Read-only diagnosis first (status, containers, /health, logs, ingestion_run and source_error, disk), matched against the known traps, the failing code path through graphify, then the smallest fix routed to the right skill or an exact command for the owner, and the lesson recorded as a trap. Never restarts Docker Desktop; never restarts a container without saying what runs inside it.'
---

# USIPDIP Incident — something broke

Project root: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`. Reply in Spanish, plainly:
what is broken, since when, what it affects, what is not yet known. **Read before you act**; every write, restart or
retry is the owner's yes. Never restart Docker Desktop. Before asking to restart a container, say what runs inside it.

## 1 · Triage (read-only, minutes)
- Time: `(Get-Date).ToUniversalTime()`. What exactly fails (page, route, load, task), first seen when, who sees it.
- `.\infra\scripts\usipdip.ps1 status` (disk, loads, runs in flight); containers:
  `ssh -i $HOME\.ssh\oracle_usipdip ubuntu@150.136.175.163 "docker ps --format '{{.Names}} {{.Status}}'"`.
- API health: `GET /health` (`backend/api/routers/health.py`: database, redis, opensearch, storage). From inside the
  stack call host `localhost` or `api`, never `127.0.0.1` (TrustedHostMiddleware answers 400).

## 2 · Evidence
- Logs: `usipdip.ps1 logs <load> 80`; a service: `ssh … "docker logs -t --tail 200 usipdip-<svc>-1"`. Save what matters
  to `raw/logs/<UTC date>-incident-<slug>.log` (+ `raw/logs/index.md` row). No secrets or personal data in it.
- Runs and errors (small tables, read-only):
  `usipdip.ps1 sql "select source_key, status, started_at, records_failed from ingestion_run order by started_at desc limit 15;"`
  `usipdip.ps1 sql "select source_key, error_type, count(*) from source_error where created_at > now() - interval '1 day' group by 1,2 order by 3 desc;"`
- Freshness: `/admin/source-health` (`services/source_health/monitors.py` `find_stale_sources`). Sentry/Prometheus when
  configured for that environment.

## 3 · Match and locate
- Known traps first: `docs/notes/operating-traps.md` and `docs/notes/environment.md` (BOM over ssh, `2>&1` in deploys,
  container name reused, SEC 429 → `--rps` budget over 10/s, DDL waiting on *idle in transaction*, disk < 15 GB,
  `127.0.0.1` vs TrustedHost, stray dev worker/beat duplicating loads).
- Code path: `.\infra\scripts\graphify.ps1 query "<failing function or route>" --context call --budget 1000`, then the
  exact lines. Compare with the last deploy (`git log <previous server commit>..<server commit>`): a regression?
- State the cause with its evidence, or say it is still a hypothesis.

## 4 · Fix, routed (smallest that works)
| Kind | Route |
|---|---|
| Code bug | branch → test that reproduces it → fix → `usipdip-ship` → `usipdip-deploy` |
| Data gap or bad rows | `usipdip-load` (dry run first; insert-only preferred; never delete without a copy and a yes) |
| Schema | `usipdip-migration` |
| Server action (stop a load, restart a service, free disk) | exact PowerShell command for the owner, with what it interrupts |
| External (source down, 429, terms changed) | wait/back off; `rate_limits.yaml`; owner informed; `source_registry` note |

## 5 · Record (the incident is closed only when written down)
Session log: an incident section (timeline UTC, impact, cause, evidence, fix, what was not verified). New lesson →
`docs/notes/operating-traps.md` (one line, dated). Follow-up → `pending.md`. Handoff Traps if the coming work meets it.
Reply: **Qué falla** · **Evidencia** · **Causa** (o hipótesis) · **Arreglo propuesto** · **Espera de ti** · **Siguiente paso**.

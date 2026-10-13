---
name: usipdip-source
description: 'Trigger words: "nueva fuente", "fuente nueva", "new source", "registrar fuente", "integrar <fuente>", "añadir datos de <fuente>" (any case), or any USIPDIP work that brings data from a source not yet in backend/config/source_registry.yaml. Onboards a source end to end: free-and-legal gate, usage_restriction_code, registry and rate-limit entries, client → raw archive → Pydantic parser → transactional ingest built on the six data pillars, visibility and disclaimers, tests, the live registry row before the first load. A specialisation of usipdip-plan; hands the load to usipdip-load and the release to usipdip-ship / usipdip-deploy.'
---

# USIPDIP Source — onboarding a data source

Project root: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`. Reply in Spanish. Plan first
with `usipdip-plan` (a source is size M; with several tables or pages, L → PRD). This skill is the source-specific
checklist inside that plan and the build. Code facts: `.\infra\scripts\graphify.ps1 query "<q>" --budget 1000` first.

## 1 · Gate: free and legal (stop here if it fails)
- **Free only** (owner's rule): no paid plan; a free tier counts only if its terms allow our use (storage, display,
  attribution). Record price page and date.
- Terms: `terms_url`, version/date, redistribution, attribution, personal data (people as individual contributors,
  officials, employees), robots/ToS on scraping. Nothing is bypassed (no CAPTCHA, no login walls, no paywalls).
- **`usage_restriction_code`** from `backend/models/enums.py` `UsageRestrictionCode` (`none`,
  `gov_official_disclosure_13107`, `fec_individual_contributor`, `finra_equity_data`, `cusip_internal_only`,
  `exchange_market_data_licensed`, `lda_lobbying_attribution_required`). None fits → propose a new code (enum migration,
  owner's decision). Flags `allow_display / allow_export / allow_api_access / allow_paid_plan_inclusion` are the owner's.
- Downloads from portals that need the owner's OK (e.g. FPPC Form 700) wait for it.

## 2 · Registry and limits (code, on the branch)
- `backend/config/source_registry.yaml` entry: `source_key, display_name, terms_version, terms_url, base_url, auth_type,
  schedule, last_verified, usage_restriction_code`, the four flags, and a comment with the reasoning.
- `backend/config/rate_limits.yaml`: requests per second (conservative; SEC sources share the 10/s ceiling — the worker
  keeps 5). API key → a setting name in `backend/config/settings.py` and `.env.example` / `infra/.env.example`; never a value anywhere.
- These are shared files: `git diff` before editing (other sessions touch them).

## 3 · Pipeline on the six stages (method §3; new code meets every pillar)
| Stage | Where | Must |
|---|---|---|
| 1 Collection | `backend/services/<source>/client.py` | `RateLimitedClient`; `archive_raw_document` (object store, content hash) before parsing; retries |
| 2 Preparation | `parser.py` | Pydantic v2 models with `@field_validator`/`@model_validator`; `parser_version`; original units and reported ranges kept; missing → NULL + confidence, never invented |
| 3 Entry | `ingest.py` | `ingestion_run` row; atomic unit = one document or batch; `ON CONFLICT` upserts setting `updated_at`; bad record → SAVEPOINT + `source_error` |
| 4 Processing | Celery task / one-off script in `backend/scripts/` | dry run by default, writes only with `--apply`; never inside a request |
| 5 Output | router + `services/source_visibility.py`, `services/redistribution.py` | restricted data hidden in API, cache, alerts, exports, AI; disclaimer (`usage-restriction-disclaimer.tsx`); advice-style output ADMIN-only |
| 6 Storage | models + Alembic | `Numeric` for money; NOT NULL on keys; FKs with explicit `ondelete`; `created_at`+`updated_at`; `CheckConstraint`; `UniqueConstraint` on the logical key; history as new rows, not overwrites |

Migrations: `alembic heads` before writing (one head); test upgrade/downgrade on a private `*_test` database.

## 4 · Tests
Parser fixtures from public samples (no personal data beyond what the source publishes, trimmed); unit tests for
validators, upsert idempotence (run twice → same rows), visibility rules. Narrowest first (`usipdip-ship` §2).

## 5 · Live, in this order (each step the owner's yes)
1. Ship and merge the branch (`usipdip-ship`), deploy (`usipdip-deploy`).
2. **Registry row before the first load** (method §3.3 rule 5): `apply_source_decision <key> --create --reason
   "Owner's decision <date> …"` as a dry run, then with `--apply` (both through `usipdip-load`'s start commands).
3. First load: `usipdip-load` (small slice → full). A schedule (Celery beat) is a deploy with `beat` in `-Services`.
4. `/sources` shows it; "Last retrieved" fills after its first recorded run; `source_health` monitors it.

## 6 · Notes
`docs/PIPELINE_DECISIONS.md` (restriction code and why) · `outputs/planning/integration-status.md` row · a data note in
`docs/notes/` (what, coverage, traps) · `wiki/project-architecture.md` line · `pending.md`.
Reply: **Gate** (gratis / términos / código de restricción) · **Plan por etapas** · **Pilares** · **Espera de ti** · **Siguiente paso**.

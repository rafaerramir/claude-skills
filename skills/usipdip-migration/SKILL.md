---
name: usipdip-migration
description: 'Trigger words: "migración", "migration", "alembic", "cambiar esquema", "nueva tabla", "añadir columna", "constraint", "índice" (any case), or any USIPDIP change to backend/models or backend/migrations. Writes a safe Alembic migration: one head checked first, models on the six data pillars, autogenerate then hand review (enums, defaults, big-table locks, CONCURRENTLY, NOT VALID then VALIDATE), upgrade/downgrade/upgrade on a private test database, read-only production counts for any new constraint, then usipdip-deploy (which runs upgrade head). Never touches production directly.'
---

# USIPDIP Migration — schema changes without surprises

Project root: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`. Reply in Spanish. Rules:
`docs/notes/working-method.md` §3 (pillars) and §4 (G3–G5), `docs/notes/environment.md` §Migrations,
`docs/notes/operating-traps.md` §Tests and worktrees. Production gets the migration only through `usipdip-deploy`
(the deploy runs `alembic upgrade head`), on the owner's yes.

## 1 · Before writing
- `alembic heads` = **one** head (dev container: `docker exec usipdip-dev-api-1 alembic -c backend/alembic.ini heads`).
  Two heads from another session → an `alembic merge` revision, documented. Check `git status` of
  `backend/models/__init__.py` (shared file).
- Graph first: `.\infra\scripts\graphify.ps1 explain "<Model>"` and `query "<table> usages" --context call` to see who
  reads and writes the table.

## 2 · Model (new tables meet every pillar; existing ones only what the owner approved)
- `Base`, `uuid_pk()`, `utcnow()` from `backend/models/base.py`; sourced rows carry `ProvenanceMixin` (13 provenance
  fields) or, for the biggest tables, `DocumentProvenanceMixin`.
- Accuracy `Numeric(p, s)` for money and quantities · completeness NOT NULL on keys and report dates · consistency FKs
  with explicit `ondelete` (`RESTRICT`; `CASCADE` only for owned children) · timeliness `created_at` (server default)
  + `updated_at` (set explicitly in every `ON CONFLICT DO UPDATE`) · validity `CheckConstraint` · uniqueness
  `UniqueConstraint` on the logical key. History of changing values = new rows, not overwrites. Soft delete
  (`is_active`/`deleted_at`) for master data.

## 3 · Revision: autogenerate, then review by hand
`alembic -c backend/alembic.ini revision --autogenerate -m "<what>"` in the dev container; then check:
- drops or renames autogenerate guessed wrong; PostgreSQL enum changes (`ALTER TYPE … ADD VALUE`); server defaults;
  index and constraint names; `downgrade()` really reverses.
- **Big tables** (13F, insider, market, filing): `ADD COLUMN` nullable or with a constant default is metadata-only in
  PostgreSQL 17; indexes `CREATE INDEX CONCURRENTLY` inside `op.get_context().autocommit_block()`; new `CHECK`/FK as
  `NOT VALID`, then `VALIDATE CONSTRAINT` in a later revision; set a `lock_timeout`. No data backfill of a big table
  inside a migration: a separate script through `usipdip-load`.
- One table per revision when it changes existing data rules (G4: owner's yes each).

## 4 · Test
- Private test database (`${DATABASE_URL%/*}/<name>_test`), never the shared `usipdip_test`: upgrade → downgrade →
  upgrade; model and repository tests; worktree code runs per memory "Testing a worktree".
- DDL hangs → `pg_stat_activity` (sessions *idle in transaction*).

## 5 · Production evidence (read-only, before asking)
For any new NOT NULL, CHECK, UNIQUE or FK on existing data: a violation count with `usipdip.ps1 sql` (read-only;
`EXPLAIN` first; never filter big tables by `created_at`). Violations > 0 → stop: plan the data fix first.

## 6 · Ship and record
`usipdip-ship` (PR shows the revision id, up/down tested, the counts) → merge → `usipdip-deploy` (names the revision and
lock risk). Notes: `wiki/project-architecture.md` line; `docs/notes/working-method.md` §3.2 counts and §4 row if a pillar
gap closed; the data note of the table.
Reply: **Revisión** (id, tablas, reversible) · **Pilares** · **Pruebas** · **Cifras de producción** · **Espera de ti**.

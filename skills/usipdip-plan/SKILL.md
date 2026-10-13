---
name: usipdip-plan
description: 'Trigger words: "Plan", "Planifica", "planea", "nuevo módulo", "nueva página", "nueva fuente" (any case), or any USIPDIP work that adds a page, a data source, a module, a table, a migration or a pipeline change. Turn one item of the queue into an approved plan following docs/notes/working-method.md: a plan card closed by the A–D checklist, and for a module a PRD note with Mermaid diagrams, page structure map and the six data pillars. Ends with the owner''s yes; writes notes only, never code, never the server. Not for one-line fixes, notes-only work or questions.'
---

# USIPDIP Plan — from a queue item to an approved plan

Middle phase of the method (`docs/notes/working-method.md`): **plan** (this skill) → build on a branch → **ship**
(`usipdip-ship`). The session routine (`usipdip-continue` / `usipdip-cloud`) calls it before any non-trivial change.
Project root on the PC: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`. Reply in Spanish.

## 1 · Size the work (decides how much to write)
| Size | Examples | Output |
|---|---|---|
| **S** small | a field, a filter, a fix touching ≤ 3 files, no schema | plan card in chat (≤ 8 lines) + §5 checklist lines that apply |
| **M** feature | a new page, a new API route, a new source, one table or migration | plan card + mini-PRD (§5 A) in chat; owner's yes; then a line in `pending.md` |
| **L** module | several pages, a pipeline, several tables, a new section of the site | **PRD note** in `outputs/planning/<slug>-prd-<YYYY-MM-DD>.md` from `prd-template.md` (this folder) + plan card in chat |

Unsure between two sizes → take the larger. Several L modules at once → one PRD each; never one PRD for unrelated work.

## 2 · Read only what the plan needs (tiers; sections, never whole files)
- `docs/notes/working-method.md` §5 (always) and §3 (schema or pipeline); `docs/notes/toolchain.md` §1.
- The `pending.md` item and the `outputs/planning/integration-status.md` row the work comes from; the source review or
  inventory it cites (e.g. `outputs/reviews/...`).
- Code: `.\infra\scripts\graphify.ps1 query "<question>" --budget 1000` first (cloud: `rg` with narrow globs); then the
  exact files by line range. Database facts: `usipdip.ps1 sql` read-only counts (never `created_at` on the big 13F,
  insider or market tables — `docs/notes/operating-traps.md`).
- UI: load `impeccable` and read `DESIGN.md` + `PRODUCT.md` sections before drawing the structure map.
- Legal: `source_registry` row and `usage_restriction_code` of every source shown; advice-style output is ADMIN-only.

## 3 · Write the plan
**Plan card (always, ≤ 8 lines):** `Objective · Files · Data effects · Tests · Rollback · Unknowns and evidence · Stop if
… · Owner's yes for …`.

**Checklist (closes every card; write "no aplica" rather than skip):**
- **A · Product** — who uses it, the question it answers, MVP scope (first / later), shown vs hidden, done-when.
- **B · Design** — `impeccable` loaded; structure map (pages, modals, roles, empty/error states); `DESIGN.md` tokens and
  components reused; edits surgical (no global-style rewrites).
- **C · Data pillars** — stages 1–6 named for this pipeline; accuracy · completeness · consistency · timeliness ·
  validity · uniqueness each "cumple / no aplica / hueco + por qué"; legal flag; soft delete or rebuild. New tables follow
  every pillar; existing tables are not migrated to them without the owner's yes (method §4 G-items).
- **D · Delivery** — branch `claude/<slug>`, tests narrowest first, `usipdip-ship` (`/code-review` + CodeRabbit CLI),
  dry-run numbers expected, the owner's yes per action, rollback, notes to update.

**PRD note (size L):** copy `prd-template.md`, fill every section, keep it ≤ ~200 lines; Mermaid diagrams must reflect
the real code paths and tables (name them), not an ideal. Starting point: `.\infra\scripts\graphify.ps1 export
callflow-html` (Mermaid call-flow from the code graph, local, no LLM; first use → check where it writes and record it in
`docs/notes/toolchain.md`) and `graphify.ps1 path "<A>" "<B>"` for one flow; copy only the relevant part and check it
against the code. Add the note to `outputs/planning/index.md` (and
`outputs/index.md` if that index lists plans). Status `draft` until the owner's yes, then `active`.

## 4 · Split into tasks
One feature = one branch = one PR. Break the plan into ordered tasks, each shippable on its own (backend route → page →
data load), and write them as lines in `docs/notes/pending.md` (exact next action, whose yes) — never a separate
`todo.md`. The handoff's Next carries only the first one.

## 5 · Stop for the owner
Reply: **Plan** (card) · **Checklist A–D** · **Tamaño y entregables** (PRD link if L) · **Espera de ti** (one question with
a recommendation, or "¿apruebas?") · **Siguiente paso**. Nothing is built before the yes. A rejected idea → one line in
the session log and, if it is a durable rule, in `docs/notes/working-method.md` or memory, so it is not proposed again.

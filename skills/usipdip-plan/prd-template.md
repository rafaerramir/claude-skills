---
title: <Module> — PRD
aliases: []
tags: [planning/prd, project/usipdip, status/draft]
type: plan
status: draft
created: YYYY-MM-DD
updated: YYYY-MM-DD
source: ["<pending.md line / review note / owner's request, date>", "code at <commit>"]
related: ["[[docs/notes/working-method]]", "[[docs/notes/pending]]", "[[outputs/planning/integration-status]]"]
---

# <Module> — PRD

> [!info] Status
> Draft until the owner's yes. Method: [[docs/notes/working-method]] §5. Facts are marked *code-observed*,
> *prod-verified* (with date) or *estimate*.

## 1 · Problem and users
- User stories: "As <role>, I want <capability> so that <outcome>." (3–6)
- The question each page answers. What this module does **not** do.

## 2 · MVP scope
| In the MVP | Later | Out |
|---|---|---|

Done-when: <observable result on the site / API / data>.

## 3 · Architecture
```mermaid
flowchart LR
  src[Source] --> col[Collection: client + object store] --> prep[Parser / Pydantic] --> db[(PostgreSQL)]
  db --> api[FastAPI route] --> ui[Next.js page]
```
Name the real modules: `backend/services/...`, `backend/routers/...`, `frontend/app/...`.

## 4 · Data model
```mermaid
erDiagram
  ENTITY ||--o{ CHILD : has
```
| Table (new / existing) | Key / unique | FKs (`ondelete`) | Checks | Rows (prod, date) |
|---|---|---|---|---|

## 5 · Data pillars (method §3)
| Stage / principle | This module | Status |
|---|---|---|
| 1 Collection · 2 Preparation · 3 Entry · 4 Processing · 5 Output · 6 Storage | | |
| Accuracy · Completeness · Consistency · Timeliness · Validity · Uniqueness | | cumple / no aplica / hueco + por qué |

Legal: `source_registry` key, `usage_restriction_code`, what is hidden from non-admin users. Deletes: soft delete or rebuild.

## 6 · Page structure (UI modules)
| Route | Role (public / user / ADMIN) | Sections | Modals / drawers | Empty / error states | Data (API) |
|---|---|---|---|---|---|

Design: `DESIGN.md` tokens and components reused; `impeccable` pass before build.

## 7 · Delivery
| # | Task (one PR each) | Branch | Tests | Dry run / load | Owner's yes |
|---|---|---|---|---|---|

Rollback per task. Risks and traps (link [[docs/notes/operating-traps]]).

## 8 · Open questions
- One line each, with Claude's recommendation.

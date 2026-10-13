---
name: usipdip-page
description: 'Trigger words: "página", "nueva página", "pantalla", "componente", "vista", "frontend", "rediseña", "UI" (any case), or any USIPDIP change to a Next.js page or component. Builds a page the method''s way: impeccable loaded, the structure mapped before code (route, role, sections, modals, loading/empty/error/restricted states, API contract, disclaimers), the API first when data is missing, surgical edits that reuse DESIGN.md tokens and components, lint + Vitest + build, a visual check in the browser pane at phone and desktop width, then usipdip-ship. Not for backend-only work.'
---

# USIPDIP Page — a page or component, structure first

Project root: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`. Reply in Spanish. Comes after
`usipdip-plan` (block B) and ends in `usipdip-ship`. **Load the `impeccable` skill before any edit** (owner's rule).

## 1 · Orient (graph first, then exact files)
- `.\infra\scripts\graphify.ps1 query "<the closest existing page and its data>" --budget 1000`; then read only that page.
- Layout of the frontend (code-observed 13 Oct 2026): routes `frontend/src/app/<route>/page.tsx` (admin pages under
  `app/admin/<x>/`); one data client per domain `frontend/src/lib/<domain>.ts` with `<domain>.test.ts`; components
  `frontend/src/components/<domain>/`; disclaimers `lib/disclaimers.ts` + `components/usage-restriction-disclaimer.tsx`;
  session role `lib/auth.ts` (`public | user | admin`).
- `DESIGN.md` and `PRODUCT.md`: the sections for the components and tone in play (sections, not whole files).

## 2 · Structure map (write it before any code; it goes in the plan or the PR)
| Item | Answer |
|---|---|
| Route and nav entry | `/…`; where it is linked from |
| Role | public / user / admin. **Security is the API's job**: admin routers carry `Depends(require_role(UserRole.ADMIN))` (`backend/api/deps.py`); hiding a link is not protection |
| Sections | top to bottom, each with the question it answers |
| Modals / drawers | trigger, content, close behaviour |
| States | loading · empty (why, what next) · error · restricted (source not displayable) · partial data |
| Data contract | API route + Pydantic schema (`backend/schemas/…`); fields shown; units and dates as reported |
| Legal | disclaimer per `usage_restriction_code`; source attribution; estimates and model output labelled; advice-style output ADMIN-only |

## 3 · API first when data is missing
Router `backend/api/routers/<domain>.py` + schema; visibility through `services/source_visibility.py` /
`services/redistribution.py`; tests. A new source behind it → `usipdip-source`.

## 4 · Build (surgical)
- Client function in `lib/<domain>.ts` with a test; page and components reuse existing tokens and components; no global
  style rewrites; no new dependency without `docs/notes/toolchain.md` §4 (free, compatible, maintained).
- Text: plain and exact; numbers with units and dates; never present an estimate as a source fact.
- Host Python edits to `.ts` files: `PYTHONUTF8=1` (cp1252 once corrupted `entities.ts`).

## 5 · Check
- `npm run lint`, `npm run test` (Vitest), `npm run build` (type check) in `frontend/` — what CI runs.
- Visual: the dev stack (`docker compose -p usipdip-dev up -d postgres redis opensearch object-store api frontend` —
  the owner starts it) and the browser pane at `http://localhost:<port>/<route>`, at phone (375 px) and desktop width,
  light and dark; keyboard focus and contrast. Never Playwright against shared or production state.
- `impeccable` critique/polish pass on the result; fix what it finds that the plan scoped.

## 6 · Hand off
`usipdip-ship` (PR with the structure map and before/after screenshots). Reply: **Mapa de estructura** · **Cambios** ·
**Comprobaciones** (lint/test/build/visual) · **Espera de ti** · **Siguiente paso**.

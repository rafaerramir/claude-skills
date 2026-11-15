---
name: usipdip-docs
description: 'Trigger words: "actualiza los documentos", "mapa de documentos", "audita documentos", "estado de los documentos", "docs sync" (any case), or called by `end-session` (§2 step 4c), the orchestrator''s "sincroniza" and `usipdip-continue` when a document''s state changed. Keeps the USIPDIP documentation true: the documents map (docs/notes/project-documents-map.md), each note''s status/updated lifecycle with the evidence behind it, folder indexes, and open items found in documents that pending.md lacks. Writes notes only; never code, never the server. Also regenerates the context pack for newcomers and AI auditors (outputs/context-packs: implementation inventory from the code, documents manifest). Light mode (a few lines) every session; full audit on request.'
---

# USIPDIP docs (notes writer, owner's design, 15 Nov 2026)

Why a separate skill: `end-session`, `usipdip-continue` and "sincroniza" stay short and only point here; this body loads
only when a document's state must change. Reply in Spanish. Project root
`C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform` (absolute paths, PowerShell, `python`).

Writes: `status:` / `updated:` of notes, a dated callout under the frontmatter, `docs/notes/project-documents-map.md`,
folder `index.md` lines, one line per open item in `docs/notes/pending.md`, and (full audit) one report in
`outputs/planning/`. Never: raw content, code, `CLAUDE.md`, `PRODUCT.md`, a note another session has dirty beyond your own
lines, the owner's untracked files, anything on the server.

## 0 · Before writing
- `git rev-list --count HEAD..master`: more than 0 → say it; this checkout's notes may be older than `master`'s. Do not
  claim a document is current; write only what you can show, and mark the rest "sin comprobar en master".
- `git status --short <file>` for each file you will touch; time from PowerShell `(Get-Date).ToUniversalTime()`.

## 1 · Light mode (every session, one pass, ≤ 1 page of reads)
Input: `git diff --name-only <session start>..HEAD`, the inbox reports of this sync, and what this session did.
1. **New, moved or renamed knowledge note** → its row in the right section of `project-documents-map.md` and the line in
   its folder's `index.md` (`/vault-index` rules). Not listed anywhere = not found by the next session.
2. **A document's subject changed state** → move its `status:` one step on the ladder below, set `updated:`, and add the
   callout. Only notes this session made untrue; never a sweep.
3. **Open work found inside a document and absent from `pending.md`** (search by key words AND by reading the section) →
   one line in the top block of `pending.md`, exact next action, whose yes. Never delete or reword others' lines.
4. **Regenerate the context pack on EVERY use of this skill** (owner, 15 Nov 2026: it must be current whenever the skills
   run; ~8 s; writes only when a body changed):
   `python -I C:\Users\Shysa\claude-skills\skills\usipdip-docs\generate_context.py --server <server commit>`
   Take the server commit from the SessionStart hook block ("Server (live, read-only ssh): commit ...") or the handoff. The
   script **never contacts the server** (an unattended ssh from a script was refused by the permission classifier on 15 Nov).
   `--server` omitted → it reuses the previous run's value and labels it "último conocido, no re-comprobado"; no value ever →
   "no comprobado". It writes three generated files in `outputs/context-packs/` (**never edit them by hand**):
   `implementation-inventory.md` (code at `master`: routes, tables, Celery + beat, sources, lenses, pages, each compared with
   the server commit), `documents-manifest.md` (every knowledge document from the working tree) and `usipdip-audit-bundle.md`
   (guide + inventory + manifest + map in one file, for an outside AI that cannot read the repository; it does not carry the
   documents' own text; `--no-bundle` skips it). Entry point for a newcomer or an AI auditor: `AUDITOR-START-HERE.md`
   (hand-written, stable: edit it only when the reading order, rules or what-is-not-in-the-repo change). Commit the generated
   files with the notes (explicit paths).
5. Nothing else changed → one line for the session log: "documentos: sin cambios; context pack: <escrito|sin cambios>".

### Status ladder and its evidence (never skip a rung, never overclaim)
| Status | Means | Minimum evidence to write it |
|---|---|---|
| `draft` | proposed, nothing approved or built | the note itself |
| `active` | approved by the owner, or built and in use | the owner's yes (chat, dated), or the commit that builds it |
| `verified` | built, deployed and checked | the commit is an ancestor of the **server's** commit (`git merge-base --is-ancestor <commit> <server commit>`) **and** a read-only check on the server or the owner's pasted output |
| `superseded` | replaced | link to the replacement in the callout |
| `archived` | history only, kept | one line saying why |
Git ancestry alone proves **deployed code**, not behaviour or data: write `active` with the callout "in server commit
`<sha>`, behaviour not verified". Keep the project's levels apart: code exists · tests pass · merged · deployed · job
completed · data verified. Estimates, proposals and unsourced claims stay labelled as such.

### Callout (under the frontmatter, English or Spanish as the note)
`> [!done] Status <date> (<code and git | server read-only | owner's yes>)` then ≤ 4 lines: what is built (commit),
where it is deployed or not, what remains, link to pending or the replacement.

## 2 · Full audit (on request, or monthly)
1. `python -I C:\Users\Shysa\claude-skills\skills\usipdip-docs\doc_status.py --days 14` (or the project copy): statuses,
   notes without frontmatter or status, drafts older than 14 days, notes no tracker mentions, recent notes missing from
   the map. It reads and writes nothing.
2. Read only the open sections (`Next`, `Open`, `Owner decisions`, `Sequence of tasks`, `Not verified`) of the drafts and
   the unmentioned notes, one section at a time.
3. Per item: **done?** (code, `git log`, ancestry of the server commit) · **in pending?** (grep key words in
   `pending.md`, `integration-status.md`, `latest.md`, then read the hit; a keyword miss is a candidate, not a proof).
4. Write `outputs/planning/docs-audit-<date>.md` (template: `docs-audit-2026-11-15.md`: scope and limits first; sections:
   done but still draft · open and not in pending · stale · up to date · confirmation · statuses changed). Add it to
   `outputs/planning/index.md` and the map; put the confirmed gaps in `pending.md` after the owner's yes.
5. Changing many statuses at once needs the owner's yes ("Actualizar estados"); light mode never does.

## 3 · How to write (all modes)
- Notes are CRLF, UTF-8 without BOM. Edit with the Edit tool, or Python with `open(..., newline='')`; afterwards
  `git diff --stat <file>` must show only your lines (a whole-file diff means line endings broke: restore and redo).
- Frontmatter per `CLAUDE.md` (`title, aliases, tags, type, status, created, updated, source, related`); statuses
  `draft | active | verified | superseded | archived`; wikilinks `[[note]]`; a note with no frontmatter that is the owner's
  or external (e.g. the "Reference Architecture…" document) is reported, not edited.
- Commit with explicit paths, notes only (`git commit -m "Notes <date>: …" -- <paths>`); no push, no attribution lines.
- Closing reply: which documents changed status and why (with the evidence level), which gaps went to pending, what was
  left for the owner. Say what was not verified.

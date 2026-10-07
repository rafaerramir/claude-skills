---
name: new-session
description: 'Trigger words: "New Session" (any case, any session, any folder). Start a USIPDIP session the owner''s way: open the main checkout, apply the session rules, read the Obsidian vault''s four knowledge folders (wiki, outputs, raw indexes, docs/notes), the graphify report and the impeccable skill, verify the handoff against git and the server, report in a few lines what was read and what comes next, then continue as in "USIPDIP Continue". Use whenever the owner types "New Session".'
---

# New Session

Works from any session or folder. This skill runs the start routine inside the current conversation; it cannot open a
new conversation. For a fresh context the owner starts a new session in the app (new chat / Ctrl+N) and types
"New Session" there. Project: `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`
(the repository root is also the Obsidian vault). If this session cannot reach it, say so in one line and stop.

1. **Rules first**: read `CLAUDE.md`, `docs/notes/working-agreements.md`, and on a new Claude account
   `docs/notes/account-transfer.md`. Then load the `usipdip-continue` skill and follow its rules for the whole session.
2. **Vault — the four knowledge folders** (indexes first; open a note only when relevant):
   - `wiki/index.md`, `wiki/current-context.md`
   - `outputs/index.md`, `outputs/handoffs/latest.md`, `outputs/planning/integration-status.md`
   - `raw/index.md`, `raw/logs/index.md`, `raw/imports/index.md` (indexes only — raw files may be private)
   - `docs/notes/index.md`, `docs/notes/pending.md`, the newest `docs/notes/session-log-*.md`
3. **graphify**: read `graphify-out/GRAPH_REPORT.md` and `wiki/graphify-setup.md`; query the graph before searching code
   (`.\infra\scripts\graphify.ps1 query "..." --budget 1000`); `update .` after code edits.
4. **impeccable**: read `.claude/skills/impeccable/SKILL.md`; if `PRODUCT.md` / `DESIGN.md` are missing, set up its design
   context first (ask the owner its questions). Use it for every page or component built or changed.
5. **Verify** the handoff against git (`git log --oneline -8`, `git status --short`) and the server
   (`.\infra\scripts\usipdip.ps1 status`), read-only. Time from PowerShell or the server, never Git Bash `date`.
6. **Bring the notes up to date before reporting** — not only at the end. When the server or git differ from the notes,
   rewrite in the same pass: `outputs/handoffs/latest.md` (State, Running, Next), the top `[!todo]` of
   `docs/notes/pending.md` (new dated block; keep the previous one collapsed as history), the "Now" paragraph of
   `outputs/planning/integration-status.md`, a dated box at the top of `wiki/current-context.md`, the dated
   `docs/notes/session-log-<date>.md`, and `raw/logs/index.md` for new logs. Commit explicit paths and run obsidian-sync
   in copy mode. Never report a state the notes do not show.
7. **Report** to the owner in a few lines: what was read, the verified state (what differs from the handoff), what is
   waiting on the owner, and the next step. Then continue with the usipdip-continue order.

At the end of the session: update all four folders, commit explicit paths, and run obsidian-sync in copy mode (command
in the usipdip-continue skill).

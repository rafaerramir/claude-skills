---
name: new-session
description: 'Trigger words: "New Session" (any case, any session, any folder). Start a USIPDIP session in a fresh context the owner''s way: the usipdip-continue routine (tiered reading from the SessionStart hook block, verification against git and the server) plus a short orientation in the Obsidian vault indexes and the code graph, then a report and the next steps. Use whenever the owner types "New Session".'
---

# New Session

Runs inside the current conversation; it cannot open a new one. For a fresh context the owner starts a new session in
the app (Ctrl+N) and types "New Session" there.

1. Load `usipdip-continue` and follow its §1 (tiers) and §2 (verify). The hook block is tier 0: do not re-read it.
2. **Orientation, once per session (about 3k tokens):** the indexes `wiki/index.md`, `outputs/index.md`,
   `docs/notes/index.md` (open a note only when the task touches it; `raw/` indexes only when source material is
   needed, since it may be private) and `.\infra\scripts\graphify.ps1 god-nodes --top 10`. Load the `impeccable` skill
   now only if UI work is planned; otherwise its trigger in `usipdip-continue` §1 applies.
3. **Notes drift:** if git or the server differ from the handoff, correct its State and Next lines in place before
   reporting (check `git status --short outputs/handoffs/latest.md` first: another session may be editing it). Do not
   add a new dated block.
4. Report with the `usipdip-continue` §4 template (what was read is one line), then continue with its §3.

---
name: usipdip-cloud
description: 'Trigger words: "New Session", "USIPDIP Continue", "End Session" or "Cerrar sesión" (any case) in a cloud session (claude.ai/code or the Claude app''s cloud sessions) where the USIPDIP repo is cloned in the container (e.g. /home/user/USIPDIP) and nothing links it to the owner''s PC (no mcp__remote-devices__* tools). The same routine as usipdip-continue (New Session) + end-session, adapted to a container: no PowerShell, no SSH key, no Docker, no graphify, Git on the assigned claude/* branch only. Use it there instead of usipdip-new-session / usipdip-end-session, which need the PC bridge.'
---

# USIPDIP — cloud session

The routine of `usipdip-continue` ("New Session": start, work) and `end-session` (close), for a container that holds a
fresh clone of `rafaerramir/USIPDIP` and cannot reach the owner's PC or the Oracle server. The state is never in this
skill: it is in the notes, git and the server. Reply to the owner in Spanish.

**Which skill applies:** `mcp__remote-devices__*` tools present → `usipdip-new-session` (PC bridge). Running on the PC
→ `usipdip-continue`. Repo cloned in the container and no bridge → this one. Canonical copy: `claude-skills/skills/usipdip-cloud`;
the copy in the USIPDIP repo (`.claude/skills/usipdip-cloud/`) exists so cloud sessions load it, refresh it from there.

## 1 · Start: read by tiers (about 8k tokens before acting)
- **Tier 0:** no SessionStart hook here. From the repo root run once `python3 infra/scripts/session_context.py start`
  (needs Python ≥ 3.11; 3.13 in the container on 13 Oct 2026) and read its output; do not re-read what it shows.
  `CLAUDE.md` is auto-loaded. New Claude account → `docs/notes/account-transfer.md` first.
- **Tier 1:** the handoff's `## State` and `## Owner decisions open` (find the headings with `rg -n '^## '
  outputs/handoffs/latest.md`, then read that range). Server: ask the owner to paste `.\infra\scripts\usipdip.ps1 status`
  (and the `logs` of the job in Running if Next needs it); until then every server fact is "del handoff, sin comprobar".
- **Vault orientation, once (about 3–4k tokens):** the indexes `wiki/index.md`, `outputs/index.md`,
  `docs/notes/index.md`, `raw/index.md`, and the last rows of `raw/logs/index.md` (`tail -n 12`) for the newest evidence.
  Compare the `updated:` of `wiki/current-context.md` with the handoff date: older → note the drift for the close.
  Open a note only when the task touches it; never open files under `raw/imports/` unless the task needs that source
  (they may be private).
- **Tier 2, only what the task touches:** the `pending.md` item, the `outputs/planning/integration-status.md` row, the
  audit plan phase, the newest session log (search it, never read it whole), `docs/notes/working-agreements.md` before
  any write.
- **Code questions:** the code graph is not in the clone (`graphify-out/` is local to the PC): use `rg`, narrow globs and
  line ranges. Page or component change → load the `impeccable` skill if this session has it; if not, say so.

## 2 · Verify (read-only)
- **Time:** `date -u` (the container clock is real UTC).
- **Git:** `git fetch origin main`, then compare `origin/main` and the open PRs (GitHub MCP tools) with the handoff's
  State and Next; treat merged items as done. `git status --short` before writing.
- **Server:** only from the owner's paste. Say plainly what differs from the notes and what was not re-checked.
- Notes and git disagree → correct the handoff's State and Next lines in place on the session branch (no new dated block).

## 3 · Plan, then act
**Feature lifecycle (13 Oct 2026, owner):** follow `usipdip-plan` (plan card, sizes S/M/L, PRD note for a module) and
`usipdip-ship` (tests, `/code-review`, PR description) when this session has them; if not, read their `SKILL.md` in
`.claude/skills/`. The CodeRabbit CLI is PC-only: the PR says "CodeRabbit: pendiente en el PC". `usipdip-source`, `usipdip-page`
(no browser pane: no visual check, say so) and `usipdip-migration` (code and review; tests need CI) apply here;
`usipdip-incident` reads only what the owner pastes; `usipdip-deploy` and `usipdip-load` only to prepare the owner's commands and read what
they paste.
Plan card before any non-trivial change (≤ 8 lines): `Objective · Files · Data effects · Tests · Rollback · Unknowns
and evidence · Stop if … · Owner's yes for …`, read with `docs/notes/working-method.md` (§3 data pillars for schema or
pipeline work; the §5 checklist closes every card) and `docs/notes/toolchain.md` §1 (which tools exist; the PC-only
ones are not in this container). Reversible work (code with tests, notes, reviews, dry-run reading): do it.

**What the container can do:** code and tests on the branch, notes, CI fixes, PRs when the owner asks, watching a PR.
**What it cannot:** server, `usipdip.ps1`, SSH, Docker, PowerShell, graphify, Obsidian sync, deploys, loads. Give the
owner the exact command (with the `:45 → :30` UTC deploy window and the owner's yes), and record the output they paste.

**Git in the container:**
- Work and push only on the session's assigned `claude/*` branch (`git push -u origin <branch>`). Never push `main`,
  never merge a PR without the owner's yes for that PR. The PC's `master` gets the work when the owner pulls `main`.
- Commit explicit paths only (`git commit -- <paths>`); never `.gitignore` or the owner's untracked folders. No
  attribution lines in commits (owner's rule). The clone is LF; keep it LF.
- **Tests:** `pip install -r backend/requirements-dev.txt` (what CI installs: the app plus pinned pytest and ruff), then
  run the narrowest tests from the repo root. Tests that need PostgreSQL, Redis or OpenSearch error here: environment,
  not the change; CI runs them. Never point tests at shared or production services.

## 4 · Reply to the owner
Template: **Estado verificado** · **Diferencias con las notas** · **Espera de ti** (decisions, commands to paste) ·
**Siguiente paso**. Keep claims distinct: code exists · tests pass · merged · deployed · job completed · data verified.
Mark server facts that came from the handoff, not a paste.

## 5 · Close ("End Session" / "Cerrar sesión")
The cloud version of `end-session` (canonical there; keep the two in step). Nothing here deploys, applies, starts or
stops anything: a running job is recorded, not waited on.

**Verify (read-only):** `date -u`; `git fetch origin main`; `git log --oneline origin/main..HEAD`; `git status --short`;
open PRs. Server facts only from the owner's paste, marked as such. Every claim keeps its level.

**Notes, in this order** (small edits in place; `git status --short <note>` first; never re-grow history on top):
1. **Session log** `docs/notes/session-log-<UTC date>.md` (new file: YAML from `CLAUDE.md` + a line in
   `docs/notes/index.md`): what ran, numbers, tests and results, what was not run and why. Say it was a cloud session.
2. **`docs/notes/pending.md`** top block: delete finished lines (they live in the session log); edit open ones in place.
3. **Plans:** the `outputs/planning/integration-status.md` "Now" line; finished steps in the audit plan.
4. **Vault check, every session: `wiki/`, `outputs/`, `raw/`.** From `git diff --name-only <start commit>..HEAD`, edit
   only what this session made untrue:
   - `wiki/`: the `wiki/current-context.md` state box if `main`, the server commit or a long load changed (old box word
     for word to the top of `wiki/current-context-history.md`, new box in Spanish ≤ 8 lines);
     `wiki/project-architecture.md` for a merged table, router, service, CI job or image (code-observed / deployed);
     `wiki/application-scope.md` for scope the owner changed.
   - `outputs/`: a line in the folder index for each deliverable added, moved or superseded; YAML `status:`/`updated:` of
     a plan whose state changed (and a link to its replacement).
   - `raw/`: a row in `raw/logs/index.md` or `raw/imports/index.md` for each new file (pasted server output saved
     under `raw/logs/` counts); the "latest" line of `raw/index.md`. Never edit raw content.
   - The `updated:` and description of each touched note in its index; code changed → mark the graph stale in
     `wiki/index.md` and put `.\infra\scripts\graphify.ps1 update .` in Next for the PC.
   - **Documents** (15 Nov 2026, in step with `end-session` 4c): `usipdip-docs` light mode §1: new or moved notes → the
     documents map; a changed state → `status:` with its evidence; open work missing from `pending.md` → one line.
   - One line in the session log for the result ("vault: wiki sin cambios · outputs: +1 plan · raw: sin cambios").
   - **Method and toolchain** (13 Oct 2026, in step with `end-session` 4b): an owner decision or a closed pillar gap →
     `docs/notes/working-method.md`; a tool added, removed, upgraded or first used → `docs/notes/toolchain.md`.
5. **Handoff** `outputs/handoffs/latest.md` (`/handoff` if this session has it; else by hand, replace, never append,
   ≤ ~150 lines): `## State` (this branch, its head, pushed or not, its PR; `main`; server facts with their source; the PC
   `master` needs a pull after the merge), `## Done`, `## Running on the server`, `## Next` (each with the exact command
   and whose yes), `## Owner decisions open`, `## Traps`.
6. Every knowledge folder keeps its `index.md` and every new note its YAML (what `/vault-index` checks).

**Commit and push** the notes on the session branch (explicit paths), then `git log -1` and `git status --short`.
Obsidian sync runs on the PC after the pull, not here.

**Reply:** **Sesión cerrada** · **Estado para la próxima sesión** · **Espera de ti** (merge the PR, pull on the PC,
commands to run) · **Para continuar:** "Abre una sesión nueva y escribe **New Session**".

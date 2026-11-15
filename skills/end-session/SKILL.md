---
name: end-session
description: 'Trigger words: "End Session" or "Cerrar sesión" (any case, any session, any folder). Close a USIPDIP session so the next one can start cold with "New Session": verify the live state (git, server, running jobs), bring the notes up to date (session log, pending, integration status, wiki, handoff), refresh the code graph if code changed, commit the notes with explicit paths, and tell the owner how to open the new session. Use whenever the owner asks to end, close or wrap up the session, or to prepare the notes for a new one.'
---

# End Session

The counterpart of `usipdip-continue` ("New Session"). It runs inside the current conversation and cannot open a new one: the owner opens
the new session in the app (Ctrl+N) and types "New Session". The order is `wiki/vault-sync.md` "End, in this order";
this skill adds the checks that make the handoff true. Project: the main checkout
`C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform` (PowerShell, absolute paths).

Nothing here deploys, applies, starts or stops anything: if a job is still running, record it, do not wait on it.

## 0 · Task window: report to the orchestrator instead (20 Oct 2026, owner)
If this window was opened with `New Session tarea <slug>`, skip §2–§3's notes: verify (§1, only what the task touched),
then write `outputs/handoffs/inbox/<UTC date>-<slug>.md` (≤ 30 lines): `Tarea` · `Hecho` (each claim at its level:
code · tests · merged · deployed · job done · data verified, with commit/PR/log paths) · `No hecho y por qué` ·
`Abierto` (exact next action, whose yes) · `Datos nuevos` (numbers with their UTC time) · `Trampas encontradas`.
Commit only that file (`git -c core.autocrlf=input -c core.safecrlf=false commit -- <path>`). Do not touch
`pending.md`, the handoff, the session log, PRDs or the wiki: the orchestrator does that once at its sync. Reply:
what was done at its level, then "Vuelve a la ventana del orquestador y escribe **sincroniza**." The orchestrator
window itself closes with the full routine below.

## 1 · Verify what the notes will claim (read-only)
- Time from PowerShell `(Get-Date).ToUniversalTime()`, never Git Bash.
- Git: `git branch --show-current`, `git rev-parse --short master`, `git status --short`, `git log --oneline -10`,
  `git worktree list`; unmerged branches made this session (`git branch --no-merged master`).
- Server: `.\infra\scripts\usipdip.ps1 status`; the deployed commit (`ssh -i ~/.ssh/oracle_usipdip ubuntu@150.136.175.163
  "cd ~/usipdip && git rev-parse --short HEAD"`), alembic head (`usipdip.ps1 sql "select version_num from alembic_version;"`).
- Every claim keeps its level: code exists · tests pass · merged · deployed · job completed · data verified.

## 2 · Notes, in this order (small edits in place; never re-grow history on top)
Before each note: `git status --short <note>`; if another session has it dirty, touch only your own lines.
1. **Session log** `docs/notes/session-log-<UTC date>.md` (create it with the YAML of `CLAUDE.md` and add it to
   `docs/notes/index.md` if new): one section per piece of work — what ran, numbers, logs (`raw/logs/...`), tests and
   results, what was not run and why.
2. **`docs/notes/pending.md`** top block: tick what finished → it lives in the session log → delete its line; edit open
   items in place, one line each, with the exact next action and whose yes it needs.
3. **Plans:** the `outputs/planning/integration-status.md` "Now" line; mark finished steps in the audit plan; each PRD
   note (`outputs/planning/*-prd-*.md`) touched this session → its `status:` (draft → active on the owner's yes →
   superseded/archived), its task table (PR links) and its line in `outputs/planning/index.md`.
4. **Vault check, every session: `wiki/`, `outputs/`, `raw/`** (added 13 Oct 2026: `wiki/` had drifted 7 → 13 Oct
   because no step touched it). From `git diff --name-only <start commit>..HEAD` and the `updated:` line of each note in
   `wiki/index.md`, refresh only what this session made untrue:
   - `wiki/current-context.md` state box: always, if the server commit, `master`, or a long load changed. Move the old
     box **word for word** to the top of `wiki/current-context-history.md` (with its origin commit), then write the new
     one (Spanish, ≤ 8 lines, links to the handoff and pending).
   - `wiki/project-architecture.md`: a new table, router, service, CI job, image or infra piece merged → one line each,
     checked against the code (path), marked code-observed / deployed.
   - `wiki/application-scope.md`: the owner approved, dropped or reordered scope (A-items, Q-steps, L-items, phases).
   - `wiki/index.md`: the description and `updated:` of each note touched; mark the code graph stale if code merged and
     `graphify.ps1 update .` was not run.
   - `outputs/`: a line in the folder index for each deliverable added, moved or superseded; YAML `status:`/`updated:` of
     a plan whose state changed (and a link to its replacement).
   - `raw/`: a row in `raw/logs/index.md` or `raw/imports/index.md` for each new file; the "latest" line of
     `raw/index.md`. Never edit raw content.
   Nothing changed → leave it. One line in the session log for the result ("vault: wiki sin cambios · outputs: +1 plan ·
   raw: sin cambios"). Never copy the session log into the wiki: link it. Cloud session without the PC: `usipdip-cloud` §5
   (keep the two in step).
4b. **Method and toolchain check, every session** (added 13 Oct 2026): `docs/notes/working-method.md` — an owner
   decision of §6 taken, or a pillar gap closed → update the row, the counts of §3.2 with their date, and `status:`;
   `docs/notes/toolchain.md` — a skill, plugin, hook, CI job or integration added, removed, upgraded or first used →
   its row and status (its §3 says who updates what). Nothing changed → one line in the session log ("método/toolchain:
   sin cambios"). Keep `usipdip-cloud` §5 in step.
4c. **Documents check, every session** (added 15 Nov 2026): run `usipdip-docs` light mode (§1; the skill carries the rules,
   this step only calls it). A new or moved note → its row in `docs/notes/project-documents-map.md`; a note whose subject
   changed state → its `status:` with the evidence level; open work found in a document and absent from `pending.md` →
   one line there; **and regenerate the context pack** (`generate_context.py --server <server commit>`, step 4 of that skill:
   code inventory + documents manifest for newcomers and AI auditors, in `outputs/context-packs/`; commit them with the
   notes). Nothing changed → one line in the session log ("documentos: sin cambios; context pack: sin cambios"). Keep
   `usipdip-cloud` §5 in step.
5. **New raw logs** this session: a row each in `raw/logs/index.md` (file, what, captured UTC, SHA-256 first/last 8, note).
6. **Handoff:** run the project `/handoff` command (replace `outputs/handoffs/latest.md`, never append). It must carry:
   `## State` (server commit per service, alembic, master, unmerged branches, the owner's untracked files),
   `## Done` (this session only), `## Running on the server`, `## Next` (**3 items, one line each**, whose yes; the rest
   of the queue lives in `pending.md`), `## Owner decisions open`, `## Traps` (**only the coming work's**; general ones
   live in `docs/notes/operating-traps.md`). The hook injects State, Next, decisions, Traps and Running every start.
7. **`/vault-index`** only if a knowledge note was added, moved or renamed.

## 3 · Code graph, commit, memory
- Code changed on `master` this session: `.\infra\scripts\graphify.ps1 update .`; if the `wiki/graph/` snapshot is kept
  for the day, replace it and its commit line in `wiki/graph/index.md`.
- Notes are CRLF, UTF-8 without BOM: normalise the files you edited, then `git diff --stat` must show only your lines.
- Commit on `master` with explicit paths only (`git commit -m "Notes <date>: …" -- <paths>`); never `.gitignore` or the
  owner's untracked folders; no push unless the owner asks.
- Memory: only durable cross-session facts (update the existing file; one line in `MEMORY.md`).

## 4 · Reply to the owner (Spanish)
- **Sesión cerrada:** what was completed, at its true level (code / tests / merged / deployed / job done / data verified).
- **Estado para la próxima sesión:** server commit, running jobs, the first item of Next.
- **Espera de ti:** each decision or command that needs the owner's yes.
- **Para continuar:** "Abre una sesión nueva (Ctrl+N) y escribe **New Session**" (abre el siguiente orquestador; las tareas
  van con **New Session tarea <slug>** desde su brief). Obsidian sync runs by itself when this
  session ends (SessionEnd hook); run it by hand only if `~/.claude/usipdip-obsidian-sync.log` shows a failure.

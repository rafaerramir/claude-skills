---
name: usipdip-orchestrate
description: 'Trigger words: "Orquestador", "sincroniza", "siguiente tarea", "despacha" (any case), or "New Session" with no task named. The USIPDIP orchestrator: one long-lived window that reads the plan once, writes a self-contained brief per task (with the recommended model and effort), dispatches it to a task window or a subagent, reads the task reports from the inbox and is the only place that updates pending, handoff and session log. Task windows never re-read the plan.'
---

# USIPDIP Orchestrator (owner's design, 20 Oct 2026)

Two kinds of window. **Orchestrator** (this skill): one window, long-lived, holds the plan. **Task window**: short,
opened with `New Session tarea <slug>`, reads only its brief (`usipdip-continue` §0 routes it). The point is tokens:
the plan, the handoff and `pending.md` are read once per orchestrator, never once per task. Reply in Spanish.

Paths (project root `C:\Users\Shysa\OneDrive\Escritorio\CapitalWave 1.0\disclosure-platform`):
- Briefs: `outputs/handoffs/tasks/<slug>.md` (template `outputs/handoffs/tasks/_template.md`).
- Reports: `outputs/handoffs/inbox/<YYYY-MM-DD>-<slug>.md`, written by the task window's End Session.
- Read reports move to `outputs/handoffs/inbox/done/` (git mv), so the inbox shows only what is unread.

## 1 · Start (once per orchestrator)
Tier 0 (hook block or `session_context.py start`), then `pending.md` top block, the active PRDs' task tables and the
inbox. That is the whole read. Build the queue: every open item → `slug · size S/M/L · kind · whose yes · model`.

## 2 · Model and effort (recommend; the owner switches the selector)
| Kind of work | Model | Effort |
|---|---|---|
| Status checks, reading a report or a review, a reminder, notes sync, a count | Haiku | low |
| Building a task already planned (brief exists), `usipdip-ship`, a deploy or load by runbook | Sonnet | medium |
| A plan or PRD, an incident, a migration, a new source or pipeline, architecture; **the orchestrator itself** | Opus | high |
A task that turns out harder than its brief (unknown failing, design question) → the task window stops, reports it, and
the orchestrator re-plans it at a higher tier. Never upgrade silently.

## 3 · Write a brief (one task = one brief = one branch = one PR)
Everything the task window needs and nothing it does not: objective, done-when, exact files and line ranges, the
commands to run (no placeholders), tests, the branch name, the owner's yes it needs (one yes = one action), stop
conditions, traps for this task only, the recommended model and effort, and the facts it may trust without re-reading
(numbers with their date). If the task needs a long note, name the section, not the file. Commit the brief to `master`
(notes-only commit). Then tell the owner: `Abre una ventana nueva con <modelo> · esfuerzo <x> y escribe: New Session tarea <slug>`.

## 4 · Dispatch inside this window (subagent) — only when all are true
Read-only or notes-only · no owner's yes needed · result fits in ~20 lines. Examples: the LDA report check, reading a
CodeRabbit review, a count. Use the Agent tool with the brief as the prompt (model per §2) and keep only its summary.
Measured 20 Oct 2026: a subagent reaches the PC bridge (`device_bash` via ToolSearch), and even a one-command
check costs ~68k tokens (its cold start), about the same as a fresh window: dispatch to save the orchestrator's
context, not to save tokens. Batch several small read-only checks into one subagent.
Anything that builds, deploys, loads or needs the owner's answer → a task window.

## 5 · Sync ("sincroniza")
For each new report in the inbox: check its claims against git (`git log`, branch, PR) at the level it states (code ·
tests · merged · deployed · job done · data verified); then, once for all reports: `pending.md` lines, PRD task tables,
the session log section, the handoff's State/Next; `usipdip-docs` light mode for the reports' notes (documents map,
`status:` with its evidence, open items missing from `pending.md`); move the reports to `inbox/done/`; one notes commit. Then propose
the next task (§3) or dispatch it (§4).

## 6 · Rotate
Near ~100k context, or at the owner's "End Session" in this window: run `end-session` in full (it is the orchestrator's
close), with the queue in the handoff's Next. The next orchestrator starts from tier 0 + inbox, not from a re-read of
everything.

## Rules that always apply
The `usipdip-continue` rules (dry run first, the owner's yes, deploy window, explicit `git commit -- <paths>`, no
attribution, never `.env` values). Two task windows never share a branch or a server action.

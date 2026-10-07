---
name: council-cascade
description: Two-stage decision cascade. Stage 1 runs Karpathy's llm-council locally (GPT via the ChatGPT plan's Codex CLI and Claude via the claude CLI answer blind, peer-rank each other, a chairman synthesizes and lists disagreements). Stage 2 hands that synthesis to ecc:council (Architect, Skeptic, Pragmatist, Critic) with the project's own context, then a final verdict. Use when the owner asks for "council cascade", "cascada de consejo", or a multi-model second opinion on a costly or hard-to-reverse decision. Not for code review, implementation work, routine choices or plain factual questions.
---

# Council cascade

llm-council gives breadth across providers; ecc:council gives depth with the project's context. Run them in that
order. The owner decides; nothing here is a decision authority.

Install: `C:\Users\Shysa\tools\llm-council` (local fork: `backend/openrouter.py` calls `codex exec` and `claude -p`
instead of OpenRouter; members and chairman in `backend/config.py` or `.env`; patch and setup in the claude-skills
repo, `tools/llm-council`).

**Cost (measured 7 Oct 2026):** stage 1 ≈ 5–9 subscription calls, ~2 min; stage 2 = three subagents of ~65–85k
tokens each. Use it only when a wrong choice costs more than that; for ordinary trade-offs run `ecc:council` alone.

## 1. Frame and scrub the question (stop for consent)

One self-contained question: what is being decided, the options, constraints, measured facts, and what counts as
success. Stage 1 has no project access, so state the facts it needs in a few short paragraphs.

Scrub: no secrets, tokens, `.env` values, credentials, IPs, personal data, raw filings, `raw/` content, production
dumps or export-restricted source content. Summarize instead.

Show the owner the exact text (path of the file) and wait for an explicit yes. Write it as UTF-8 to the session
scratchpad, e.g. `<scratchpad>/council/question.md`.

## 2. Stage 1: llm-council

PowerShell, timeout 600000 ms:

```
cd C:\Users\Shysa\tools\llm-council
.\.venv\Scripts\python.exe council_cli.py --file <scratchpad>\council\question.md --out <scratchpad>\council\stage1.json
```

If the claude CLI cannot answer (last run failed with "subscription access disabled", or `claude -p` fails), avoid
wasted calls for this run: set `$env:COUNCIL_MODELS='codex@medium,codex@high'` and `$env:COUNCIL_CHAIRMAN='codex@high'`
first, and say that stage 1 then has no cross-provider diversity.

Read only the printed summary: members answered, failed members, aggregate ranking, the chairman's answer and its
`## Disagreements` section. Open `stage1.json` only to quote a specific member. If every member failed, stop and
report; never invent a stage 1.

## 3. Stage 2: ecc:council with project context

Follow `ecc:council` with these cascade rules:
- **Architect (you):** write your position (three reasons, main risk) from project evidence before reading stage 1
  closely, and show it to the owner.
- **Skeptic:** the question and compact project context only, no stage 1 (stays unanchored).
- **Pragmatist:** the question, project context and the stage-1 synthesis.
- **Critic:** the stage-1 synthesis plus its strongest disagreement; it may read up to 4 project files by line range to
  attack it, citing file:line.
- Launch the three in parallel, background off; compact context, never the transcript; each answer under 300 words.
- Before acting on any claim a voice makes about the project, verify it yourself (git, the file, the server).

## 4. Verdict

```markdown
## Council cascade: [decision]

### Stage 1: llm-council ([answered]/[members], chairman [model])
- Ranking · Synthesis (2–4 lines) · Strongest disagreement

### Stage 2: ecc:council
**Architect** … **Skeptic** … **Pragmatist** … **Critic** …

### Verdict
- Consensus · Where stage 2 overturned stage 1 (project facts the outside models lacked) · Strongest dissent ·
  Premise check · Recommendation (the owner decides)
```

Mark project facts (with source) apart from model opinion. Persist only what changes durable project truth, following
that project's rules.

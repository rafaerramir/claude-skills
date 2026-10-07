---
name: council-cascade
description: Two-stage decision cascade. Stage 1 runs Karpathy's llm-council locally (GPT via the ChatGPT plan's Codex CLI and Claude via the claude CLI answer blind, peer-rank each other, a chairman synthesizes). Stage 2 hands that synthesis to ecc:council (Architect, Skeptic, Pragmatist, Critic) with the project's own context, then a final verdict. Use when the owner asks for "council cascade", "cascada de consejo", or a multi-model second opinion on an ambiguous, consequential decision. Not for code review, implementation work, or plain factual questions.
---

# Council cascade

llm-council gives breadth across providers; ecc:council gives depth with the project's context.
Run them in that order. The owner decides; nothing here is a decision authority.

Install: `C:\Users\Shysa\tools\llm-council` (local fork: `backend/openrouter.py` calls `codex exec` and
`claude -p` instead of OpenRouter; members and chairman set in `backend/config.py` or `.env`).

## When to use

- A decision with several credible paths, where cross-provider disagreement is worth ~9 subscription calls.
- Not for: code review (`code-reviewer`), plans (`planner`), architecture design (`architect`),
  verification (`santa-method`), factual questions, or obvious tasks.

## 1. Frame and scrub the question (stop for consent)

Write one self-contained question: what is being decided, the options, constraints, and what counts
as success. Stage 1 sends it to OpenAI and Anthropic with no project access, so include the facts
the models need, in a few short paragraphs.

Scrub before sending: no secrets, tokens, `.env` values, credentials, personal data, raw filings,
`raw/` content, production dumps, or source content restricted from export. Summarize instead.

Show the owner the exact question text and ask for an explicit yes before sending it. Then write it
as UTF-8 to the session scratchpad, e.g. `<scratchpad>/council/question.md`.

## 2. Stage 1: llm-council

Run (PowerShell; it can take 1–10 minutes; set a 600000 ms timeout):

```
cd C:\Users\Shysa\tools\llm-council
.\.venv\Scripts\python.exe council_cli.py --file <scratchpad>\council\question.md --out <scratchpad>\council\stage1.json
```

Read the printed summary, then from `stage1.json` extract:
- `stage3.response` (chairman synthesis) and `stage3.model` (who chaired; fallback if the chairman failed);
- `metadata.aggregate_rankings`;
- the strongest disagreement among `stage1` answers and the sharpest criticism in `stage2` reviews;
- `failed_members`: report them. If every member failed, stop and report; do not invent a stage 1.

If only one provider answered (e.g. the claude CLI is not signed in to an account with subscription
access), say so: stage 1 then has no cross-provider diversity.

## 3. Stage 2: ecc:council with project context

Invoke the `ecc:council` skill and follow it, with these cascade rules:

- Architect (you): form your own position from the question and project evidence (notes, graphify
  query, code) before reading the stage 1 synthesis in detail.
- Skeptic: gets the question and project context only, not stage 1, to stay unanchored.
- Pragmatist: gets the question, project context, and the stage 1 synthesis.
- Critic: gets the stage 1 synthesis plus the strongest stage 1 disagreement, and attacks it against
  the project context.
- Give subagents compact context only, never the conversation transcript.

## 4. Verdict

```markdown
## Council cascade: [decision]

### Stage 1: llm-council ([members answered]/[members], chairman [model])
- Ranking: [aggregate ranking]
- Synthesis: [2–4 lines]
- Strongest cross-model disagreement: [1–2 lines]

### Stage 2: ecc:council
**Architect:** ... **Skeptic:** ... **Pragmatist:** ... **Critic:** ...

### Verdict
- Consensus: [where both stages agree]
- Where stage 2 overturned stage 1: [project facts the outside models lacked, or "none"]
- Strongest dissent: ...
- Premise check: ...
- Recommendation: ... (the owner decides)
```

Mark which claims are project facts (with source) and which are model opinion.
Persist only if the decision changes durable project truth, following that project's rules.

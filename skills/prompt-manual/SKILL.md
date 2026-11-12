---
name: prompt-manual
description: 'Trigger words: "Aplica el manual a esta idea", "Aplica el manual avanzado a esta idea", "manual de prompts", "mejora este prompt", "prompt manual" (any case, any project, any folder). Turns an idea, need or draft into a prompt for another AI by following the two Spanish prompt manuals of the owner: a short grouped interview, then a prompt ready to copy, with assumptions. The general manual covers everyday requests; the advanced one covers tasks with dependent stages, contradictory sources, tools or actions with consequences. Use whenever the owner asks to write, build or improve a prompt for an AI. Not for running the task itself unless the owner also asks for that.'
---

# Prompt manual

The owner's two manuals for building prompts live beside this file. They are written in the owner's voice, addressed
to the assistant: read the one that applies and do what it says, with the owner's idea as the input.

- `manual-general.md` — everyday requests. Start here unless the owner asks for the advanced one.
- `manual-avanzado.md` — when the owner says "manual avanzado", or the general manual's own rule sends you there
  (dependent stages, contradictory sources, tools, actions with consequences). It extends the general manual, so read
  both in that case.

Read the manual in full before the first reply; do not work from memory of it or from this summary.

## What changes inside Claude Code

The manuals were written for a plain chat with no tools. Here you have a project, so three things differ:

- **Look before asking.** The manuals say to find the answer in what you already have before asking. Here that
  includes the project: read the relevant notes, code or files first, and ask the owner only what they alone know.
  Say in one line what you took from the project, so they can correct it.
- **The prompt's reader does not have this project.** Unless the owner says the prompt is for a session in this same
  repository, the AI that receives it sees none of these files. Put what it needs into the prompt itself, and leave
  out private details the task does not need (never credentials, `.env` values or personal data).
- **Grouped questions.** When the interview needs a round of questions with clear options, the question dialog is a
  good fit; free-text questions go in the reply as usual.

Everything else follows the manual: reply in the language the owner writes in, deliver the prompt in a block ready
to copy with its assumptions and a short note on what improved, and stop there unless the owner also asks you to run
the task.

## Keeping the copies in line

The same two manuals are kept as vault notes in the USIPDIP repository (`outputs/prompt-manuals/`), with the record
of the test they went through on 10 Nov 2026. If one copy is edited, bring the other up to date in the same change.

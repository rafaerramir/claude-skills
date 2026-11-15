# claude-skills

The owner's own Claude Code skills, commands and tool patches: the single source of truth, so nothing is
lost and any PC can use them. Private repo: it names local paths and the USIPDIP server.

## Use on a PC

```powershell
git clone <this repo> C:\Users\<you>\claude-skills
cd C:\Users\<you>\claude-skills
.\install.ps1                      # junction each skill into ~\.claude\skills
.\install.ps1 -Project "<USIPDIP checkout>" -LlmCouncil   # plus USIPDIP commands and llm-council
```

Then reinstall the third-party pieces listed in [third-party.md](third-party.md).

## Contents

| Path | What |
|---|---|
| `skills/council-cascade` | llm-council (GPT + Claude, peer-ranked) then ecc:council with project context |
| `skills/usipdip-continue` | USIPDIP session routine (triggers: "New Session", "USIPDIP Continue"; `new-session` merged in 11 Oct 2026) |
| `skills/usipdip-plan` | USIPDIP feature planning (triggers: "Plan", "Planifica"): plan card + checklist A–D, PRD template with Mermaid; copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-ship` | USIPDIP branch → reviewed PR (triggers: "Ship", "prepara el PR"): tests, `/code-review` + CodeRabbit CLI, PR description; copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-source` | USIPDIP data-source onboarding (triggers: "nueva fuente"): legal gate, registry, pipeline on the six pillars; copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-deploy` | USIPDIP deploy preparation and verification (triggers: "deploy", "despliega"); the owner runs it; copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-page` | USIPDIP page/component work (triggers: "página", "UI"): impeccable, structure map first, checks; copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-migration` | USIPDIP Alembic migrations on the data pillars (triggers: "migración", "alembic"); copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-incident` | USIPDIP failure diagnosis and routed fix (triggers: "error", "falla", "caído"); copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-load` | USIPDIP one-off load lifecycle (triggers: "carga", "backfill"): dry run → yes → apply → coverage; copy in USIPDIP `.claude/skills/` |
| `skills/usipdip-docs` | USIPDIP notes writer (triggers: "actualiza los documentos", "mapa de documentos", "audita documentos"; called by `end-session` 4c, "sincroniza" and `usipdip-continue`): documents map, `status:` ladder with its evidence, open items missing from pending; `doc_status.py` is the read-only audit report, `generate_context.py` regenerates the context pack (code inventory + documents manifest + one-file bundle, on every use of the skills) for newcomers and AI auditors; copy in USIPDIP `.claude/skills/` (15 Nov 2026) |
| `skills/usipdip-cloud` | The same routine for a cloud session (repo cloned in the container, no PC link); copy in USIPDIP `.claude/skills/` |
| `skills/prompt-manual` | Prompt-building interview from the owner's two Spanish manuals (triggers: "Aplica el manual a esta idea", "manual de prompts"); any project; vault copy in USIPDIP `outputs/prompt-manuals/` |
| `projects/usipdip/commands` | `/handoff`, `/resume`, `/vault-index` for the USIPDIP project |
| `tools/llm-council` | Patch + setup for the local llm-council fork (codex/claude CLIs instead of OpenRouter) |
| `third-party.md` | graphify, impeccable, ECC, cloud skills: source, version, reinstall |

## Rules

- Every skill, command or agent the owner creates goes here first; the live copy is a junction to it.
- Exception (15 Oct 2026): USIPDIP-only skills (`usipdip-*` except `usipdip-continue`) get no junction — their live
  copy is the project's `.claude\skills` (tracked in git for cloud sessions). After editing one here, run
  `.\install.ps1 -Project "<USIPDIP checkout>"` to refresh the project copy, then commit it in the project.
- Edit here, commit with a clear message, push. On other PCs: `git pull` (junctions pick it up).
- Third-party and Anthropic cloud skills stay out; record them in `third-party.md`.
- No secrets, tokens, `.env` values or personal data in any file.
- To change llm-council: edit the installed copy, then regenerate the patch:
  `git -C <llm-council dir> diff --binary --output=tools\llm-council\llm-council.patch` and copy new files.

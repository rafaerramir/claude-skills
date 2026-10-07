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
| `skills/new-session` | USIPDIP start routine (trigger: "New Session") |
| `skills/usipdip-continue` | USIPDIP resume routine (trigger: "USIPDIP Continue") |
| `projects/usipdip/commands` | `/handoff`, `/resume`, `/vault-index` for the USIPDIP project |
| `tools/llm-council` | Patch + setup for the local llm-council fork (codex/claude CLIs instead of OpenRouter) |
| `third-party.md` | graphify, impeccable, ECC, cloud skills: source, version, reinstall |

## Rules

- Every skill, command or agent the owner creates goes here first; the live copy is a junction to it.
- Edit here, commit with a clear message, push. On other PCs: `git pull` (junctions pick it up).
- Third-party and Anthropic cloud skills stay out; record them in `third-party.md`.
- No secrets, tokens, `.env` values or personal data in any file.
- To change llm-council: edit the installed copy, then regenerate the patch:
  `git -C <llm-council dir> diff --binary --output=tools\llm-council\llm-council.patch` and copy new files.

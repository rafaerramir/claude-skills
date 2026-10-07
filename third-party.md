# Third-party skills and plugins

Not copied into this repo: they have their own upstreams, updates and licenses. Reinstall them from the
source below. Versions are the ones in use on 2026-10-07.

| What | Source | Version | Scope | Reinstall |
|---|---|---|---|---|
| graphify (CLI + skill) | PyPI `graphifyy` | 0.9.74 | USIPDIP: project-local `.graphify-bin`; also global Python 3.11 | In USIPDIP: `.\infra\scripts\install-graphify.ps1`, then `graphify claude install` writes the skill and the PreToolUse hook |
| impeccable (skill + 4 `impeccable-*` agents) | impeccable.style (Apache 2.0) | 4.3.1 | USIPDIP `.claude/skills` + `.claude/agents` (Claude Code); `.github/skills` (GitHub Copilot) | Reinstall from upstream. Both copies are the same 4.3.1 install (2026-09-23): they differ only in their own paths and in harness wording (`reference/new-work.md`), so keep both |
| ECC (plugin: agents, skills, commands, hooks) | git marketplace `https://github.com/affaan-m/ECC.git` | 2.2.2 | user | `/plugin marketplace add affaan-m/ECC` then `/plugin install ecc@ecc` |
| claude-plugins-official | marketplace `anthropics/claude-plugins-official` | — | user | `/plugin marketplace add anthropics/claude-plugins-official` |
| obsidian-sync (plugin) | synced from the claude.ai account | — | user | Enable it in the account; script path in USIPDIP `docs/notes/account-transfer.md` §4 |
| Codex CLI | npm `@openai/codex` | 0.160.1 | global | `npm i -g @openai/codex` then `codex login` (ChatGPT plan) |

## Anthropic cloud skills

`docx`, `pdf`, `pptx`, `xlsx`, `skill-creator`, `google-workspace`, `morning`, `import-memory`, `docs`.
They sync automatically from the claude.ai account into `~/.claude/skills/synced/` on any PC signed in to it.
Do not copy them here: the document skills carry Anthropic's proprietary license.

# Naming guidelines for community skills

**This is a recommendation, not a requirement.** Nothing here blocks your PR, and no one has to approve it. Read it if it helps.

## Why this matters

When someone adopts a skill, they copy its files into their own project. If your skill contains a file with a generic name, it can silently overwrite a file they already have.

Examples already in `community/`:

- `.github/agent.md` (in `oss-vuln-remediation-highlight`) — many projects already have their own `agent.md`.
- `.claude/commands/app-resolver.md` (in `oss-vuln-remediation-highlight-imaging`) — a name another team could easily have picked too.

The adopter's file is replaced with no warning. A distinctive prefix avoids that.

## The one rule

Prefix any file whose name **you chose yourself** with `castsoftware-`.

| Instead of | Use |
|---|---|
| `agent.md` | `castsoftware-agent.md` |
| `app-resolver.md` | `castsoftware-app-resolver.md` |

Example: `community/<skill-name>/.github/agent.md` becomes `community/<skill-name>/.github/castsoftware-agent.md`.

Names that are already specific to your skill do not need a prefix. The check only looks for common generic names (such as `agent`, `config`, `settings`, `utils`, `prompt`, `rules`). The full list is in [`naming-check-patterns.json`](naming-check-patterns.json). `README.md`, `SKILL.md` and `USAGE.md` are never flagged.

If you rename a file, update anything that refers to it (other adapter files, the skill's `README.md`, the package contents table).

## The exception: files the AI tool names for you

Some paths are fixed by the AI tool and cannot be renamed:

- `.github/copilot-instructions.md`
- `.gemini/settings.json`
- `.kiro/settings/mcp.json`

Do not rename these. Instead, tell adopters to **merge, not overwrite**:

- **Markdown files** (`copilot-instructions.md`): add a one-line comment at the top, for example
  `<!-- castsoftware community skill: merge this into your existing file; do not overwrite it. -->`
- **JSON files** (`settings.json`, `mcp.json`): JSON cannot hold comments, so do not add one. State the merge note in your skill's `README.md` instead.

## Helpers

- **Check your skill:** `python3 .github/scripts/check_naming.py community/<your-skill-name>` lists anything worth a look and suggests a name. It only reports.
- **Apply the suggestions:** add `--fix` to rename flagged files with `git mv` and add the merge notice to Markdown files that have fixed names. Review the result before you commit.
- **PR comment:** when you open a PR, a bot posts a single comment with the same findings and ready-to-run `git mv` commands. It updates that comment on each push. It is informational and never blocks your PR. On PRs from forks, GitHub does not let bots comment, so the same findings appear on the workflow run's summary page instead.

# CAST AI Skills

A collection of skills and plugins built on CAST Software's AI capabilities —
official skills built by CAST, alongside skills contributed by the community.
Each skill queries live data from your CAST environment — not just the code
in front of it — to do its work.

> **New here?** Browse **[`official/`](official/)** for skills built and
> maintained by CAST, or **[`community/`](community/)** for skills shared by
> the community — pick what fits your use case. Built something of your own?
> [Contributions are welcome](.github/CONTRIBUTING.md).

Looking for something simpler — just copy-paste, no setup? See
[CAST AI Prompts](https://cast-extend.github.io/cast-prompt-library/).

## Repository structure

See [`official/`](official/) for skills built and maintained by CAST.

See [`community/`](community/) for skills contributed by the community.
Not reviewed or maintained by CAST — use at your own discretion. Have one to
share? [Contribute it](.github/CONTRIBUTING.md).

## Using a skill

### Option 1: Using an AI prompt to install (recommended)

The fastest way to get a skill working — no cloning, no copying folders by
hand.

**Before you start:** connect the CAST Imaging MCP server to your AI tool
under the name `imaging` ([setup guide](https://doc.castsoftware.com/mcp-server/windows/)),
and make sure your application has been scanned.

**Install.** Open your project and paste this into your AI tool's agent
chat:

```
Install the CAST impact-analysis skill for this tool from https://github.com/CAST-Extend/cast-ai-skills (folder official/impact-analysis-imaging). Don't overwrite existing files or settings without asking.
```

**Use.** Start a new chat and ask:

```
What breaks if I change <object name> in <application name>?
```

This depends on your assistant being able to browse the link live and
write files into your project — if it can't, use "Manually wire it into
your project" below instead. Each official skill's own adapter folder
(`.claude/`, `.cursor/`, `.github/`, `.gemini/`, `.kiro/`) is self-contained,
so there's nothing else for the assistant to fetch beyond the one folder
matching your tool.

### Option 2: Manually wire it into your project

1. Clone this repo (or download it as a ZIP) — anywhere on your machine, it
   doesn't need to sit near your own project.
2. Browse [`official/`](official/) for the skill that fits your use case,
   and check its README for prerequisites.
3. Copy your tool's folder into your own project's root (merge — don't
   replace — if you already have one):

   | Your tool            | Copy this folder |
   |-----------------------|-------------------------|
   | Claude Code           | `.claude/`              |
   | GitHub Copilot        | `.github/`              |
   | Cursor                | `.cursor/`              |
   | Gemini Code Assist    | `.gemini/`              |
   | Kiro                  | `.kiro/`                |

   For example, using Claude Code, if your project already has one skill
   installed and you're adding a second (merge, not replace):

   | Before (your project) | After (your project) |
   |---|---|
   | `my-project/` | `my-project/` |
   | `├── src/` | `├── src/` |
   | `├── package.json` | `├── package.json` |
   | `└── .claude/` | `└── .claude/` |
   | `    ├── commands/` | `    ├── commands/` |
   | `    │   └── some-other-skill.md` | `    │   ├── some-other-skill.md` |
   | `    └── skills/` | `    │   └── impact-analysis.md` |
   | `        └── some-other-skill/` | `    └── skills/` |
   | `            └── SKILL.md` | `        ├── some-other-skill/` |
   | | `        │   └── SKILL.md` |
   | | `        └── impact-analysis/` |
   | | `            └── SKILL.md` |

   Only the two new `impact-analysis` files are added — everything already
   there (`some-other-skill`, and anything else in `.claude/`) stays as-is.

   Each adapter is self-contained, so this also works at the user/global
   level — see [this guide](.github/folder-structure-mapping.md) for
   exactly where each tool's folder goes, at either level.
4. Use it in your tool as you normally would — check the skill's own README
   if it needs a specific trigger phrase or command.

### Option 3: No IDE handy? Copy and paste directly

Open a skill's `skills/<name>.md` file and paste it directly into any chat
with CAST Imaging MCP access.

Working on something more experimental — hosted agents, multi-step
workflows? CAST AI Lab is our gated R&D preview. Reach out to
m.yin@castsoftware.com for early access.

## Skill layout

Every skill folder (`<skill-name>/`) follows this layout:

| Path | Contains |
|---|---|
| `README.md` | Standardized description (see template in `.github/CONTRIBUTING.md`) |
| `skills/` | Canonical copy of the workflow, for reading or pasting directly |
| `.claude/` | Claude Code adapter |
| `.github/` | GitHub Copilot adapter |
| `.cursor/` | Cursor adapter |
| `.gemini/` | Gemini Code Assist adapter |
| `.kiro/` | Kiro adapter |

Not every skill supports every provider — check the skill's README for its
available adapters. Where a skill's adapters are self-contained (check its
README's "Package Contents"), each tool folder works on its own — the
`skills/` folder is a readable reference copy, not something you also need
to copy alongside it. For where each of these folders maps to on your own
machine — project-level or global — see
[`.github/folder-structure-mapping.md`](.github/folder-structure-mapping.md).

## Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## Questions or want a skill that doesn't exist yet?

Check [Discussions](../../discussions) — ask a question, or post what
you're trying to do and see if someone's solved it or wants to pick it up.

## Questions

For any question, contact m.yin@castsoftware.com.

## License

[MIT](LICENSE)

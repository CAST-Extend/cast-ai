# Folder structure mapping across tools

Where each tool's files live — at the project level (inside your repo,
alongside the code they apply to) and at the global/user level (installed
once, available in every project on your machine) — plus what a real
install looks like when you're adding a skill to a project that already
has one.

## Project-level vs. global-level, per tool

| Tool | Project level (in your repo) | Global / user level | Notes |
|---|---|---|---|
| **Claude Code** | `.claude/skills/`, `.claude/commands/` | `~/.claude/skills/`, `~/.claude/commands/` | Exact mirror of the project structure, just rooted at your home directory instead of the repo. |
| **Kiro** | `.kiro/steering/`, `.kiro/settings/mcp.json` | `~/.kiro/steering/`, `~/.kiro/settings/mcp.json` | Exact mirror, confirmed directly from Kiro's own docs — the cleanest of the five. |
| **Gemini CLI** | `.gemini/settings.json`, `.gemini/styleguide.md` | `~/.gemini/settings.json` (MCP servers — exact mirror) | `styleguide.md` is this repo's own naming convention, not a Gemini CLI feature. There's no global `styleguide.md` equivalent — the nearest global mechanism is Gemini's own context file, `~/.gemini/GEMINI.md`. To make a skill's workflow global, paste its content into that file rather than expecting a file-for-file copy. |
| **Cursor** | `.cursor/rules/*.mdc` | `~/.cursor/rules/` is documented by Cursor, but multiple user reports describe it as unreliable in practice — only discovered when your project happens to sit inside your home directory, and not shown in the Customize UI even when it is loading. | For a dependable global rule, use **Cursor Settings → Rules → User Rules** instead — it's pasted text (not a file you drop in), but it's the version Cursor actually keeps in sync and shows in its UI. |
| **GitHub Copilot** | `.github/prompts/*.prompt.md` | No single confirmed drop-in folder. VS Code manages global prompt files through your user profile (check the `chat.promptFilesLocations` setting in VS Code); Copilot CLI's own global config lives at `~/.copilot/settings.json`, separate from prompt files. | Check your tool's own settings rather than assume a path — this is the one tool here without a clean project→global mirror. |

**Three of five (Claude Code, Kiro, and Gemini CLI's MCP config) are a
clean mirror** — same relative paths, just rooted at `~` instead of your
project. **Cursor and GitHub Copilot don't have an equally reliable
file-based global story** — their own Settings UI is the more dependable
route for a global/user-level setup with either of those two.

## Example: adding a second skill to a project that already has one

The examples in the main README assume an empty project. In practice you
likely already have at least one skill installed — here's what adding a
community skill (called `impact-analysis` in these examples) looks like for
each tool when something else is already there. In every case: merge, don't replace, and only the new
skill's own files are added.

### Claude Code

```
Before                                  After
.claude/                                .claude/
├── commands/                           ├── commands/
│   └── some-other-skill.md             │   ├── some-other-skill.md
└── skills/                             │   └── impact-analysis.md
    └── some-other-skill/               └── skills/
        └── SKILL.md                        ├── some-other-skill/
                                             │   └── SKILL.md
                                             └── impact-analysis/
                                                 └── SKILL.md
```

### Kiro

```
Before                                  After
.kiro/                                  .kiro/
├── steering/                           ├── steering/
│   └── some-other-skill.md             │   ├── some-other-skill.md
└── settings/                           │   └── impact-analysis.md
    └── mcp.json                        └── settings/
        {"mcpServers":                      └── mcp.json
          {"some-other": {...}}}                {"mcpServers":
                                                   {"some-other": {...},
                                                    "imaging": {...}}}
```

**`mcp.json` is a single shared file, not one per skill.** If an
`imaging` entry isn't already there, add it as a new key inside the
existing `mcpServers` object — don't overwrite the file, or you'll remove
whatever MCP servers your other skill already registered.

### Gemini CLI

```
Before                                  After
.gemini/                                .gemini/
├── settings.json                       ├── settings.json
│   {"mcpServers":                      │   {"mcpServers":
│     {"some-other": {...}}}            │     {"some-other": {...},
└── styleguide.md                       │      "imaging": {...}}}
    (some-other-skill's workflow)       └── styleguide.md
                                             (some-other-skill's workflow,
                                              plus impact-analysis's,
                                              both still present)
```

**Both files are shared, single files per project — same caveat as
Kiro's `mcp.json`.** `settings.json` needs a new key added inside the
existing `mcpServers` object, and `styleguide.md` needs the new skill's
workflow appended underneath whatever is already in the file, not
replacing it.

### Cursor

```
Before                                  After
.cursor/                                .cursor/
└── rules/                              └── rules/
    └── some-other-skill.mdc                ├── some-other-skill.mdc
                                             └── impact-analysis.mdc
```

One `.mdc` file per skill — a straight additive copy, no merging needed.

### GitHub Copilot

```
Before                                  After
.github/                                .github/
└── prompts/                            └── prompts/
    └── some-other-skill.prompt.md          ├── some-other-skill.prompt.md
                                             └── impact-analysis.prompt.md
```

One `.prompt.md` file per skill — also a straight additive copy.

## Why this matters

Claude Code, Cursor, and GitHub Copilot are all one-file (or one-folder)
per skill, so adding a second skill is always just "add the new file
alongside the old one." **Kiro and Gemini CLI are the two exceptions** —
their MCP configuration is one shared file per project (or per global
scope), so installing a second skill into either of them means editing an
existing file's contents, not just copying a new one in. Worth knowing
before you (or an agent) blindly overwrite a file that already had
something in it.

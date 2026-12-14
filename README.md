# CAST AI Skills

A collection of skills, prompts, and plugins that build on CAST Software's MCP
capabilities (Imaging, Highlight, Gatekeeper).

> **New here?** Browse **[`official/`](official/)** for skills built and
> maintained by CAST, or **[`community/`](community/)** for skills shared by
> the community — pick what fits your use case. Built something of your own?
> [Contributions are welcome](.github/CONTRIBUTING.md).

Looking for something simpler — just copy-paste, no setup? See
[CAST AI Prompts](https://cast-extend.github.io/cast-prompt-library/).

Each skill packages an AI-assisted engineering workflow grounded in CAST
Software Intelligence.

## Repository structure

See [`official/`](official/) for skills built and maintained by CAST.

See [`community/`](community/) for skills contributed by the community.
Not reviewed or maintained by CAST — use at your own discretion. Have one to
share? [Contribute it](.github/CONTRIBUTING.md).

Looking for something simpler? See [CAST AI Prompts](https://cast-extend.github.io/cast-prompt-library/).

### Skill layout

```
<skill-name>/
  README.md     standardized description (see template in .github/CONTRIBUTING.md)
  skills/       prompt definitions
  .claude/      Claude Code adapter
  .github/      GitHub Copilot adapter
  .cursor/      Cursor adapter
  .gemini/      Gemini Code Assist adapter
  .kiro/        Kiro adapter
```

Not every skill supports every provider — check the skill's README for its
available adapters.

## Using a skill

There's more than one way to use a skill — pick whichever fits how you work.

**Wire it into your project (recommended for regular use)**
1. Clone this repo (or download it as a ZIP) — anywhere on your machine, it
   doesn't need to sit near your own project.
2. Browse [`official/`](official/) for the skill that fits your use case,
   and check its README for prerequisites.
3. Copy your tool's folder, plus the skill's `skills/` folder, into your
   own project's root (merge — don't replace — if you already have one):

   | Your tool            | Also copy this folder |
   |-----------------------|-------------------------|
   | Claude Code           | `.claude/`              |
   | GitHub Copilot        | `.github/`              |
   | Cursor                | `.cursor/`              |
   | Gemini Code Assist    | `.gemini/`              |
   | Kiro                  | `.kiro/`                |

   (`skills/` is copied alongside whichever one you pick.)

   For example, using Claude Code:

   ```
   Before (your project):          After (your project):
   my-project/                     my-project/
   ├── src/                        ├── src/
   └── package.json                ├── package.json
                                    ├── .claude/
                                    │   ├── commands/
                                    │   │   └── impact-analysis.md
                                    │   └── skills/
                                    │       └── impact-analysis/
                                    │           └── SKILL.md
                                    └── skills/
                                        └── impact-analysis.md
   ```
4. Use it in your tool as you normally would — check the skill's own README
   if it needs a specific trigger phrase or command.

**Already in an AI coding assistant?** Paste this page's link — or a specific
skill's link — into your chat and ask it what's here, or to run a skill
directly. No cloning needed. This depends on your assistant being able to
browse links live, so results may vary — here's an example to try:

> Here's a repo of CAST AI skills: https://github.com/CAST-Extend/cast-ai/tree/main.
> What's available, and can you use the Impact Analysis skill to check what
> breaks if I change `<object_name>` in `<application>`?

If your assistant can't fetch the link, use "Wire it into your project"
above, or paste the skill's raw prompt directly (below).

**No IDE handy?** Open a skill's `skills/<name>.md` file and paste it into
any chat with CAST Imaging MCP access.

Working on something more experimental — hosted agents, multi-step
workflows? CAST AI Lab is our gated R&D preview. Reach out to
m.yin@castsoftware.com for early access.

## Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## Questions

For any question, contact m.yin@castsoftware.com.

## License

[MIT](LICENSE)

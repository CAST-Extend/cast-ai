# Contributing

## How it works

- `community/` — open to all contributors. Create a folder, add your toolkit, open a PR.
  No review is required and none is guaranteed — contribute at your own pace,
  and anyone adopting a community toolkit does so at their own discretion.
- `official/` — built and maintained by CAST.

## What we welcome

Any AI-assisted workflow grounded in CAST products (Imaging, Highlight, Gatekeeper)
that helps users get more value from them — code review skills, remediation
workflows, analysis prompts, and similar.

## What we don't accept

CAST does not pre-review submissions, but may remove, without notice, anything that:
- Violates GitHub's or CAST's acceptable use policies
- Contains malicious code, security exploits, or content intended to harm users or systems
- Infringes third-party IP, or contains secrets/credentials

## Transforming a skill into a toolkit

If you already have a working skill — a prompt file, a SKILL.md, a Copilot prompt, or any workflow definition — you can use your AI IDE to package it as a proper toolkit. Paste the prompt below into your AI assistant with your skill file open.

```
I have a skill file that implements an AI-assisted workflow using CAST products.
Help me turn it into a cast-ai toolkit following the repository conventions.

Do the following steps:

1. **Extract the core workflow** into `skills/<skill-name>.md`.
   Remove any provider-specific frontmatter (model, mode, tools declarations).
   Keep the full prompt logic, MCP tool calls, output format, and rules.

2. **Create provider adapter stubs** for each AI IDE the skill is compatible with.
   Use only the adapters that make sense given the skill's MCP requirements:
   - `copilot/`  → `.github/prompts/<skill-name>.prompt` + `.vscode/mcp.json`
   - `claude/`   → `.claude/commands/<skill-name>.md` + `.claude/skills/<skill-name>/SKILL.md`
   - `cursor/`   → `.cursor/rules/<skill-name>.mdc`
   - `gemini/`   → `.gemini/settings.json` + `.gemini/styleguide.md`
   - `kiro/`     → `.kiro/settings/mcp.json` + `.kiro/steering/<skill-name>.md`
   Each adapter must reference `skills/<skill-name>.md` rather than duplicating the workflow.
   MCP server URLs and API keys must use placeholders — never hardcode credentials.

3. **Write `README.md`** using this exact section order:
   # <Toolkit name>
   ## Executive Summary
   ## CAST Use Case
   <!-- One of: Tech debt reduction | Risk reduction | Technology upgrades |
        App maintenance & enhancement | Modernization acceleration |
        Business rule extraction | Other -->
   ## Target Users
   ## Benefits
   ## Status
   <!-- One of: Demonstration only | Pilot-ready | Production-tested -->
   ## Status
   <!-- One of: Demonstration only | Pilot-ready | Production-tested -->
   ## Version
   <!-- Semantic version, e.g. 1.0.0 for an initial release -->
   ## Solution Description
   ## Outputs Produced
   ## Workflow
   ## Pre-requisites
   ## Limitations
   ## Package Contents

   Derive each field from the skill content. Do not invent information —
   if a field cannot be determined from the skill, leave a <!-- TODO --> comment.

4. **Name the toolkit folder** in lowercase, hyphen-separated, descriptive of the workflow
   (e.g. `oss-vuln-remediation-highlight`, `impact-analysis-imaging`).
   Do not encode the provider name in the folder name.

5. **Check for secrets**: scan all generated files for hardcoded API keys, tokens,
   domain IDs, UUIDs, or URLs that look like real endpoints. Replace with placeholders.

Place the result under `community/<toolkit-name>/` and open a PR.
```

---

## Submitting a toolkit

1. Create a folder under `community/<your-toolkit-name>/` (lowercase, hyphen-separated).
2. Add a `README.md` using the template below.
3. Add your toolkit files (skills, provider adapters).
4. Open a PR against `main` (not a feature branch of someone else's fork, and not `staged`).
5. CI checks that your changes stay within `community/`. A bot also leaves one
   (auto-updating, non-blocking) comment flagging any filenames that might
   conflict with something an adopter already has — informational only, it
   never blocks your PR. See [NAMING_GUIDELINES.md](NAMING_GUIDELINES.md).

Testing end-to-end requires access to the CAST products a toolkit uses. If you
don't have them, say so in your PR description — CAST does not test or
validate community submissions on your behalf.

---

## Contributing from outside CAST

You don't need a CAST account or a `castsoftware.com` email — any GitHub account can contribute. External contributors don't have write access to this repository, so work happens in a fork:

1. **Fork** the repository: click **Fork** on [github.com/CAST-Extend/cast-ai](https://github.com/CAST-Extend/cast-ai).
2. **Clone your fork** and create a branch:
   ```bash
   git clone https://github.com/<your-user>/cast-ai.git
   cd cast-ai
   git remote add upstream https://github.com/CAST-Extend/cast-ai.git
   git checkout -b <your-toolkit-name>
   ```
3. **Add your toolkit** under `community/<your-toolkit-name>/` following [Submitting a toolkit](#submitting-a-toolkit).
4. **Commit and push** to your fork:
   ```bash
   git push -u origin <your-toolkit-name>
   ```
5. **Open a pull request** from your fork's branch to `CAST-Extend/cast-ai:main`.

Before opening the PR, sync with the latest `main` to avoid conflicts:

```bash
git fetch upstream
git rebase upstream/main
```

Notes:
- For first-time contributors, a maintainer must approve the CI run before checks start — this is a standard GitHub safeguard, not a rejection.
- The scope check fails if your PR touches anything outside `community/` (including root files such as `README.md`).
- Testing a toolkit end-to-end requires access to the CAST products it uses (Highlight, Imaging, …) and their API keys. If you don't have them, say so in the PR description — CAST does not test or validate community submissions on your behalf.

---

## Toolkit README template

```markdown
# <Toolkit name>

## Executive Summary
<!-- One paragraph: what problem this solves, how it works, who it's for. -->

## CAST Use Case
<!-- One of: Tech debt reduction | Risk reduction | Technology upgrades |
     App maintenance & enhancement | Modernization acceleration |
     Business rule extraction | Other -->

## Target Users
<!-- e.g. Application developer, Architect, Tech lead -->

## Benefits
<!-- Bullet list: what the user gains (accuracy, speed, effort reduction…) -->

## Status
<!-- One of: Demonstration only | Pilot-ready | Production-tested -->

## Version
<!-- Semantic version, e.g. 1.2.0. Bump on each update:
     patch = fixes/docs, minor = new capability, major = breaking change.
     Optionally list recent changes:
     - 1.2.0 — added Cursor adapter
     - 1.1.0 — improved fix validation step
     - 1.0.0 — initial release -->

## Solution Description
<!-- How the toolkit works technically: which CAST products are queried,
     what the AI does with the data, how fixes or outputs are validated. -->

## Outputs Produced
<!-- What the user gets at the end: remediated code, reports, diagrams… -->

## Workflow
<!-- Linear sequence, e.g.:
     Developer prompt → AI request → CAST data retrieval → generated fix → validation → human review -->

## Pre-requisites
<!-- CAST products or capabilities required (for example GraphRAG), MCP configuration,
     and which AI tools / LLM providers this toolkit supports. -->

## Limitations
<!-- Known gaps: manual steps required, unsupported technologies,
     dependency on scan completeness, etc. -->

## Package Contents
<!-- Table of files/folders in this toolkit and what each one does. -->
```

## Toolkit folder layout

```
community/<toolkit-name>/
  README.md
  skills/             prompts and workflow definitions
  copilot/            GitHub Copilot adapter (drop into project root)
    .github/
    .vscode/
  claude/             Claude Code adapter (drop into project root)
    .claude/
  cursor/             Cursor adapter (drop into project root)
    .cursor/
  gemini/             Gemini Code Assist adapter (drop into project root)
    .gemini/
  kiro/               Amazon Kiro adapter (drop into project root)
    .kiro/
```

Provider adapters are optional — submit what you have. Other contributors can add adapters later.

## Rules

- Only modify files under `community/`. CI rejects PRs that touch `official/`.
- Toolkit names are lowercase, hyphen-separated.
- Each toolkit's `README.md` must state which AI tools it supports and any CAST capabilities it requires (for example GraphRAG).
- Do not commit secrets, API keys, or personal credentials.
- Optional: see [NAMING_GUIDELINES.md](NAMING_GUIDELINES.md) for a voluntary naming recommendation (a `castsoftware-` prefix on file names you choose).

## Questions

For any question, contact m.yin@castsoftware.com.

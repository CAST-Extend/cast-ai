# Contributing

We welcome contributions to `community/` — if you've built something useful
with CAST Imaging, Highlight, or Gatekeeper and an AI assistant, we'd love to
include it.

## This repository is public

Everything you push here is visible to anyone on the internet: files, commit
messages, PR descriptions and comments, and every earlier commit in your PR.
Deleting something in a later commit does **not** remove it from the history.
Before you submit, take out:

- **Secrets:** API keys, tokens, passwords, certificates, private keys and
  connection strings, including the keys for your CAST Imaging, CAST Highlight
  or MCP server.
- **Customer information:** customer and project names, and anything taken from
  a customer environment (real code, object or table names, screenshots,
  analysis output). Use generic examples instead, such as "a retail
  application".
- **Internal or personal details:** internal host names, URLs and IP addresses,
  personal email addresses, and file paths that contain a user name.
- **Anything under NDA or marked confidential.**

Use placeholders in examples, such as `<your-api-key>` or
`https://<your-imaging-host>`.

If you pushed a real secret by mistake, treat it as compromised: revoke or
rotate it first, then contact m.yin@castsoftware.com so the history can be
cleaned up.

**Automated check.** A check called "Secret and private-info scan" runs on
every pull request. It looks only at the lines your PR adds. It fails the PR if
it finds something that looks like a real secret (private keys, cloud, GitHub,
Slack or API tokens, a password inside a URL), and it lists softer signals
(email addresses outside CAST, private IP addresses, internal host names,
personal folder paths) without failing. It never prints the value it found, only
the file, line and kind. It cannot recognise customer or project names, and a
clean result is not a guarantee, so please check your files yourself. You can run
the same check before you push (use `python` instead of `python3` on Windows):

```
python3 .github/scripts/check_secrets.py --staged      # changes you are about to commit
python3 .github/scripts/check_secrets.py --all         # every file in your checkout
```

If a flagged value is clearly fake, add `secret-scan: ignore` in a comment on
that line.

## How it works

- `community/` — open to all contributors. No review is required and none is
  guaranteed — contribute at your own pace, and anyone adopting a community
  skill does so at their own discretion.
- `official/` — built and maintained by CAST.

## Submitting a skill

A skill submission is: a folder under `community/<your-skill-name>/`, a
`README.md` using the template below, your skill files (and, ideally,
provider adapters — see "Recommended" below), opened as a PR against
`main`. CI checks that your changes stay within `community/` and scans them for secrets (see "This repository is public" above). A bot also
leaves one (auto-updating, non-blocking) comment flagging any filenames
that might conflict with something an adopter already has — informational
only, it never blocks your PR. See [NAMING_GUIDELINES.md](/.github/NAMING_GUIDELINES.md).

There are two ways to actually do this:

### The easy way: GitHub's web editor

1. Open the [`community/`](/community/) folder on GitHub. Click **Add file → Create new file**.
2. For the file name, type `<your-skill-name>/README.md` (the `/` creates the
   folder). Paste in the [README template](#skill-readme-template).
3. Scroll down, choose **Commit directly to a new branch**, then click
   **Propose changes**. GitHub opens a pull request for you.
4. Add one more file the same way: `<your-skill-name>/skills/<your-skill-name>.md`,
   with your actual prompt. Commit it to the *same* branch, so both land in
   one pull request.
5. Open the pull request GitHub just created.

Best for a simple submission — a skill file or two, no adapters. You can add
adapter folders (`.claude/`, `.github/`, etc.) this way too, just one file
at a time.

### For local testing or multiple files: working from a fork

If you want to test your skill before submitting, or you're adding several
files at once:

1. **Fork** the repository: click **Fork** on [github.com/CAST-Extend/cast-ai-skills](https://github.com/CAST-Extend/cast-ai-skills).
2. **Clone your fork, add the upstream remote, and branch from the latest `main`:**
   ```bash
   git clone https://github.com/<your-user>/cast-ai-skills.git
   cd cast-ai-skills
   git remote add upstream https://github.com/CAST-Extend/cast-ai-skills.git
   git fetch upstream
   git checkout -b <your-skill-name> upstream/main
   ```
3. **Add your skill** under `community/<your-skill-name>/`.
4. **Commit and push:**
   ```bash
   git add community/<your-skill-name>
   git commit -m "Add <your-skill-name> skill"
   git push -u origin <your-skill-name>
   ```
5. **Open a pull request** from your fork's branch to `CAST-Extend/cast-ai-skills:main`.

If `main` has moved since you branched and you'd like to catch up before
(or after) opening the PR:

```bash
git fetch upstream
git rebase upstream/main
git push --force-with-lease
```

Notes:
- For first-time contributors, a maintainer must approve the CI run before checks start — this is a standard GitHub safeguard, not a rejection.
- The scope check fails if your PR touches anything outside `community/` (including root files such as `README.md`).

We recommend including adapters for the AI tools your skill works with — it's
what lets someone adopt it without extra setup. It's not required: submit
what you have, and other contributors can add adapters later.

## Suggested layout for a new skill (optional)

If you already have a working skill — a prompt file, a SKILL.md, a Copilot prompt, or any workflow definition — you can use your AI IDE to package it following the repository conventions. Paste the prompt below into your AI assistant with your skill file open.

```
I have a skill file that implements an AI-assisted workflow using CAST products.
Help me turn it into a cast-ai skill following the repository conventions.

Do the following steps:

1. **Extract the core workflow** into `skills/<skill-name>.md`.
   Remove any provider-specific frontmatter (model, mode, tools declarations).
   Keep the full prompt logic, MCP tool calls, output format, and rules.

2. **Create provider adapter stubs** for each AI IDE the skill is compatible with,
   as direct top-level folders alongside `skills/` (not nested under a per-tool
   wrapper folder). Use only the adapters that make sense given the skill's MCP
   requirements:
   - `.github/`  → `.github/prompts/<skill-name>.prompt` + `.vscode/mcp.json`
   - `.claude/`  → `.claude/commands/<skill-name>.md` + `.claude/skills/<skill-name>/SKILL.md`
   - `.cursor/`  → `.cursor/rules/<skill-name>.mdc`
   - `.gemini/`  → `.gemini/settings.json` + `.gemini/styleguide.md`
   - `.kiro/`    → `.kiro/settings/mcp.json` + `.kiro/steering/<skill-name>.md`
   Each adapter must reference `skills/<skill-name>.md` rather than duplicating the workflow.
   MCP server URLs and API keys must use placeholders — never hardcode credentials.

3. **Write `README.md`** using this recommended section order:
   # <Skill name>
   ## Executive Summary
   ## CAST Use Case
   <!-- One of: Tech debt reduction | Risk reduction | Technology upgrades |
        App maintenance & enhancement | Modernization acceleration |
        Business rule extraction | Other -->
   ## Target Users
   ## Benefits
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

4. **Name the skill folder** in lowercase, hyphen-separated, descriptive of the workflow
   (e.g. `oss-vuln-remediation-highlight`, `impact-analysis-imaging`).
   Do not encode the provider name in the folder name.

5. **Check for secrets**: scan all generated files for hardcoded API keys, tokens,
   domain IDs, UUIDs, or URLs that look like real endpoints. Replace with placeholders.

Place the result under `community/<skill-name>/` and open a PR.
```

This layout is a recommendation, not a requirement — any working skill is welcome even if it doesn't follow this structure exactly.

## What we don't accept

CAST does not pre-review submissions, but may remove, without notice, anything that:
- Violates GitHub's or CAST's acceptable use policies
- Contains malicious code, security exploits, or content intended to harm users or systems
- Infringes third-party IP, or contains secrets, credentials, customer names or other private or confidential information

## Skill README template

```markdown
# <Skill name>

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
<!-- How the skill works technically: which CAST products are queried,
     what the AI does with the data, how fixes or outputs are validated. -->

## Outputs Produced
<!-- What the user gets at the end: remediated code, reports, diagrams… -->

## Workflow
<!-- Linear sequence, e.g.:
     Developer prompt → AI request → CAST data retrieval → generated fix → validation → human review -->

## Pre-requisites
<!-- CAST products or capabilities required (for example GraphRAG), MCP configuration,
     and which AI tools / LLM providers this skill supports. -->

## Limitations
<!-- Known gaps: manual steps required, unsupported technologies,
     dependency on scan completeness, etc. -->

## Package Contents
<!-- Table of files/folders in this skill and what each one does. -->
```

## Skill folder layout

```
community/<skill-name>/
  README.md
  skills/       prompts and workflow definitions
  .claude/      Claude Code adapter
  .github/      GitHub Copilot adapter
  .cursor/      Cursor adapter
  .gemini/      Gemini Code Assist adapter
  .kiro/        Kiro adapter
```

Each adapter sits directly alongside `skills/`.
Provider adapters are optional — submit what you have. Other contributors can add adapters later.

## Recommended

- Skill names: lowercase, hyphen-separated.
- Your skill's README states which AI tools it supports and any CAST capabilities it requires (for example GraphRAG).
- See [NAMING_GUIDELINES.md](/.github/NAMING_GUIDELINES.md) for a voluntary naming convention (a `castsoftware-` prefix on file names you choose) that avoids silently overwriting a file an adopter already has.

## Questions

Having trouble with the GitHub process, or would rather not go through it
yourself? Contact m.yin@castsoftware.com directly — send over what you'd
like to contribute, and it'll get submitted on your behalf.

For any other question, contact m.yin@castsoftware.com.

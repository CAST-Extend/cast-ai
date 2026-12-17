# Impact Analysis — CAST Imaging

## Executive Summary

Produces a complete, risk-scored blast radius report for any code object in a CAST Imaging application. Developers and architects use it to assess the scope and risk of a change before touching code — answering "What breaks if I change X?" with deterministic data from CAST Imaging rather than guesswork or manual tracing.

## CAST Use Case

App maintenance & enhancement

## Target Users

Application developer, Architect, Tech lead

## Benefits

- Instant blast radius: callers, callees, transactions, data flows, and cross-application dependencies surfaced in seconds
- Risk score calculated from CAST data — no subjective assessment
- Prioritized test plan generated automatically alongside the report
- Optional writeback: impacted objects tagged in CAST Imaging for visual blast radius exploration

## Status

Pilot-ready

## Version

1.0.0

## Solution Description

The skill queries CAST Imaging via MCP across 8 steps (parallelized where independent): MCP health check → object resolution → internal structure → inward/outward callers → transaction impact → data flow impact → cross-application dependencies. A weighted risk score (coupling + transaction criticality + data flow + cross-app penalty) classifies the change as LOW / MEDIUM / HIGH / CRITICAL.

## Outputs Produced

- Structured impact report (markdown) with blast radius summary, risk level, critical paths, affected objects table, and recommended test plan
- (Optional) Tags applied to all impacted objects in CAST Imaging

## Workflow

Developer prompt → object + application resolution → 8-step MCP query chain → risk score calculation → impact report → (optional) writeback to CAST Imaging

## Pre-requisites

- CAST Imaging instance with MCP server enabled
- AI coding assistant with MCP and Agent Skills support (Claude Code, GitHub Copilot, Cursor, Gemini CLI, Kiro)
- CAST Imaging MCP server registered in your IDE settings, under any name (see [CAST MCP setup guide](https://doc.castsoftware.com/mcp-server/windows/))

## Limitations

- Requires a completed CAST Imaging scan of the target application
- Cross-application impact is reported at application level only, not per object
- Writeback of more than 50 objects requires explicit user confirmation

## Package Contents

| Path | Description |
|------|-------------|
| `skills/impact-analysis/SKILL.md` | The skill — the full workflow |
| `.claude-plugin/` | Claude Code plugin and marketplace manifests |
| `.antigravity-plugin/` | Antigravity plugin manifest |
| `CHANGELOG.md` | Plugin release history |
| `LICENSE` | MIT license |

## Install as a Claude Code plugin

**Install** — inside Claude Code:

```
/plugin marketplace add https://raw.githubusercontent.com/CAST-Extend/cast-ai-skills/main/official/impact-analysis-imaging/.claude-plugin/marketplace.json
/plugin install impact-analysis-imaging
```

Or from a terminal (Claude Code 2.1.292+):

```bash
claude plugin install impact-analysis-imaging --marketplace https://raw.githubusercontent.com/CAST-Extend/cast-ai-skills/main/official/impact-analysis-imaging/.claude-plugin/marketplace.json
```

**Use** — ask a question, or run the skill directly:

```
What breaks if I change OrderService in MyApp?
/impact-analysis-imaging:impact-analysis MyApp OrderService
```

**Update**

```
/plugin marketplace update impact-analysis-imaging
```

To update automatically: `/plugin` → **Marketplaces** → `impact-analysis-imaging` → enable auto-update.

**Uninstall**

```
/plugin uninstall impact-analysis-imaging
/plugin marketplace remove impact-analysis-imaging
```

**Without the plugin** — copy `skills/impact-analysis/` into `.claude/skills/` in your project (or `~/.claude/skills/`). For other AI tools, see [Manually wire it into your project](../../README.md#option-2-manually-wire-it-into-your-project).

**Troubleshooting**

- *"No CAST Imaging MCP server is available"* — no connected MCP server offers the CAST Imaging tools. Add the server (any name works) and restart Claude Code.
- Still on an old version after a release — run `/plugin marketplace update impact-analysis-imaging`, then restart Claude Code.
- Use either the plugin or a copied `impact-analysis` skill folder, not both — otherwise two copies of the same skill are loaded.

## Install as an Antigravity plugin

```bash
agy plugin install https://github.com/CAST-Extend/cast-ai-skills/tree/main/official/impact-analysis-imaging
```

Run the same command again to update. To remove it: `agy plugin uninstall impact-analysis-imaging`.

**Use** — ask a question, or run the skill directly:

```
What breaks if I change OrderService in MyApp?
/impact-analysis MyApp OrderService
```

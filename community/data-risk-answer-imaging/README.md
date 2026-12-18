# Data-risk answer — CAST Imaging

## Executive Summary

Answers plain-language questions about a business value in an application analyzed by CAST Imaging: what can change it, what shows it on screen, whether some population can get a wrong value, and how sure the answer is. The user asks like a business person ("I'm worried part-timers get the wrong leave balance somewhere"). The skill builds the closed list of writers and readers from the Imaging graph, reads the source of each one, records every object in a ledger, and returns a one-page answer with evidence. In Claude Code, a Stop hook refuses to let the agent finish while any ledger row is unchecked.

## CAST Use Case

App maintenance & enhancement

## Target Users

Business analyst, Product owner, Tech lead, Application developer

## Benefits

- Plain-language questions get a closed list instead of a best guess: every object that writes or reads the value, from the Imaging graph.
- Every claim carries its basis (graph, source file and line), so it can be checked.
- "How sure are you?" gets a coverage statement (what the list is based on, what the graph can't see, what was blocked and why), not an account of effort.
- The ledger and the Stop hook make the agent finish the reading without the user having to push.
- Fixed one-page format: answer first, ranked risks, writers, readers, coverage.

## Status

Demonstration only. Tested on one .NET / SQL Server application in Claude Code on Windows. The Stop hook was tested on Windows (Git Bash); Linux and macOS are expected to work (`sh`) but are not tested yet.

## Version

1.0.1
- 1.0.1 — explicit Step 0: when CAST Imaging isn't connected, the skill stops, explains why, and offers a source-only analysis labelled as such.
- 1.0.0 — initial release: closed list from the graph, mandatory source reading, ledger with gate, Stop hook, fixed answer format.

## Solution Description

- **Semantic search** (CAST Imaging GraphRAG) maps business words to the tables and columns that store the value, including when code names are in another language.
- **Structural search** gives the inward links on those tables (writers and readers by access type), the callers up to entry points (screens, APIs, jobs, imports), transactions and data graphs. Objects with no caller are confirmed by a source search.
- **Source reading** is mandatory for every writer and every helper that computes the value, to check the rule in question (for example, whether a part-time factor is applied). Tables a writer reads to compute the value are followed one level.
- **Ledger** (`.imaging-risk/ledger.md` in the project root): one row per object with status `todo`, `done`, `blocked` or `out-of-scope` and its evidence. The answer may only be written when no row is `todo`.
- **Stop hook** (Claude Code only, in the skill's frontmatter): a short POSIX `sh` check. If the ledger still has `todo` rows when the agent stops, it sends the agent back with their names (once per turn, to avoid loops). It only reads the ledger and never writes anything. It is only active in sessions where the skill was invoked.

## Outputs Produced

- A one-page answer: verdict and confidence, ranked risks (who is affected, where, on what basis), what changes the value, what shows it, coverage, off-question findings, next step.
- The ledger file with every object checked and its evidence.

## Workflow

User question in plain language → semantic search for the starting tables → structural search for writers, readers, callers and entry points → source reading for each writer, helper and recomputing screen → ledger closed (no `todo`) → Stop hook check → one-page answer.

## Pre-requisites

- CAST Imaging with the MCP server enabled, with both semantic search (GraphRAG) and structural search available for the application.
- The application's source code open in the project, for the mandatory source reading.
- Claude Code. On Windows, Git Bash is needed for the Stop hook (it is the default hook shell when installed); without it the skill works without the hook.
- The workflow in `skills/data-risk-answer-imaging.md` can be pasted into any assistant with CAST Imaging MCP access, without the hook.

## Limitations

- Tested on one application only.
- Calls not visible to the graph (dynamic SQL, tables addressed by variable, jobs or manual edits outside the repository) are reported as coverage gaps, not found.
- Thorough by design: a run reads every writer and helper, so it takes several minutes and more tokens than a quick answer.
- The ledger is written to the project root (`.imaging-risk/`); add it to `.gitignore` if needed.
- Only the Claude Code adapter is provided. Other adapters can be added from `skills/data-risk-answer-imaging.md`; they won't have the Stop hook.

## Package Contents

| Path | Description |
|------|-------------|
| `skills/data-risk-answer-imaging.md` | Canonical copy of the workflow, for reading, editing, or pasting into any chat with CAST Imaging MCP access |
| `.claude/skills/data-risk-answer-imaging/SKILL.md` | Claude Code adapter, self-contained, with the Stop hook in its frontmatter. Copy the `.claude/` folder into your project root, or the skill folder into `~/.claude/skills/` |

The two copies are kept in sync by hand; update both when the workflow changes.

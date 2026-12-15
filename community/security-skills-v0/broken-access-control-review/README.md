# Broken Access Control Review — CAST Imaging

## Executive Summary

List the API endpoints, show which have a visible permission check, and rank those without one by the data they reach.

## CAST Use Case

Security review (Cyber Team)

## Target Users

Security engineer, Application security reviewer

## Complexity

Advanced

## Tags

security, access-control, authorization, api-endpoints, idor

## Status

Community submission — tested on two Java applications only (WebGoat, Shopizer). Not tested: Highlight and Gatekeeper, other languages, applications with many security rules enabled. Results are leads for a reviewer, not confirmed vulnerabilities, unless the assistant could also read the source code.

## Pre-requisites

- CAST Imaging instance with MCP server enabled
- AI IDE / coding assistant with MCP support (Claude Code, GitHub Copilot, Cursor, Gemini Code Assist…)
- A CAST Imaging MCP connection available in the session (any server name/shape — see Step 0 of the workflow)
- Best results when the application's source code is open on the same machine; without it, expect no line numbers and no CONFIRMED findings

## Package Contents

Each tool's adapter is self-contained — it carries the full workflow
directly, with nothing outside its own folder to fetch. Copying just one
of these folders into your project (or pointing an install prompt at this
skill's folder) is a complete install for that tool.

| Path | Description |
|------|-------------|
| `skills/broken-access-control-review.md` | Canonical copy of the workflow — for reading, editing, or pasting directly into any chat with CAST Imaging MCP access |
| `.claude/` | Claude Code adapter — self-contained, copy into your project root |
| `.github/` | GitHub Copilot adapter — self-contained, copy into your project root |
| `.cursor/` | Cursor adapter — self-contained, copy into your project root |
| `.gemini/` | Gemini Code Assist adapter — self-contained, copy into your project root |
| `.kiro/` | Kiro adapter — self-contained, copy into your project root |

Each adapter's own copy of the workflow is kept in sync with
`skills/broken-access-control-review.md` by hand — there's no shared generator for this skill, so
update all six copies together when the workflow changes.

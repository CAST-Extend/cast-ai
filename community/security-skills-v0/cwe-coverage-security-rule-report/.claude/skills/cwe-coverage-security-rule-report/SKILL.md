---
name: cwe-coverage-security-rule-report
description: This skill should be used when the user wants a report of which CWE-mapped security rules CAST Imaging checks for an application, which have violations and where, which security areas have no coverage, and what to fix first. Triggers on phrases like "CWE coverage report for X", "what security rules does CAST check on X", "security rule report", or any variant asking for a rule/CWE-coverage summary.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/cwe-coverage-security-rule-report.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — CWE Coverage and Security Rule Report

Objective: for a CAST Imaging application, report which CWE-mapped security rules CAST checks, which have violations and where, and what to fix first.

## Inputs

- `APP_NAME` — the application name in CAST Imaging (example: Shopizer-Backend). If the user's request doesn't name it, ask before proceeding.

## Workflow

### Step 0 — Find your CAST Imaging MCP connection

Before anything else, find whichever CAST Imaging MCP connection is actually
available in this session — different users register it under different
server names and different tool shapes, so do not assume one fixed set of
tool names.

Look for tools whose names suggest a CAST Imaging connection (typically
containing "imaging" in some form, case-insensitive). You'll find one of two
shapes:

- **Shape A — one named tool per operation.** Tools such as `find_objects`,
  `list_insights`, `insight_occurrences` each exist as their own callable
  tool.
- **Shape B — a single dispatcher tool**, commonly paired with a
  schema-lookup tool. If you find this shape, call the schema-lookup tool
  first to confirm exact parameter names before using it.

Every step below names an **operation** (e.g. "run `list_insights`") rather
than a fixed tool name — resolve it against whichever shape you found here.
A Text2Graph operation (`list_insights`, `insight_occurrences`,
`find_objects`) must go through the Text2Graph side of the connection, not
the structural side; if a call is rejected, use that side's syntax/schema
tool and retry once with corrected parameters.

**Failure (no matching tools found, or every operation errors as
unreachable):** stop and tell the user the CAST Imaging MCP server is not
configured for this session, and point them to CAST's MCP setup guide
(https://doc.castsoftware.com/mcp-server/windows/). Do not fall back to
guessing or to local code search as a substitute for Imaging data.

Step 1 — List every quality rule that is mapped to a CWE (use `list_insights` with a CWE filter: it returns the CWE numbers and violation counts), with its CWE number, whether it counts toward the Security characteristic of ISO 5055, and its violation count. Keep security rules apart from maintainability or performance rules. Do not retry an ISO 5055 call that errors, and do not call the unfiltered `quality_insights` function (its reply is very large).
Step 2 — For each security rule that has violations, list the affected objects (`insight_occurrences`). Give file and line where the graph has them; write "no location" where it does not (common: the graph often has no line numbers, or the hit sits on a package node).
Step 3 — Libraries with known CVEs: report the number of CVE ids and the libraries flagged in the packages view, and say if they disagree (the graph may hold no CVE rows while the packages view flags libraries, or the reverse).
Step 4 — State which common security areas (injection, authentication, access control, cryptography, sensitive data) have no rule with violations in this application, so the reader knows what is not covered. A rule with no violations is not shown by the functions: say "no hits", not "no rule".
Step 5 — For the top 5 security CWEs by violation count, give a one-line fix suggestion (HEURISTIC).

## Output

table CWE | rule | security or not | violations | top locations; CVE summary; fix suggestions; the list of areas without hits.

## Rules

Read-only. Never print a secret value. Label every finding STRUCTURAL (from the graph) or HEURISTIC. "No violations" means "no hits by these rules", not "secure".

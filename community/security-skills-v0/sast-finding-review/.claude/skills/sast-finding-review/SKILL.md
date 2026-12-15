---
name: sast-finding-review
description: This skill should be used when the user has a SAST finding (rule, CWE, severity, file, line, message) for a CAST Imaging application and wants to know whether it is real, a false positive, or needs manual review. Triggers on phrases like "triage this SAST finding", "is this a false positive", "review this vulnerability finding", or any variant asking to confirm or dismiss a specific static-analysis hit.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/sast-finding-review.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — SAST Finding Review (Real or False Positive)

Objective: for a CAST Imaging application, decide whether the SAST finding FINDING in application APP_NAME is REAL, a FALSE POSITIVE, or NEEDS MANUAL REVIEW, with evidence.

## Inputs

- `APP_NAME` — the application name in CAST Imaging (example: Shopizer-Backend).
- `FINDING` — one finding from the user's SAST tool: rule, CWE, severity, file path, line, message (example: java-sql-injection, CWE-89, high, src/main/java/com/acme/UserDao.java, 112, "user input concatenated into SQL").

If the user's request doesn't give both, ask before proceeding. If no finding is given, ask for it and stop.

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

Step 1 — Find the flagged file in the graph and the method or class that covers the line. If the graph has no line numbers, map by class or method name and say so. If the file is not in the analysed application: for a test file (path contains src/test, /test/ or a name ending in Test, IT or Spec) the verdict is LIKELY FALSE POSITIVE (test code: confirm it is not shipped); for anything else it is NEEDS MANUAL REVIEW.
Step 2 — Check whether CAST reports the same weakness (same CWE) on the same object or its class (`list_insights` with a CWE filter, then `insight_occurrences`).
Step 3 — Check reachability: callers up to two levels, and the API endpoints or transactions that reach it. Separate test code, code with callers but no known entry point, and code with no callers. Zero callers alone never means false positive (a framework may call it); on an implementation class also look at the interface it implements, because the graph often records callers there.
Step 4 — If the source can be read, read the code: where the flagged value comes from, whether it is validated, encoded or parameterised before the sink, and whether the sink is what the rule says.
Step 5 — Verdict. REAL or FALSE POSITIVE only after reading the code. Without a code read use LIKELY REAL, LIKELY FALSE POSITIVE or NEEDS MANUAL REVIEW. Use LIKELY REAL when CAST flags the same CWE on the same object. When unsure, NEEDS MANUAL REVIEW.
Step 6 — For a false positive or likely false positive, draft a justification text for an exclusion request. Do not submit it.

## Output

verdict, confidence and a one-paragraph reason; then location, CAST corroboration, reachability, code evidence (line numbers only), and what a reviewer must still check.

## Rules

Read-only. Never print a secret or personal value. Label evidence CONFIRMED, STRUCTURAL or HEURISTIC. The graph shows possible paths, not tainted data.

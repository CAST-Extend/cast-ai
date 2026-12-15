---
name: token-handling-review
description: This skill should be used when the user wants to map where tokens (JWT, session, API key, CSRF) are created, verified and used in a CAST Imaging application, and find leads for token-tampering risk. Triggers on phrases like "token handling review", "JWT review of X", "is X vulnerable to token tampering", or any variant asking about token/session security.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/token-handling-review.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — Token Handling Review (Tampering Risk)

Objective: for a CAST Imaging application, map where tokens (JWT, session, API key, CSRF) are created, verified and used, and find leads for token tampering. Imaging shows structure, not behaviour: it cannot show whether a modified or expired token is accepted. Say this at the top of the report.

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

Step 1 — Find token libraries and token-related configuration keys (names only, never values). Libraries such as jjwt and their calls are often missing from the graph: if none is seen, say that absence is not proof, and check the dependency file if the source is open.
Step 2 — List the code that creates tokens, the code that verifies or parses them, and the code that reads them from a request, by name. Add key or secret fields and any algorithm, key-id or expiry names.
Step 3 — For the 3 to 5 most important verification methods, trace their callers upward until you reach API endpoints, filters or interceptors (caller tree). Label each entry point found: "verification reachable (STRUCTURAL)" or "not seen in graph: may be in a filter, check the code". Never write "unvalidated".
Step 4 — Find the security configuration and filters (security config classes, authentication filters, interceptors). The graph links to them but not to what they configure (csrf, permitAll, no-op password encoder): write "confirm in code", or read the source if it is open.
Step 5 — Flag tokens or secrets built with a weak random generator (java.util.Random, not SecureRandom; check the full class name) and security rule violations on this code (`list_insights` with name filters token, jwt, session, crypto, random, authentication; do not use the category summary or `quality_insights`).
Step 6 — If the source can be read, check: signature verified (not only decoded), "none" algorithm rejected, algorithm pinned, secret not hardcoded, expiry and issuer checked.

## Output

token inventory; verification reachability per entry point; filter and configuration chain; ranked leads; the checks that still need a code review.

## Rules

Read-only. Never print a key, secret or token (at most 2 characters then ****). Never write "vulnerable" from the graph alone: write "candidate, needs code confirmation". Label findings CONFIRMED, STRUCTURAL or HEURISTIC. An empty result is not proof of absence.

---
name: broken-access-control-review
description: This skill should be used when the user wants to review a CAST Imaging application's API endpoints for missing or weak authorization checks, including IDOR risk. Triggers on phrases like "access control review of X", "which endpoints have no auth check", "IDOR review", or any variant asking about broken access control / authorization gaps.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/broken-access-control-review.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — Broken Access Control Review

Objective: for a CAST Imaging application, list the API endpoints, show which have a visible permission check, and rank those without one by the data they reach.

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

Step 1 — Count the exposed API endpoints by HTTP verb (the endpoint objects, not only transactions: transactions undercount; `find_objects` with concept_filter 'Exposed Web Services' and aggregate_by type gives the counts per verb). Note which look public by design (login, register, health, static pages).
Step 2 — List method-level permission checks: annotations (match the exact annotation name: PreAuthorize, PostAuthorize, Secured, RolesAllowed, Authorized; a text search for "Secured" also matches words like "Insecure") and calls to permission-check methods. Separate "is logged in" checks from role, privilege or ownership checks. A class-level annotation covers all methods of the class. A check inside a private helper looks like "no check visible".
Step 3 — Find the security configuration (security config classes, filters). If the source is readable, list the URL rules (open, authenticated, role) from the file: "*" matches one path segment, "**" any depth, and a version wildcard such as /api/v*/ matches any version; check each rule against real endpoint names. If not readable, say "rules not visible: confirm in code" and never call an endpoint covered or open from the graph alone.
Step 4 — Take the 10 most important endpoints without a visible check (writes first: POST, PUT, DELETE, PATCH; then endpoints with an id in the path; then names with admin, user, customer, order, payment, cache) and for each show the handler, the data it reaches and whether it writes. Data reached is often generic (every endpoint reaches the same tracking table, or only "JPA entity operation"): judge sensitivity from the path and handler names too. Endpoints with an id in the path are candidates for access to other users' records (IDOR).
Step 5 — If the source is readable, read the top 5: is authorization enforced on the server, and is ownership checked against the logged-in user and not an id taken from the request?

## Output

counts (endpoints, with a check, no check visible, public by design); table of the top leads with verb, handler, data reached and label; questions for the application owner (which endpoints are public by design, which URL rules or gateway apply, is ownership checked in the service layer).

## Rules

Read-only. Never print a secret or personal value. "No check visible" means none in the graph, never "no check". Label findings CONFIRMED, STRUCTURAL or HEURISTIC. The graph has no call order and no URL-rule text, so it cannot show checks that run too late, cover every path, or restrict users to their own records.

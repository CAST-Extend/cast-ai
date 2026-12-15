---
name: database-usage-security-review
description: This skill should be used when the user asks how a CAST Imaging application uses its database and whether that access is risky — unparameterised queries, web code reaching tables directly, SQL built by string concatenation. Triggers on phrases like "database security review of X", "is X vulnerable to SQL injection", "how does X access the database", or any variant asking about data-access risk.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/database-usage-security-review.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — Database Usage Security Review

Objective: for a CAST Imaging application, review how the code uses the database and flag risky access.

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

Step 1 — List the tables (or JPA entities) and rank the top 10 by how much sensitive data they hold (users, customers, accounts, passwords, payments, orders) and by how many code objects use them. On JPA applications tables may show only as entities or as "Missing Table" objects; then use the entities and the repository classes and say the table-level view is not available.
Step 2 — For each of those, list the code that reads, writes or deletes it (say "access type not separable" where the links do not say) and the layer of each accessor (web or API, service, repository or data access). When the layer value is empty, judge from the package or class name (controller, service, repository, dao).
Step 3 — Flag risky access: web or API code that reaches a table directly without a service or data-access layer; sensitive tables written from many different places; and code that builds SQL or queries by joining strings. For the last, look at callers of the JDBC Statement methods (createStatement, executeQuery with a string) and, if the source is open, search for query strings built with + (ORDER BY and WHERE clauses built from request values).
Step 4 — List rule violations about SQL injection, unparameterised queries, missing transactions or connection handling (`list_insights` with name filters such as sql, injection, transaction, then `insight_occurrences` for the objects; `quality_insights` has no filter). If an ISO 5055 call errors, do not retry it.
Step 5 — Show the top 5 leads with the evidence behind each one and whether an API endpoint reaches them.

## Output

ranked table of sensitive tables with who accesses them and from which layer; risky access leads, each labelled; what a reviewer should read in the code first.

## Rules

Read-only. Never print a secret or personal value (at most 2 characters then ****). Label every finding CONFIRMED (code read), STRUCTURAL (graph evidence) or HEURISTIC (name or pattern guess). Injection leads stay HEURISTIC until the code shows the value comes from user input. An empty or capped result is not proof of absence.

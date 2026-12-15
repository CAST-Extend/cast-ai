---
name: gdpr-personal-data-exposure-review
description: This skill should be used when the user asks for a GDPR or personal-data exposure review of a CAST Imaging application — where personal data is stored, processed, logged or exposed, and what the GDPR risks are. Triggers on phrases like "GDPR review of X", "where is personal data exposed in X", "personal data risk for X", or any variant asking about privacy/GDPR exposure of an application.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/gdpr-personal-data-exposure-review.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — GDPR Personal Data Exposure Review

Objective: for a CAST Imaging application, find where personal data is stored, processed, logged and exposed, and list the possible GDPR risks with evidence.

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

Step 1 — Find the personal data: tables, columns, entities and fields that hold names, emails, addresses, phone numbers, birth dates, passwords, payment or health data. Use the application's sensitivity or GDPR marking (a property named GDPR on columns) if it has one; otherwise use names and say so. Keep the 10 most important tables or entities.
Step 2 — For those, list the code that reads or writes them and the API endpoints or transactions that reach them. On JPA applications tables may show only as entities, or as "Missing Table" objects with no columns: then work from the entities and their repositories, and read the entity classes in the source if it is open.
Step 3 — Look for exposure: endpoints that return or accept personal data, log statements that write a user, customer or principal name or other personal data (read the source if open), and calls that send data outside the application (HTTP, mail, files).
Step 4 — Look for erasure: code that deletes or anonymises each kind of personal data. If none is visible say "not seen", not "missing": deletes through a repository or framework are often invisible in the graph, so check the source if it is open.
Step 5 — List rule violations on these objects (security, logging, encryption) using `list_insights` with a name or CWE filter and `insight_occurrences` for the affected objects (`quality_insights` has no filter: do not use it). If an ISO 5055 call errors, do not retry it.

## Output

(1) table of personal data: what, where, label. (2) exposure map: data, code, endpoint. (3) risks ranked by how much data and how many entry points are involved. (4) what you could not check.

## Rules

Read-only. Never print a personal or secret value (at most 2 characters then ****). Label every finding CONFIRMED, STRUCTURAL or HEURISTIC. An empty or capped result is not proof of absence: say what you tried.

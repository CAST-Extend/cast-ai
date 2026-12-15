---
name: hardcoded-credentials-scan
description: This skill should be used when the user wants to find passwords, keys or secrets that may be hardcoded in a CAST Imaging application's code or configuration. Triggers on phrases like "hardcoded credentials scan", "find secrets in X", "are there hardcoded passwords in X", or any variant asking about hardcoded-secret risk.
---

<!-- Contributor note: this file is self-contained by design — no link out
     to a shared skills/ file — so copying just this .claude/ folder is a
     complete install with nothing else to fetch. The canonical copy of
     this content lives at ../../../skills/hardcoded-credentials-scan.md in this skill's
     folder; keep both in sync by hand when the workflow changes. -->

# CAST Imaging — Hardcoded Credentials Scan

Objective: for a CAST Imaging application, find passwords, keys and secrets that may be hardcoded in code or configuration, and say which code uses them. Imaging shows names and locations, never values, so findings are leads until the source is checked.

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

Step 1 — List rule violations about hardcoded or unsecured credentials (`list_insights` with name filters such as hardcoded, password, credential, unsecured, then `insight_occurrences`). Imaging usually has no rule named for credentials; the closest is "Use of an unsecured data string", which flags names, not values: keep only fields and configuration keys, drop the rest as noise and say how many.
Step 2 — List fields and constants whose names look like credentials (password, secret, api key, private key, client secret, connection string, key store) and configuration keys with such names. Ignore labels and setting names that only look like credentials: names ending in LABEL, TEXT or PATTERN, names starting with KEY_, EMAIL_, MSG_ or PARAM_, and constants that hold only the name of a setting (for example KEY_GOOGLE_API_KEY holds the text google_api_key). Report them apart as "setting names, not secrets". Properties-file keys are often not visible in the graph: say so and use the source if it is open.
Step 3 — For the 5 most likely candidates (a credential word in the name; constants, fields and configuration keys alike, including lowercase ones such as secret, jwt.secret or db.password; not setting names) show which code uses them and which endpoints or transactions that code serves.
Step 4 — If the source files are open locally, check each candidate for a real non-empty value that is not a placeholder, and not computed at run time (random generator, environment variable), without printing it: use only count (-c), file-list (-l) or only-matching (-o) searches with a pattern that stops before the value, never a search that prints the whole line. Report counts and file:line only.
Step 5 — Say what each credential probably gives access to (database, mail server, cloud, token signing) from its name and context.

## Output

table type | name | location (file:line from the source if the graph has none) | where found | label; usage of the top 5; rotation priority; what you could not check (file types Imaging does not index, values you could not see).

## Rules

Read-only. NEVER print, quote or log any part of a secret value; give name and location only. Without reading the source, nothing is CONFIRMED: label findings STRUCTURAL (a rule hit or a named object exists) or HEURISTIC (name only). An empty result is not proof that no secret exists.

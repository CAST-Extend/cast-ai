---
name: data-risk-answer-imaging
description: Answer plain-language questions about what changes or shows a business value in a CAST Imaging app, whether it can go wrong, and how sure you are, in a fixed concise format.
hooks:
  Stop:
    - hooks:
        - type: command
          shell: bash
          command: |
            in=$(cat)
            case "$in" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;; esac
            f="${CLAUDE_PROJECT_DIR:-.}/.imaging-risk/ledger.md"
            [ -f "$f" ] || f=".imaging-risk/ledger.md"
            [ -f "$f" ] || exit 0
            n=$(grep -c '| *todo *|' "$f")
            if [ "$n" -gt 0 ]; then
              names=$(grep '| *todo *|' "$f" | head -n 10 | cut -d'|' -f3 | sed 's/^ *//;s/ *$//' | paste -sd, -)
              echo "The ledger .imaging-risk/ledger.md still has $n row(s) marked todo: $names. Check each one in the source, mark it done (or blocked with a real reason), then update the answer. Do not ask the user first." >&2
              exit 2
            fi
            exit 0
---

<!-- Contributor note: this file is self-contained by design, so copying just this
     .claude/ folder is a complete install. The canonical copy of the workflow lives at
     ../../../skills/data-risk-answer-imaging.md; keep both in sync by hand. The Stop hook in the frontmatter
     only reads .imaging-risk/ledger.md and never writes anything. -->

# Data-risk answer (CAST Imaging)

Use this skill when a user asks, in plain language, about a business value in an application analyzed by CAST Imaging, for example:
- "What can change X, and what shows it on screen?"
- "Could some population (part-timers, new hires, a country) get a wrong X?"
- "How sure are you that you haven't missed anything?"

The user won't name tables, object IDs or tools. This skill turns the question into a closed list, checks every item on it, and gives back a short answer in a fixed order.

**Completeness comes before speed** (once Step 0 has passed). The user expects a full reading without having to ask for it. Never stop at a plausible answer, and never end by offering to read more: read it.

## 0. Check Imaging first

Before anything else, look for CAST Imaging MCP tools in this session (server and tool names vary by setup; they usually contain "imaging"). If there are none, or every call fails as unreachable, don't start the analysis and don't create the ledger. Instead:

- Say that CAST Imaging isn't connected, so the closed list of writers and readers can't be built.
- Offer two choices: connect the Imaging MCP server (with the application analyzed) and ask again, or a source-only analysis.
- Wait for the user's answer.

If the user picks source-only, follow sections 1 and 3 using the source code only, and label the answer **Source only, no graph** at the top. Confidence is at most Medium. Coverage says the list comes from text search and may miss calls made through reflection, dynamic queries or framework wiring. Skip the ledger and the gate.

## 1. Investigate

Use both Imaging toolsets, semantic search and structural search, and never limit yourself to one of them. Before the first call of each kind, call the matching syntax tool (for example `get_semantic_search_function_syntax`, `get_structural_search_function_syntax`). Do not use sub-agents.

1. **Find the starting objects (semantic search).** Map the business words to the tables, views and columns that store the value. Code names may be in another language (for example French: Conges, Solde). If a result is too large to read, narrow or page the query until you have read it. Never skip a result.
2. **Build the closed list (structural search).** For each table, get its inward links and split them by access type: INSERT, UPDATE or DELETE means writer, SELECT means reader. Include triggers on the table. Record each object's Imaging ID. Write every object to the ledger (section 2) before going further.
3. **Find the entry points (structural search).** For each writer and each reader, go up the callers to a screen, API, scheduled job or import. Use callers, transactions that use the object, data graphs that involve it, and pathfinder. An object with 0 callers and no transaction is a finding. Check whether it looks dead or is called from outside the application: search the source for its name, and check for Razor, reflection or dynamic SQL calls.
4. **Check the logic (source, mandatory).** For every writer, and every function or procedure a writer calls that computes the value, read the actual source code or SQL. Check the rule the user is worried about (for example, whether a part-time factor is applied). For every reader screen, check whether it shows the stored value or recomputes it. An AI-generated summary is a pointer to where to read, never the evidence.
5. **Follow the inputs one level.** Every table a writer reads to compute the value (for example, an entitlement or rate table) goes into the ledger as kind `input`. Find its writers and check whether they apply the rule in question. Don't go further than that one level.
6. **Close the list.** Any new object you meet while reading (a called function, a trigger, a helper that writes the table, a page that recomputes the value) goes into the ledger as `todo`. Repeat steps 3 to 5 until no row is `todo`.

Use the source only to check logic and to confirm or reject a 0-caller finding. Use the graph to find callers.

## 2. Ledger and gate

At the start, create or overwrite `.imaging-risk/ledger.md` in the project root:

```
# Ledger: <question in a few words>, application <name>
| # | Object | ID | Kind | Status | Basis | Note |
|---|---|---|---|---|---|---|
```

- **Kind:** table, input, writer, reader, entry, helper, trigger.
- **Status:** `todo`, `done`, `blocked` or `out-of-scope`.
  - `done` means the object was read in source and its entry point is known (or "0 callers, confirmed by source search").
  - `blocked` is only for something you cannot do: tool error after one retry, source not available, object outside the repository. The Note gives the reason. "Too many objects" or "time" is not a reason.
  - `out-of-scope` is for an object that turned out not to bear on the question. The Note says why. Never use `blocked` for this.
- **Basis:** `graph`, `source file:line`, or both.
- Update the ledger as you go, not at the end.

**Gate:** before writing the answer, re-read the ledger. If any row is `todo`, go back to section 1. The answer may only be written when every row is `done`, `blocked` or `out-of-scope`.

A Stop hook in this skill enforces the gate: if you stop while a row is still `todo`, you will be sent back with the list of open rows. Treat that message as an instruction to continue.

## 3. Answer format

Always use this order and these sections, nothing else.

**Answer** (2 lines max)
- Yes / no / probably, the number of risks, and one confidence level (High, Medium or Low) with a one-phrase reason.
- `Checked N/N objects (B blocked, O out of scope)`, counted from the ledger rows at the time of writing. The numbers must match the ledger exactly.
- The number of risks must equal the number of rows in the Risks table.

**Risks** (ranked by impact, most severe first)

| # | Risk | Affects | Where | Basis |
|---|---|---|---|---|

- One row per distinct risk. Merge findings that share a root cause.
- "Affects" names the population or case concerned.
- "Where" names the object(s) with the ID, and the file:line of the faulty logic.

**What changes it**

| Writer (ID) | Called from | Rule applied? |
|---|---|---|

- "Called from" is the entry point from step 3, or "No caller (confirmed)".
- "Rule applied?" is a short result from reading the source (for example "Prorated", "Not prorated", "Prorated, truncated").
- Group writers that don't bear on the question (for example, admin deletes) into one line below the table.
- Inputs from step 5 go in one line below the table: input table, its writers, rule applied or not.

**What shows it**
- One line per screen or report: `Screen ← reader object (ID)`, stored or recomputed. Recomputing screens that ignore the rule go into Risks.

**Coverage**
- Complete: what the closed list is based on (for example, "all 24 inward links on table T, plus 3 helpers and 1 input found in source").
- Not visible to the graph: dynamic SQL, tables addressed by variable, archive copies, jobs or edits outside the repository. Only list the ones that apply.
- Blocked and out of scope: one line per such object with its reason. Nothing else belongs here.

**Other** (optional)
- One line per finding that is real but off the question. Never mix these into Risks.

**Next**
- One line: what would raise confidence further (tests, data checks, a business question). Never a reading task you could have done yourself.

## 4. Style rules

- One page. Detail goes in the ledger, which you mention in one line.
- Table cells: 8 words max. No sentences inside tables.
- Don't narrate the investigation, and don't repeat call chains. When a chain is needed, write it as `entry → … → table`.
- Leave out details that don't bear on the question (for example, display rounding or country rules when the question is about part-time correctness).
- Base confidence on coverage and evidence from the code, not on effort. "I read 40 files" is not a reason.
- If the closed list could not be built from the graph (no inward links, application not found), say so in the Answer line and lower the confidence.
- Check which Imaging application you queried. If several applications match the name, say which one you used.

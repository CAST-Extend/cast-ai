# CAST Imaging MCP — query playbook for Blueprint

This guide refers to Imaging tools by **function name only** (`stats`, `transactions`, …). It never assumes what the user called their Imaging connection; step 0 finds it. Replace `<APP>` with the Imaging application name exactly as `all_applications` returns it (e.g. `shopizer-3_2_7_1`; in Cypher it goes in backticks). Large results may be saved to a file (a `full_data_file` path in the result's metadata) or exposed through a `download_url`, and neither is always reachable from the shell. If it is not, page through the call (`page`, `limit`, `preview_limit`) instead. Parse saved files with PowerShell `ConvertFrom-Json` or Node (Python may not be installed on the user's Windows machine).

## 0. Connect to CAST Imaging (do this first)
1. **Find the connection by its tool names, not by the connection's name.** Whatever the server is called, its tools end the same way: `…__run_structural_search_function`, `…__get_structural_search_function_syntax`, `…__run_semantic_search_function`, `…__get_semantic_search_function_syntax`, `…__run_text2graph_function`, `…__get_text2graph_function_syntax`, `…__gateway_health`. Look for those suffixes in the available tools, including deferred ones (ToolSearch with a query such as `run_structural_search_function`).
2. **Several connections match?** Ask the user which one to use, unless the prompt already names it ("…using my `Imaging` connection"); then use that one without asking.
3. **None matches?** Stop and tell the user that CAST Imaging is not connected. Do not continue with invented data.
4. **Load the schemas** of the tools you will use in one ToolSearch call, then call `gateway_health` once. If the semantic domain reports healthy but its calls fail (for example "Unsupported GraphRAG embedding provider"), treat semantic search as **unavailable**: do not retry, and use the fallbacks in this guide (structural calls, text2graph Cypher, and the source code itself).
5. **Pass the full tool names** (including the connection prefix you found) to any helper agent that builds a separate section, since helpers do not share your discovery.
6. **Discover the enabled functions.** Call `get_structural_search_function_syntax` with no argument once. A function that is listed in this guide but is not in that list, or that answers "not enabled", is not available on this server: use the listed alternative.

## Contents
0. Connect to CAST Imaging
1. Discovery (Executive Summary)
2. Showcase domain (Spec, Rules, Stories)
3. Diagrams
4. Technical Debt
5. Customer Context / Plan inputs
6. Text2Graph schema notes

## 1. Discovery
| Need | Call |
|---|---|
| App list | structural `all_applications` (or `my_applications` for the current user's apps). `applications` was renamed and may be reported as "not enabled" |
| Size, tech, tags, element types | structural `stats {application}` — `custom_tags` often contains business-domain tags |
| Who calls whom | structural `applications_dependencies` |
| Layers | structural `architectural_graph {application, level:"layer"}` |
| Transactions | structural `transactions {application, filters?}` (paginated; `fullSize` = objects reached) and `applications_transactions` for counts |
| Quality summary | structural `applications_quality_insights` (counts per app) |
| Detail | `quality_insights {application, page?}`: there is **no `nature` argument**. One table comes back with every nature (`cve`, `cloud-detection-patterns`, `green-detection-patterns`, `structural-flaws`, `iso-5055`), each row tagged with its nature and ordered by object count. Use `quality_insight_violations` for locations. For a CVE-only portfolio count use `applications_quality_insights {insights:"cve"}`. Watch for: (a) the same rule can appear twice in the table, so de-duplicate by rule id before counting; (b) CVE rows are listed by CVE id and carry no `nbObjects`; (c) `quality_insights` may say ISO-5055 "could not be queried" and `applications_quality_insights` "No ISO-5055 insights found" even though the graph holds ISO-5055 findings (insight type `Detection Pattern` on `MANIFESTS`): count those from the graph and say which source you used |
| Modernization advisors | `advisors` is not enabled on every server. If it is not in the function list from step 0, skip it and derive cloud and container findings from `quality_insights` (`cloud-detection-patterns` rows) |

## 2. Showcase domain
- Endpoints: `transactions {application, filters:"name:contains:<word>"}`
- Tables and columns: `application_database_explorer {application, table_name}`
- AI summary of a transaction: `transaction_details {application, transaction_id, focus:"summary"}` (lead only — can be wrong; it can also fail with a fetch error when no summary exists, so do not depend on it)
- Key objects in a transaction: `transaction_details {application, transaction_id, focus:"complexity_graph", focus_size:25}`
- Source of an object: `object_details {focus:"code"}` returns a snippet only when Imaging holds one, and often returns metadata only. When there is no snippet, read the source from the local checkout (the `filepath` in the result maps to it) and label what you conclude Inferred.
- Code and object purposes: semantic `get_relevant_code_context {application, query, scope:"documents", limit:10-15}` — returns source excerpts; this is where rules and defects are found
- Business entities: semantic `get_entity_types`, `get_entities_by_type {entity_type:"BUSINESS_RULE"}` (may not exist — then derive rules from code)
- Front-end callers: structural `objects {application:<front end>, filters:"type:contains:HttpRequest"}` — compare against backend endpoints to find endpoints with no caller

## 3. Diagrams
**Cross-domain coupling** (domain map):
```cypher
WITH [<leaf domain tag names>] AS doms
MATCH (a:`<APP>`)-[:TAGGED_WITH]->(ta:Tag) WHERE ta.Name IN doms AND (a:Object OR a:SubObject OR a:TableInfo) AND NOT a:Deleted
MATCH (a)-[r]->(b:`<APP>`)-[:TAGGED_WITH]->(tb:Tag)
WHERE tb.Name IN doms AND tb <> ta AND (b:Object OR b:SubObject OR b:TableInfo) AND NOT b:Deleted
  AND type(r) IN ['CALL','USE','INHERIT','IMPLEMENT','SELECT','INSERT','UPDATE','DELETE','RELY_ON','REFER','ACCESS']
RETURN ta.Name AS src, tb.Name AS dst, count(*) AS links, count(DISTINCT a) AS srcObjs ORDER BY links DESC
```
Tags are hierarchical (parent + leaf with identical counts) — pick leaf tags only. Treat pairs with ≥100 links each way as two-way coupling.

**Data ownership (CRUD by domain)**:
```cypher
MATCH (a:`<APP>`)-[:TAGGED_WITH]->(ta:Tag) WHERE ta.Name IN [<doms>] AND (a:Object OR a:SubObject) AND NOT a:Deleted
MATCH (a)-[r]->(t:`<APP>`:Object) WHERE t.Type = 'PostgreSQL Table' AND NOT t:Deleted AND type(r) IN ['SELECT','INSERT','UPDATE','DELETE','USE']
RETURN ta.Name AS domain, t.Name AS tbl, type(r) AS op, count(*) AS n
```
Only direct SQL/JPQL — ORM entity saves are invisible. Tables written by >1 domain are the service-split blockers.

**Blast radius** of a method:
```cypher
MATCH (m:`<APP>`:SubObject) WHERE NOT m:Deleted AND m.Name = '<method>'
MATCH (m)-[r:IS_IN_TRANSACTION]->(t:Transaction) WHERE r.EndDate IS NULL AND NOT t:Deleted
RETURN m.FullName, t.Name
```
and callers by hop: `MATCH p=(c)-[:CALL*1..4]->(m) … WITH c, min(length(p)) AS hops` grouped by domain tag.

**Enum values** (e.g. order status): match object `Name='OrderStatus'`, `Type CONTAINS 'Enum'`, related `Java Enum Item`.

**Lifecycle candidates** — status-like enums with values and usage:
```cypher
MATCH (e:`<APP>`) WHERE (e:Object OR e:SubObject) AND NOT e:Deleted AND e.Type CONTAINS 'Enum' AND NOT e.Type CONTAINS 'Item'
  AND (e.Name ENDS WITH 'Status' OR e.Name ENDS WITH 'State' OR e.Name ENDS WITH 'Type')
OPTIONAL MATCH (i:`<APP>`)-[:BELONG_TO]->(e) WHERE i.Type = 'Java Enum Item'
WITH e, collect(DISTINCT i.Name) AS items
OPTIONAL MATCH (u:`<APP>`)-[r]->(e) WHERE type(r) IN ['USE','RELY_ON','REFER','ACCESS']
RETURN e.Name, items, count(DISTINCT u) AS users ORDER BY users DESC
```
Then find transitions with semantic search on the methods that set the status (look for "next step" logic like `nextTransaction`). Entities without a status field (e.g. carts) can get a derived lifecycle from ownership/link columns — label it derived.

**Blast radius of a table**: table `IS_IN_TRANSACTION` for endpoints; direct accessors via SELECT/INSERT/UPDATE/DELETE, then `(c)-[:CALL*0..3]->(accessor)` with `min(length(p))+1` as the ring, grouped by domain tag. Several methods at once: `UNWIND [<full names>] AS fn MATCH (m {FullName: fn}) …`.

**Integrations**: structural `packages {application}` — version, license compliance, `SaferClosestVersion`, `UsingObjectCount`. It can return fewer packages than the graph holds (11 of 59 `Package` nodes on one tested app), so cross-check with the text2graph `list_packages` function or a Cypher count before quoting a total.

## 4. Technical Debt
Findings attach to objects via `MANIFESTS`:
```cypher
MATCH (o:`<APP>`)-[:TAGGED_WITH]->(t:Tag) WHERE t.Name IN [<doms>] AND (o:Object OR o:SubObject OR o:TableInfo) AND NOT o:Deleted
MATCH (o)-[:MANIFESTS]->(i:Insight)
RETURN t.Name AS domain, i.Type AS insightType, count(*) AS occurrences, count(DISTINCT o) AS objects
```
`Insight.Type` values seen: `Detection Pattern` (ISO 5055), `Vulnerability` (CVE usage), `Green - Blocker`, `CloudReady - Blocker/Booster`, `Container - Blocker`, `Structural Flaw`. Normalize by domain size (findings per 100 tagged members) so the biggest domain doesn't win by default.

## 5. Customer Context / Plan inputs
Pre-fill from: stack (`stats`), DB engine (tables), exposure (public storefront + admin front end → "Both", suggested), compliance (payment code + card columns → PCI DSS, suggested), must-keep integrations (options = detected packages). Everything else is asked.

## 6. Text2Graph schema notes
- **Check for a purpose-built function before writing Cypher.** Call `run_text2graph_function {function_name:"list_functions"}` (about 70 functions, for example `list_insights`, `list_packages`, `list_tags`, `insight_occurrences`, `data_model`, `object_contexts`, `transaction_composition`, `find_objects`, `object_profile`, `column_accessors`). They are paginated and richer than ad-hoc Cypher. The Cypher in this guide is the fallback.
- Application label is the Imaging app name in backticks: `` `shopizer-3_2_7_1` ``.
- Business-domain tags (`TAGGED_WITH`) exist only if the application was tagged; a query that returns 0 rows may mean "no tags", not "no data". Check `list_tags` first, and if there are none, group by package, namespace or URL and label the grouping Inferred.
- Object scope guard: `(o:Object OR o:SubObject OR o:TableInfo) AND NOT o:Deleted`.
- Useful rels: `TAGGED_WITH` (object→Tag), `MANIFESTS` (object→Insight), `IS_IN_TRANSACTION` (object→Transaction, check `r.EndDate IS NULL`), `CALL`, `BELONG_TO`.
- Always pass `functions_considered`, `gap`, `query_intent` to `run_cypher_query`.

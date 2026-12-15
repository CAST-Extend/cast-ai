# Security Skills v0 — CAST Imaging (Community)

Seven skills for the Cyber Team profile, built on CAST Imaging MCP: GDPR
exposure, database/SQL-injection risk, CWE rule coverage, hardcoded
credentials, token handling, SAST finding triage, and broken access
control. Same self-contained, multi-tool pattern as
`official/impact-analysis-imaging` — see each skill's own folder.

## Why "v0"

This is a first pass, tested only lightly — structurally validated and
exercised against two Java apps (WebGoat, Shopizer), nothing else. The
goal isn't a finished or guaranteed tool; it's a working baseline to show
what's possible and give the community something concrete to build on.
Imaging shows structure, not runtime behavior or secret values, so every
output here is a lead for a human reviewer, not a confirmed finding.

Found a gap or a better approach? Contribute it back — see
[CONTRIBUTING.md](../../.github/CONTRIBUTING.md). That's the point of v0.

## Skills in this folder

| Skill | Focus |
|---|---|
| `gdpr-personal-data-exposure-review/` | Where personal data is stored, processed, logged, exposed |
| `database-usage-security-review/` | Risky database access, SQL injection leads |
| `cwe-coverage-security-rule-report/` | Which CWE-mapped security rules fire, and coverage gaps |
| `hardcoded-credentials-scan/` | Hardcoded passwords, keys, secrets |
| `token-handling-review/` | JWT/session/API-key/CSRF handling, tampering risk |
| `sast-finding-review/` | Triage a SAST finding as real / false positive / needs review |
| `broken-access-control-review/` | Endpoints with missing or weak auth checks, IDOR risk |

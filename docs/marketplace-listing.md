# Marketplace listing: ShipProof for Jira

Copy-paste source for the Atlassian Marketplace submission form
(https://marketplace.atlassian.com/manage/apps/create). The listed app is the separate copy
**ShipProof for Jira** (app id `b5aa33f2-eee7-4ca1-ad1d-2e58f3cc303c`, branch `marketplace`), so
the original app (`40a5ae25-…`) keeps its installation link for Codegeist judges.
Character limits are checked by `node docs/check-listing.mjs`.

## App name (≤ 60)
ShipProof for Jira

## Tagline (≤ 130)
Know why your CI tests failed and whether you can ship: failure triage and noise-free release readiness inside Jira.

## Summary (≤ 250)
ShipProof classifies every CI test failure as a product defect, broken test, environment problem or flaky test, links it to the right Jira bug, and scores each release on real product risk and on how far its test evidence can be trusted.

## More details (≤ 1000)
Every automation team starts the day the same way: the nightly run is red and someone spends an hour working out which failures are real bugs and which are broken locators, a dead environment or flaky tests. ShipProof does that triage in Jira.

One CI step sends Cucumber, JUnit or Playwright results. Deterministic, explainable rules cluster failures by error signature and classify each cluster. Repeated failures link to the same bug through a signature label, so five red nights make one bug, not five.

Each fix version gets a readiness score that counts only product risk, next to an evidence-confidence score: a release that is 100% green on flaky tests is not ready. Every deduction is listed with its issues.

The ShipProof Triage Agent in Rovo answers "Why did last night's run fail?" and "Can we ship 2.4.0?" from the same data, and read-only MCP tools bring it to IDE agents. ShipProof runs on Atlassian with no external backend and stores no personal data.

## Highlights (3 required: title ≤ 50, summary ≤ 220)

### 1. Triage every CI failure automatically
Rules built from real Selenium, Playwright, Cypress, RestAssured and Cucumber messages split failures into product defect, test maintenance, environment and flaky, and turn a cluster into a filled-in bug in one click.

Screenshot: triage board (24 failures → 6 clusters). Caption: Last night's 24 failures in 6 clusters, each with its rule, history and Jira bug.

### 2. Release readiness you can trust
Readiness counts only real product risk; evidence confidence says how much of the test evidence can be trusted. Every deduction is listed with its issues, and the report posts to Jira as a comment.

Screenshot: release readiness (82 / 100, 57 %, At risk). Caption: Readiness 82, but only 57 % of the evidence is trustworthy: At risk.

### 3. Ask in Rovo, or from your IDE
The ShipProof Triage Agent answers from grounded actions and asks before it writes. The same read-only actions are MCP tools, so Claude Code or Cursor can ask what is failing for an issue.

Screenshot: Rovo chat answering "Can we ship 2.4.0?". Caption: The agent's go/no-go answer, with every number taken from ShipProof.

## Release summary (≤ 80)
First release: CI failure triage, release readiness, Rovo agent and MCP tools

## Release notes (≤ 1000)
ShipProof 1.0: CI ingest from Cucumber JSON, JUnit XML and Playwright JSON via a one-line uploader; deterministic failure classification and clustering; signature-based bug dedupe and one-click bug or task creation; issue panel with scenario history; release readiness and evidence confidence per fix version with a Markdown report; ShipProof Triage Agent for Rovo; read-only MCP tools; demo workspace for evaluation.

## Links
- Privacy policy: https://github.com/praveen1210/shipproof/blob/main/PRIVACY.md
- End-user terms: https://github.com/praveen1210/shipproof/blob/main/TERMS.md (or Atlassian's standard end-user agreement)
- Documentation: https://github.com/praveen1210/shipproof#readme
- Support: praveenkumarrmuckpk@gmail.com, https://github.com/praveen1210/shipproof/issues
- Source: https://github.com/praveen1210/shipproof (MIT)

## Answers for Forge reviewers

### API scopes and why
| Scope | Why ShipProof needs it |
|---|---|
| `read:jira-work` | Read issues, fix versions, project permissions and changelogs to compute readiness and show test evidence, always as the viewing user. |
| `write:jira-work` | Only on explicit user action: create a bug or task from a failure cluster, link it to stories, post the readiness report as a comment, and create or remove the demo workspace's issues. |
| `read:jira-user` | Check the current user's permissions (Jira admin for settings, Browse project before returning stored test data). |
| `manage:jira-project` | Create and delete the demo workspace's fix version "2.4.0". |
| `storage:app` | Store test runs, failure clusters and settings in Forge storage (KVS and custom entities). |

### Remote hosts and data sent
None. ShipProof has no external backend and makes no egress calls; `forge eligibility` reports it eligible for Runs on Atlassian. The only inbound endpoint is a static Forge web trigger that accepts CI results authenticated by a hashed, rotatable token.

### Personal data
ShipProof stores no personal data (no account IDs, names or emails). Jira content is read at request time with the user's permissions and not copied, except issue keys. Test results are kept for 30 days by default (configurable) and the demo data is removable.

### How to evaluate
Install, then Jira settings → Apps → Manage apps → ShipProof settings → Load demo workspace into an empty Scrum project. Open the project's ShipProof page (Triage board, Release readiness), any demo story's ShipProof issue panel, and the ShipProof Triage Agent in Rovo. Full walkthrough: README "Try it in 3 minutes".

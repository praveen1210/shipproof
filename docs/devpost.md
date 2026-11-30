# Devpost submission: ShipProof

Copy-paste source for https://codegeist2026.devpost.com (deadline Dec 22 2026, 12:00 PM PT).
Category: **Apps for Software Teams**. Bonus write-ups: [bonus-writeups.md](bonus-writeups.md).
Architecture image: [architecture.png](architecture.png) (redraw with `python docs/make_architecture.py`).

## Tagline
Know why your CI tests failed and whether you can ship: failure triage and noise-free release readiness inside Jira.

## Inspiration
I'm a test automation engineer. Every morning starts the same way: the nightly run is red, and before anyone can say whether the release is in danger, someone spends an hour or two opening stack traces to sort real product bugs from broken locators, a dead staging environment and flaky tests. Dashboards show pass rates, and readiness tools look at Jira status and build results, but neither can tell a regression from a renamed button. A release can be 100 % green on tests nobody should trust, or red for reasons that have nothing to do with the product. ShipProof brings that morning triage into Jira and makes the go/no-go answer explainable.

## What it does
- **Ingest:** one CI step (Jenkins, Azure DevOps, GitHub Actions) sends Cucumber JSON, JUnit XML or Playwright JSON results. Tests map to Jira issues by `@PROJ-123` tags, names or JUnit properties.
- **Triage:** a deterministic rule engine normalises each error, computes a signature, clusters failures and classifies every cluster as 🐞 Product defect, 🔧 Test maintenance, 🌩 Environment, 🎲 Flaky or ❓ Unclassified, showing the rule that matched. Five nights of the same failure are one cluster and one bug: clusters link to Jira bugs through an `sp-sig-<hash>` label, and an untracked product cluster becomes an evidence-filled bug in one click. Anyone can reclassify a cluster, and future failures with that signature inherit it.
- **Evidence in the issue:** an issue panel shows each story's scenarios, their category, a 10-run history strip and the linked bugs, or "No test evidence".
- **Decide:** every fix version gets two scores. **Readiness** counts only real product risk (bugs, stories with product-defect failures, untracked defects, stories without evidence), and every deduction is listed with its issues. **Evidence confidence** says how much of the test evidence can be trusted: flaky, environment, maintenance, skipped and stale results don't count. In the demo, release 2.4.0 scores readiness 82 with 57 % confidence, so it is *At risk*; after the environment is fixed and the suite reruns, readiness is still 82 but confidence is 78 %, so it is *Ready*. The release didn't change; the trust in its evidence did. The report is Markdown and can be posted to Jira as a comment.
- **Ask:** the ShipProof Triage Agent in Rovo answers "Why did last night's run fail?", "Can we ship 2.4.0?" and "Which acceptance criteria of PROJ-20 have no tests?", drafts Gherkin for the gaps, and asks before creating a bug or posting a comment.
- **From the IDE:** the five read-only actions are exposed as MCP tools, so Claude Code or Cursor can ask what is failing for an issue.
- **Try it without CI:** "Load demo workspace" creates 8 stories, 2 bugs and fix version 2.4.0 on the judge's own site and pushes five nightly runs through the same queue that CI uses. Nothing on screen is hardcoded.

## How we built it
- **Forge only, Runs on Atlassian:** UI Kit (`jira:issuePanel`, `jira:projectPage`, `jira:adminPage`), a static web trigger for ingest, `@forge/events` async queue, KVS plus Custom Entities for storage, a scheduled purge, `rovo:agent` with 7 actions and `rovo:mcp` with the 5 read-only ones. No external backend, no egress, no Forge LLM: `forge eligibility` reports it eligible for Runs on Atlassian.
- **Deterministic core, AI on top:** code decides the classification and the scores; Rovo explains and drafts. The classifier has 33 ordered rules built from real Selenium, Playwright, Cypress, RestAssured, JUnit/TestNG, Jest and Cucumber messages.
- **One service layer** (`src/services/app.ts`) serves the UI, the Rovo actions and the MCP tools, so the three can't drift. Every call that returns stored test data first checks the user's Jira access.
- **Ingest pipeline:** the uploader posts results; the web trigger validates (zod, 200 KB limit), checks a hashed, rotatable token, stores the raw part and enqueues it in under 3 s; the consumer normalises, classifies, clusters, detects flaky tests and dedupes bugs with a JQL lookup. Re-uploading a build is idempotent.
- **Quality:** 113 Vitest tests, 97 % line coverage of the services and ingest code, a 153-message labelled classifier corpus as a 100 % regression gate, and a 32-message hold-out set written after tuning (75 % correct, 0 % wrong: every miss lands in ❓ Unclassified, never in a wrong category). A manifest test fails the build if a write action is ever added to the MCP module.
- **Stack:** TypeScript, @forge/react, @forge/api, @forge/kvs, @forge/events, @forge/resolver, zod, fast-xml-parser, Vitest.

## Challenges we ran into
- **Runs on Atlassian needs a static web trigger.** A dynamic trigger can return anything, so it isn't eligible. We redesigned ingest so the trigger can only return one of 7 responses declared in the manifest; validation details go to `forge logs`, and the uploader computes the run id itself.
- **Custom Entity integers are 32-bit.** Millisecond timestamps overflowed on the first live run, so runs and clusters store epoch seconds.
- **The async queue doesn't keep order.** On a fresh site the five demo nights were processed out of order, and a flaky cluster showed up as a product defect. Flaky detection is now computed from each scenario's full history whatever order runs arrive in, with a shuffled-order test.
- **Fresh sites aren't like dev sites.** A new site's default permission scheme can refuse "Delete issues" even to a site admin, so "Remove demo workspace" keeps going, removes all of ShipProof's own data and lists what Jira kept. Free-plan sites have no Rovo and sometimes no "Apps" entry in the project's + menu; the README covers both.
- **Generic exceptions make useless titles.** "Error" or "AssertionError" says nothing, so cluster titles use the first meaningful line of the message when the exception type is generic.

## Accomplishments that we're proud of
- The two-axis go/no-go: readiness × evidence confidence, with every point explained.
- The classifier never guesses: on unseen messages it says "unclassified" rather than putting a failure in the wrong category.
- Judges see the full product on their own site in about 3 minutes without any CI.
- Submitted to the Atlassian Marketplace as a free Jira app that stores no personal data.

## What we learned
- Explainable rules beat a model for triage: engineers trust "matched rule SEL-LOCATOR" and can fix the rule when it's wrong.
- Forge's constraints (static triggers, 32-bit entity integers, unordered queues) are cheap to design for early and expensive to discover late, so test on a fresh site before calling it done.
- An agent is only as good as its actions: forcing an action call before every answer and returning real errors instead of throwing removed hallucinated keys and numbers.

## What's next for ShipProof
- Teamwork Graph: count open pull requests per fix version as a readiness deduction (wired in, off until access is confirmed).
- Custom rules from settings shared across projects, and learning signatures from reclassifications.
- More formats (TestNG XML, pytest, Allure) and a GitHub Action / Azure DevOps task wrapper for the uploader.
- Trend views: flaky-test leaderboard and time lost to environment failures.

## Try it
1. Open the installation link and install ShipProof on a Jira Cloud site (one with Rovo, to see the agent).
2. Jira settings → Apps → Manage apps → **ShipProof settings** → *Load demo workspace* into an empty project. Wait for "Runs triaged: 5/5".
3. Open the project's **ShipProof** page (Triage board, Release readiness), a demo story's **ShipProof** issue panel, and **ShipProof Triage Agent** in Rovo chat.
Full walkthrough: README → "Try it in 3 minutes".

## Links
- Installation link: https://developer.atlassian.com/console/install/40a5ae25-ce42-4d46-8341-16fb695eb862?signature=AYABeM7xXONyiWfeM%2FsrKI8CN98AAAADAAdhd3Mta21zAEthcm46YXdzOmttczp1cy13ZXN0LTI6NzA5NTg3ODM1MjQzOmtleS83MDVlZDY3MC1mNTdjLTQxYjUtOWY5Yi1lM2YyZGNjMTQ2ZTcAuAECAQB4CxqLTo9l4lqXuFjNim1xJM%2Bp%2F3TVP9xHS2BrU5DRRucBqvjD2ujm8ChhCpQwX2g7zgAAAH4wfAYJKoZIhvcNAQcGoG8wbQIBADBoBgkqhkiG9w0BBwEwHgYJYIZIAWUDBAEuMBEEDJSrKIp3A1sLnCGnyAIBEIA7z%2Fehto35rdwT4BBX2l5s%2FPhEBsBrrDYZlnK1W8QJUahDpJKxNH9qPN5jIxI8NrYxMYuMgnuK2IqngAQAB2F3cy1rbXMAS2Fybjphd3M6a21zOmV1LXdlc3QtMTo3MDk1ODc4MzUyNDM6a2V5LzQ2MzBjZTZiLTAwYzMtNGRlMi04NzdiLTYyN2UyMDYwZTVjYwC4AQICAHi9bVMAkme4qVQX1fQHo6ePw3H40A7cGfz7yrmSfBWMXgHpDMZLIVNqgbir%2FBdrie3cAAAAfjB8BgkqhkiG9w0BBwagbzBtAgEAMGgGCSqGSIb3DQEHATAeBglghkgBZQMEAS4wEQQMqUA8NBJYHuR8Wj3tAgEQgDvkUQAltRP5wN0O7AbQA8%2BqdDGAhKuJJl%2BGlch0g4uGl7mOioxU2hpJYGI9wCM1fjt4%2FePgzB2P4jeLPwAHYXdzLWttcwBLYXJuOmF3czprbXM6dXMtZWFzdC0xOjcwOTU4NzgzNTI0MzprZXkvNmMxMjBiYTAtNGNkNS00OTg1LWI4MmUtNDBhMDQ5NTJjYzU3ALgBAgIAeDYASx0XCjkny4iLV6vz%2BKtEGSGT6kdt0QRpkn6D%2FlVEASY%2FoR6QpNudKR4q5tvqccUAAAB%2BMHwGCSqGSIb3DQEHBqBvMG0CAQAwaAYJKoZIhvcNAQcBMB4GCWCGSAFlAwQBLjARBAwYtKjdTMI6nhLvXbICARCAO995mnR2xqRQAepeal8g6wnb5pIb2%2Fjb3ORJmZ6E1%2F%2FOahXl1xGEIaMQa9l3a2Vx9EJoi4vedmPDrmCHAgAAAAAMAAAQAAAAAAAAAAAAAAAAABaS%2Ba7njuIPDW2ry3zY7eD%2F%2F%2F%2F%2FAAAAAQAAAAAAAAAAAAAAAQAAADKc6ylDvL%2BoB16ssK%2F3W1X7CZXFMr%2FjRsb0mgXhOFMofBrfzfXTjxRzyqr5zz1ULNfqk5iCyt%2B1YLa4GIjVZ%2F6J2V0%3D&product=jira

- Video: https://youtu.be/b183j8s_QcA
- Source: https://github.com/praveen1210/shipproof (MIT)
- Marketplace: ShipProof for Jira, submitted 2026-11-29, review ticket [ECOHELP-191365](https://ecosystem.atlassian.net/servicedesk/customer/portal/34/ECOHELP-191365)

---

# Demo video script (target 4:30, must stay under 5:00)

Record on **one-atlas-czjt** (it has Rovo; the Free site doesn't). Before recording: Remove demo workspace → Load demo workspace, so the runs are fresh (confidence drops when results are older than 72 h). Screen at 1920×1080, browser zoom 100 %, no music with copyright. Say the numbers out loud; they come from the real demo data.

| Time | Screen | Voice-over |
|---|---|---|
| 0:00–0:20 | A red CI run: 24 failed tests | "Last night's run: 24 failed tests. Which of them should stop the release?" |
| 0:20–0:45 | README hero or face cam | "I'm a test automation engineer. This is my morning, every morning: an hour sorting real bugs from broken locators, a dead environment and flaky tests. ShipProof does that triage inside Jira." |
| 0:45–1:00 | Settings → Load demo workspace → "Runs triaged: 5/5" | "Judges can try it without CI: the demo creates real issues and sends five nightly runs through the same pipeline CI uses." |
| 1:00–1:50 | Project page → Triage board | "24 failures, 6 clusters. Two product defects, two broken locators, one staging outage, one flaky test. Each shows the rule that matched. The checkout defect is already linked to its bug through a signature label, so five red nights are one bug, not five. The wishlist defect isn't tracked yet: Create bug, and the evidence is already filled in." Open the created bug. |
| 1:50–2:15 | Reclassify a cluster, then undo | "If a rule is wrong, reclassify it; future failures with the same signature follow." |
| 2:15–2:40 | Checkout story → ShipProof issue panel; gift-card story → "No test evidence" | "On the story: every scenario, its category, ten runs of history and the linked bug. And a story with no tests says so." |
| 2:40–3:25 | Release readiness → 2.4.0: 82 / 57 % At risk → Settings → Ingest rerun → 82 / 78 % Ready | "Release 2.4.0: readiness 82, but only 57 % of the evidence can be trusted, so it's At risk. Every deduction is listed. Now the environment is fixed and the suite reruns: readiness is still 82, confidence is 78 %, Ready. The release didn't change. The trust in its evidence did." Show *Post to release issue*. |
| 3:25–4:05 | Rovo → ShipProof Triage Agent: "Why did last night's run fail?", "Can we ship 2.4.0?", "Which acceptance criteria of <gift-card key> have no tests?", "Draft Gherkin" → it asks before posting | "The Rovo agent answers from the same data. It calls an action before every answer, so the numbers match the screen, and it asks before it writes anything." |
| 4:05–4:20 | `manifest.yml` rovo:mcp block, or Claude Code calling a ShipProof tool if MCP exposure is enabled | "The read-only actions are also MCP tools, so an IDE agent can ask what's failing for an issue. Writes stay in Jira, behind confirmation." |
| 4:20–4:35 | architecture.png, then the Marketplace "pending approval" page | "Everything runs on Atlassian: no external backend, no egress, no personal data. 113 tests, a classifier that says unclassified rather than guess wrong, and it's submitted to the Marketplace. ShipProof: proof before you ship." |

Bonus specifics the rules ask the video to show: Rovo agent and its actions (3:25), MCP tools (4:05), Marketplace submission (4:20). Leave Teamwork Graph out unless it's verified.
